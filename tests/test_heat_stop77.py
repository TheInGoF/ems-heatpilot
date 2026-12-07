"""0.77: Heizsperre – „Heizen abschalten“ (EMS-ESP) als schwerer Fehler mit Knopf „Heizen einschalten“, Meldung und
Protokoll; Störung, Kessel verwirft das Soll und Wassermangel stehen oben mit (Anlass 07.12.2026: „Heizen
abgeschaltet“ blockierte alles, die Meldung war orange und ein Schalter nicht zu finden)."""

import asyncio
from types import SimpleNamespace

import pytest

from heatpilot import boiler_health as bh
from heatpilot import heat_stop as hs
from heatpilot.config import Config
from heatpilot.control import Control
from heatpilot.discovery import Discovered
from heatpilot.engine import Engine
from heatpilot.notify import Notifier
from heatpilot.store import Store

from test_dhw_control38 import RecHA

OFF, HEAT = "switch.boiler_heatingoff", "switch.boiler_heatingactivated"
T0 = 1_795_000_000


def house(tmp_path, off="on", ctx=None, with_entity=True):
    found = Discovered(boiler={"heating_off": OFF} if with_entity else {})
    eng = Engine(Config(notify_targets=["notify.handy"]), Store(tmp_path / "h.db"), found)
    if with_entity:
        eng.states[OFF] = {"state": off, "attributes": {"friendly_name": "Heizen abschalten"},
                           "last_changed": "2026-12-07T04:10:00+01:00", "context": ctx or {}}
    else:
        eng.ems["boiler"] = {"heatingoff": "an" if off == "on" else "aus"}
    eng.notifier = Notifier(eng.store, None, ["notify.handy"])
    return eng


def keys(eng):
    return [a["key"] for a in hs.alerts(eng)]


def test_heating_off_is_a_severe_error_with_button(tmp_path):
    eng = house(tmp_path)
    (a,) = hs.alerts(eng)
    assert a["key"] == "heat_off" and a["action"] == "heat_on" and a["since"].startswith("2026-12-07T04:10")
    assert "kein Raum wird warm" in a["title"] and "Heizen abschalten" in a["cause"] and "Heizen einschalten" in a["fix"]
    eng.states[OFF]["state"] = "off"
    assert hs.alerts(eng) == []


def test_without_switch_in_home_assistant_the_fix_names_ems_esp(tmp_path):
    eng = house(tmp_path, with_entity=False)
    (a,) = hs.alerts(eng)
    assert a["action"] is None and a["fix"] == hs.NO_ENTITY


@pytest.mark.parametrize("ctx, by", [({"user_id": "u1"}, hs.BY_HAND), ({"parent_id": "p1"}, hs.BY_AUTOMATION),
                                     ({}, hs.BY_EMS)])
def test_who_switched_it_on(tmp_path, ctx, by):
    eng = house(tmp_path, ctx=ctx)
    assert by in hs.alerts(eng)[0]["cause"]


def test_step_logs_and_notifies_once_then_back_on(tmp_path):
    eng = house(tmp_path, ctx={"user_id": "u1"})
    hs.step(eng, T0)
    assert hs.K_OFF not in eng.notifier.open_keys()  # erst nach HOLD_S
    hs.step(eng, T0 + hs.HOLD_S)
    hs.step(eng, T0 + hs.HOLD_S + 30)
    assert hs.BY_HAND in eng.notifier.open_keys()[hs.K_OFF] and len(eng.notifier.queue) == 1
    ev = [dict(r) for r in eng.store.query("SELECT * FROM boiler_events ORDER BY ts")]
    assert [e["kind"] for e in ev] == ["heat_off"] and ev[0]["ts"] == T0
    eng.states[OFF]["state"] = "off"
    hs.step(eng, T0 + 600)
    assert hs.K_OFF not in eng.notifier.open_keys() and eng.store.get(hs.KV) == {}
    assert "war 10 min an" in eng.notifier.queue[-1][1]


def test_unknown_state_changes_nothing(tmp_path):
    eng = house(tmp_path, off="unavailable")
    hs.step(eng, T0)
    assert eng.store.get(hs.KV) in (None, {}) and hs.alerts(eng) == []


def control(eng, ha, release=OFF, heat=None):
    return Control(ha, eng.store, [], states=eng.states, release=release,
                   boiler={"flow": None, "heating": heat, "max": 55} if heat else None)


def test_control_only_turns_the_one_switch_off(tmp_path):
    eng, ha = house(tmp_path), RecHA()
    ctl = control(eng, ha)
    asyncio.run(ctl.release_heating_off("Knopf"))
    assert ha.payloads == [{"type": "call_service", "domain": "switch", "service": "turn_off", "service_data": {},
                            "target": {"entity_id": OFF}}]
    with pytest.raises(PermissionError):
        asyncio.run(ctl._call("switch", "turn_on", OFF, {}))
    with pytest.raises(PermissionError):
        asyncio.run(ctl._call("switch", "turn_off", OFF, {"x": 1}))
    eng.states[OFF]["state"] = "unavailable"
    with pytest.raises(PermissionError):
        asyncio.run(ctl.release_heating_off("Knopf"))
    rows = [dict(r) for r in eng.store.query("SELECT action FROM control_log")]
    assert rows == [{"action": hs.ACT_RELEASE}]


def test_release_never_on_another_switch(tmp_path):
    eng, ha = house(tmp_path), RecHA()
    assert control(eng, ha, release=HEAT, heat=HEAT).release_entity is None  # nie der Heizbetrieb
    assert control(eng, ha, release="number.x").release_entity is None
    with pytest.raises(PermissionError):
        hs.check_call("switch.boiler_wwactivated", "switch.boiler_wwactivated", "turn_off", {}, {"state": "on"})
    ctl = control(eng, ha, release=None)
    with pytest.raises(PermissionError, match="EMS-ESP ausschalten"):
        asyncio.run(ctl.release_heating_off("Knopf"))


def routes(eng, ha):
    app = SimpleNamespace(eng=eng, control=control(eng, ha), status="läuft")
    table = {(m, p): h for m, p, h in hs.routes(app, lambda body, status=200: (status, body))}
    return table[("GET", "/api/heat_stop")], table[("POST", "/api/heat_stop/release")]


def test_button_route(tmp_path):
    eng, ha = house(tmp_path), RecHA()
    get, post = routes(eng, ha)
    assert asyncio.run(get(None))[1]["alerts"][0]["key"] == "heat_off"
    status, body = asyncio.run(post(None))
    assert status == 200 and body["ok"] and "höchstens 30 s" in body["note"]
    assert [p["service"] for p in ha.payloads] == ["turn_off"]
    assert [dict(r)["kind"] for r in eng.store.query("SELECT kind FROM boiler_events")] == ["heat_release"]
    eng.states[OFF]["state"] = "off"
    status, body = asyncio.run(post(None))
    assert status == 409 and "schon aus" in body["error"] and len(ha.payloads) == 1


def test_button_reports_home_assistant_error(tmp_path):
    eng, ha = house(tmp_path), RecHA(fail=[RuntimeError("Dienst nicht gefunden")])
    status, body = asyncio.run(routes(eng, ha)[1](None))
    assert status == 502 and "Dienst nicht gefunden" in body["error"] and body["alerts"]


def test_fault_ignored_and_water_stand_on_top(tmp_path):
    eng = house(tmp_path, off="off")
    eng.boiler_health = SimpleNamespace(state={"fault": {"ts": T0, "code": "CE", "nr": "207"}, "low_event": T0})
    eng.ems["boiler"] = {"syspress": 0.1, "servicecode": "CE"}
    assert keys(eng) == ["fault", "water"]
    assert "Kessel gestört (CE, 207)" in hs.alerts(eng)[0]["title"] and "0,1 bar" in hs.alerts(eng)[1]["cause"]
    eng.boiler_health.state = {}
    eng.boiler_control = SimpleNamespace(state={"dropped": {"since": T0, "noted": T0}}, mode="heatpilot")
    eng.ems["boiler"] = {"syspress": 1.5}
    assert keys(eng) == ["ignored"]
    eng.boiler_control.mode = "trocken"  # im Trockenlauf schreibt HeatPilot nicht – dann kein Fehler
    assert keys(eng) == []


def test_alerts_never_fail(tmp_path):
    eng = house(tmp_path, off="off")
    eng.boiler_health = SimpleNamespace(state={"fault": {"code": "CE"}})  # ohne ts
    assert hs.alerts(eng) == [] and hs.alerts(None) == []


def test_press_text():
    assert bh.bar(0.1) == "0,1 bar" and bh.bar(None) == "–"
