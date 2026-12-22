"""0.78.5 – Nachtabsenkung, gespeicherte Reglerstände und Diagnose bei zwei Ventilen."""

import asyncio
import csv
import io
import json

import pytest

from heatpilot import diag_zip, main, valve_pid
from heatpilot.boiler_flow import Target
from heatpilot.valve_pid_control import ValvePidControl
from test_control34 import slow_room
from test_diag_zip771 import names_and_files
from test_fixed_rooms78 import OLD
from test_valve_device781 import COUCH, FENSTER, VALVE1, VALVE2, connect, start
from test_valve_pid51 import T0


@pytest.mark.parametrize("night", [17.0, 7.0])
@pytest.mark.parametrize("initial", [0.0, 12.0, -4.0])
def test_closed_valve_does_not_accumulate_a_deficit_for_hours(night, initial):
    st = {"v": 2, "i": initial, "gain": 1.15, "ts": T0 - 30}
    for sec in range(0, 8 * 3600, 30):
        assert valve_pid.step(st, night, 20.7, 33, 5, None, T0 + sec) == 0
    assert st["i"] == min(initial, 0)
    # Ohne Vorsteuerung muss die aktuelle Abweichung das Ventil wieder öffnen können.
    out = valve_pid.step(st, 21, 20.7, None, None, None, T0 + 8 * 3600)
    assert round(out) >= 8 and st["gain"] == 1.15


@pytest.mark.parametrize("old_i", [-232.78, -207.48, -15336.1])
def test_extreme_old_integral_recovers_on_demand_and_preserves_learning(old_i):
    st = {"v": 2, "i": old_i, "gain": 1.4, "ts": T0 - 30}
    m = slow_room()
    # Nach dem Update bei einem noch warmen Raum nicht unvermittelt öffnen.
    for sec in (0, 30):
        assert valve_pid.step(st, 20, 20.1, 38, 5, m, T0 + sec) == 0
        assert -100 <= st["i"] <= 0
    st = json.loads(json.dumps(st))
    diag = {}
    out = valve_pid.step(st, 21, 20.7, 39, 5, m, T0 + 60, trace=diag)
    assert out >= diag["feedforward"] + 10 and diag["i"] >= 0
    assert diag["gain"] == 1.4 and st["gain"] == 1.4
    assert diag["target"] == round(out)
    assert valve_pid.step(st, 21, 21.2, 39, 5, m, T0 + 90) == 0


def test_flow_jump_cannot_erase_proportional_demand_or_override_cap():
    m = slow_room()
    st = {"v": 2, "gain": 1, "i": -40.0, "ts": T0}
    assert valve_pid.step(st, 21, 20.6, 55, 5, m, T0 + 30) >= 10 - 1e-8
    assert valve_pid.step(st, 21, 18, 35, 5, m, T0 + 60, hi=40) == 40
    assert valve_pid.step(st, 21, 21.2, 35, 5, m, T0 + 90) == 0


def test_normal_correction_survives_without_reset():
    st = {"v": 2, "i": -5.0, "gain": 1, "ts": T0}
    m = slow_room()
    out = valve_pid.step(st, 21, 20.7, 39, 5, m, T0 + 30)
    assert -5 < st["i"] < -4.9
    assert out == pytest.approx(valve_pid.feedforward(m, 21, 39, 5) + 7.5 + st["i"])


def test_forced_close_persists_until_room_is_below_current_setpoint():
    st, m = {}, slow_room()
    for sec, temp, why in ((0, 21.2, "over"), (30, 21.1, "waiting"), (60, 21.0, "waiting")):
        diag = {}
        assert valve_pid.step(st, 21, temp, 35, 5, m, T0 + sec, trace=diag) == 0
        assert diag["limit"] == why and diag["raw"] > 0
        st = json.loads(json.dumps(st))
    assert valve_pid.step(st, 21, 20.9, 35, 5, m, T0 + 90) > 0
    assert not st.get("closed_over")


def test_two_valves_recover_after_update_without_touching_a_hand_pause(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        await connect(app, temperature_mode="min")
        eng = app.eng
        eng.control_loop.rooms[OLD] = {"desired": 21, "phase": "komfort"}
        eng.states[COUCH]["attributes"]["current_temperature"] = 20.7
        eng.states[FENSTER]["attributes"]["current_temperature"] = 20.8
        eng.rooms[OLD] = slow_room(a=0.1, b=0.039)
        eng.boiler_control.view = {"target": Target(heating=True, flow=39, reason="Test")}
        monkeypatch.setattr(eng, "outdoor_now", lambda: 6.0)
        pid = {"v": 2, "gain": 1.0, "i": -232.78, "ts": T0, "out": 0.0}
        eng.store.put("valve_pid.state", {"rooms": {OLD: {"pid": pid, "valves": {
            VALVE1: {}, VALVE2: {"hold_until": T0 + 90}}}}})
        eng.valve_pid = ValvePidControl(eng, app.control, eng.notifier)
        assert await main.valve_pid_step(app, T0) == 1
        assert app.ha.calls[-1]["target"]["entity_id"] == VALVE1
        calc = eng.valve_pid.as_dict()["rooms"][OLD]["calculation"]
        assert calc["feedforward"] == 32.5 and calc["p"] == 7.5 and calc["i"] == 0 and calc["target"] == 40
        eng.states[VALVE1]["state"] = "40"
        assert await main.valve_pid_step(app, T0 + 60) == 0
        assert await main.valve_pid_step(app, T0 + 90) == 1
        assert app.ha.calls[-1]["target"]["entity_id"] == VALVE2
        assert [x["service_data"]["value"] for x in app.ha.calls] == [40, 40]
    asyncio.run(scenario())


def test_diagnostic_zip_includes_calculation_and_whole_selected_period(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        await connect(app)
        eng = app.eng
        eng.control_now(T0)
        eng.control_loop.rooms[OLD].update(desired=17, phase="nacht")
        assert not await main.valve_pid_step(app, T0)
        eng.store.add_control_log(T0 - 3601, VALVE1, "valve_set", 50, "zu alt")
        eng.store.add_control_log(T0 - 3600, VALVE2, "valve_set", 0, "Nachtabsenkung")
        for sec in range(201):
            eng.store.add_control_log(T0 - sec, "boiler", "flow_set", 55, "Vorlauf")
        _, files = names_and_files(diag_zip.build(app, hours=1, now_ts=T0))
        writes = list(csv.DictReader(io.StringIO(files["schreib-protokoll.csv"])))
        assert len(writes) == 202 and writes[-1]["room"] == VALVE2 and writes[0]["ts"] == str(T0)
        report = json.loads(files["diagnose.json"])["valve_pid"]["rooms"][OLD]
        assert report["calculation"]["limit"] == "over" and report["want"] == 0
        assert set(report["valves"]) == {VALVE1, VALVE2}
    asyncio.run(scenario())
