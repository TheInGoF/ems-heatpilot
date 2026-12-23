"""0.80: Auffüllmodus – alle Ventile 100 % und Heizbetrieb mit 35 °C für 30 min, danach von selbst zurück
(Anlass: 23.12.2026, zum Nachfüllen gingen alle Räume von Hand auf 25 °C)."""

from types import SimpleNamespace

import pytest
from aiohttp.test_utils import TestClient, TestServer

from heatpilot import boiler_health, fill_mode, web
from heatpilot.boiler_flow import compute
from heatpilot.boiler_rule import FLOW_MIN
from test_boiler41 import house
from test_valve_feedback784 import KEY, kitchen, step
from test_valve_pid51 import ENT, T0, run, writes

PRESS = "sensor.boiler_syspress"


def filling(tmp_path, press="0.7"):
    eng, ha, vp = kitchen(tmp_path)
    eng.found.boiler["sys_press"] = PRESS
    eng.states[PRESS] = {"state": press, "attributes": {"unit_of_measurement": "bar"}}
    eng.boiler_control = None
    eng.boiler_health = boiler_health.BoilerHealth(eng)
    return eng, ha, vp


def events(eng):
    return [(r["kind"], r["text"]) for r in eng.store.query("SELECT kind, text FROM boiler_events ORDER BY rowid")]


# ------------------------------------------------------------------ Ventile
def test_valves_open_fully_repeat_and_return_to_normal(tmp_path):
    eng, ha, vp = filling(tmp_path)
    eng.states[KEY]["attributes"]["current_temperature"] = 23  # über Soll: sonst zu
    fill_mode.begin(eng, T0)
    assert step(vp, 0) == 1 and writes(ha) == [(ENT, 100)]
    assert step(vp, 30) == 0
    assert step(vp, 60) == 1 and writes(ha)[-1] == (ENT, 100)  # verloren gegangen: noch einmal
    eng.states[ENT]["state"] = "100"
    assert step(vp, 90) == 0
    assert fill_mode.as_dict(eng, T0 + 90)["valves"] == [
        {"name": "Küche", "current": 100.0, "open": True, "tries": 0, "failed": False}]
    assert step(vp, 1770) == 0
    fill_mode.step(eng, T0 + 1800)
    assert not fill_mode.active(eng, T0 + 1800)
    assert step(vp, 1800) == 1 and writes(ha)[-1] == (ENT, 0)  # sofort wieder nach dem Soll


def test_hand_hold_does_not_stop_filling(tmp_path):
    eng, ha, vp = filling(tmp_path)
    vp.state.setdefault("rooms", {})[KEY] = {"hold_until": T0 + 3000}
    fill_mode.begin(eng, T0)
    assert step(vp, 0) == 1 and writes(ha) == [(ENT, 100)]


def test_survives_restart_with_the_same_end(tmp_path):
    eng, _, _ = filling(tmp_path)
    fill_mode.begin(eng, T0)
    fill_mode.begin(eng, T0 + 600)  # „Wieder 30 min“ verlängert, der Beginn bleibt
    st = fill_mode.state(eng)
    assert (st["start"], st["end"]) == (T0, T0 + 600 + fill_mode.DURATION_S)
    assert [k for k, _ in events(eng)] == ["fill_start"]


# ------------------------------------------------------------------ Protokoll, Sperren
def test_end_notes_pressure_and_counts_as_refill(tmp_path):
    eng, _, _ = filling(tmp_path)
    fill_mode.begin(eng, T0)
    eng.states[PRESS]["state"] = "1.5"
    for i in range(-288, 3):
        eng.store.add_sample(T0 + 300 * i, {"syspress": 0.7 if i < 1 else 1.5, "pump_on": 1, "ret": 30.0, "flow": 34.0})
    fill_mode.finish(eng, T0 + 600, by_hand=True)
    assert events(eng)[-1] == ("fill_end", "Auffüllmodus beendet nach 10 min – Druck 0,7 bar → 1,5 bar")
    eng.boiler_health._refills(T0 + 630)
    assert [(r["from"], r["to"]) for r in eng.boiler_health.state["refills"]] == [(0.7, 1.5)]
    assert fill_mode.as_dict(eng, T0 + 700)["last"] == {"ts": T0 + 600, "start": T0, "from": 0.7, "to": 1.5}


def test_end_without_more_pressure_is_no_refill(tmp_path):
    eng, _, _ = filling(tmp_path)
    fill_mode.begin(eng, T0)
    fill_mode.step(eng, T0 + 1800)
    assert events(eng)[-1][1].startswith("Auffüllmodus zu Ende nach 30 min")
    assert not eng.boiler_health.state.get("refills")


def test_only_when_heatpilot_may_write(tmp_path):
    eng, _, _ = filling(tmp_path)
    eng.cfg.control_mode = "beobachten"
    with pytest.raises(ValueError, match="Beobachten"):
        fill_mode.begin(eng, T0)
    eng.cfg.control_mode = "heatpilot"
    fill_mode.begin(eng, T0)
    eng.cfg.control_mode = "beobachten"  # mittendrin umgeschaltet: vorbei
    fill_mode.step(eng, T0 + 30)
    assert not fill_mode.state(eng).get("start")


# ------------------------------------------------------------------ Kessel
def test_boiler_keeps_the_pump_running_at_35_degrees(tmp_path):
    eng, _, _ = house(tmp_path, temp=23.0, target=20.0)  # kein Bedarf
    eng.store.put(fill_mode.KV, {"start": T0, "end": T0 + 1800})
    target, _ = compute(eng, T0 + 60)
    assert (target.heating, target.flow) == (True, FLOW_MIN) and "Auffüllmodus" in target.reason
    after, _ = compute(eng, T0 + 1801)
    assert "Auffüllmodus" not in after.reason


def test_card_says_when_the_boiler_is_not_led(tmp_path):
    eng, _, _ = filling(tmp_path)
    fill_mode.begin(eng, T0)
    view = fill_mode.as_dict(eng, T0 + 60)
    assert view["left_s"] == 1740 and "führt den Kessel nicht" in view["note"]


# ------------------------------------------------------------------ Knopf
def test_api_starts_at_once_and_stops(tmp_path, monkeypatch):
    monkeypatch.delenv("SUPERVISOR_TOKEN", raising=False)
    eng, ha, _ = filling(tmp_path)

    async def scenario():
        app = web.make_app(SimpleNamespace(eng=eng, cfg=eng.cfg, status="läuft", configured=True))
        async with TestClient(TestServer(app)) as client:
            started = await (await client.post("/api/fill/start", json={})).json()
            view = await (await client.get("/api/fill")).json()
            stopped = await (await client.post("/api/fill/stop", json={})).json()
            script = await client.get("/wartung.js")
            eng.cfg.control_mode = "beobachten"
            refused = await client.post("/api/fill/start", json={})
            return started, view, stopped, script.status, await script.text(), refused.status

    started, view, stopped, status, script, refused = run(scenario())
    assert started["ok"] and started["active"] and view["active"]
    assert writes(ha)[0] == (ENT, 100)  # gleich mit dem Knopf, nicht erst im nächsten Takt
    assert stopped["ok"] and not stopped["active"]
    assert status == 200 and "function loadWartung" in script and refused == 409
