"""0.78.4 – Rückmeldungen zu früheren Stellbefehlen und die Berechnung des Ventilziels."""

import asyncio
from types import SimpleNamespace

import pytest
from aiohttp.test_utils import TestClient, TestServer

from heatpilot import card_bridge, main, notify, valve_pid
from heatpilot.boiler_flow import Target
from heatpilot.valve_command import ARRIVE_S, CHECK_S, FAIL_S, SLOW_S
from heatpilot.valve_pid_control import HAND_HOLD_S, K_FAIL, K_HAND, ValvePidControl
from heatpilot.web import make_app
from test_control34 import slow_room
from test_fixed_rooms78 import OLD, get
from test_valve_device781 import VALVE1, VALVE2, connect, start
from test_valve_pid51 import ENT, T0, run, vhouse, writes

KEY = "climate.wz"


def kitchen(tmp_path):
    eng, ha, loop, vp = vhouse(tmp_path, temp=19)
    eng.found.rooms[0].name = "Küche"
    eng.rooms.clear()
    eng.states[ENT]["state"] = "0"
    loop.rooms[KEY] = {"desired": 21, "phase": "komfort"}
    vp.notifier = notify.Notifier(eng.store, targets=["notify.mobile_app_fake"])
    return eng, ha, vp


def step(vp, t):
    vp.plan(T0 + t)
    return run(vp.apply(T0 + t))


def close_after_open(eng, vp):
    assert step(vp, 0) == 1
    assert vp.state["rooms"][KEY]["check"]["value"] == 50
    eng.states[KEY]["attributes"]["current_temperature"] = 21.3
    assert step(vp, 30) == 1
    assert vp.state["rooms"][KEY]["check"]["value"] == 0


@pytest.mark.parametrize("restart", [False, True])
def test_delayed_open_after_confirmed_close_is_corrected_not_held(tmp_path, restart):
    eng, ha, vp = kitchen(tmp_path)
    close_after_open(eng, vp)
    assert step(vp, 90) == 0
    if restart:
        vp = ValvePidControl(eng, vp.control, vp.notifier)
    eng.states[ENT]["state"] = "50"  # erst nach der Karenz kommt der überholte Befehl an
    assert step(vp, 180) == 1
    assert writes(ha) == [(ENT, 50), (ENT, 0), (ENT, 0)]
    valve = vp.as_dict()["rooms"][KEY]["valves"][ENT]
    assert valve["pending"] == 0 and not valve["hold"]
    assert valve["echo"] == {"value": 50, "ts": T0 + 180}
    assert not vp.notifier.open_keys() and not vp.notifier.queue
    assert step(vp, 210) == 0
    assert step(vp, 240) == 1  # 0.80: noch nicht zu – nach 60 s wiederholt
    eng.states[ENT]["state"] = "0"
    assert step(vp, 270) == 0
    assert not vp.state["rooms"][KEY].get("check")
    assert step(vp, 180 + ARRIVE_S + 1) == 0
    assert not vp.as_dict()["rooms"][KEY]["valves"][ENT]["echo"]


def test_echo_during_confirmation_neither_counts_as_failure_nor_prevents_close(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    close_after_open(eng, vp)
    eng.states[ENT]["state"] = "50"
    assert step(vp, 60) == 0
    assert step(vp, 90) == 1
    assert writes(ha)[-1] == (ENT, 0)
    assert step(vp, 150) == 1  # 0.80: weiter wiederholen, bis das Ventil zu ist
    eng.states[ENT]["state"] = "0"
    assert step(vp, 180) == 0 and not vp.state["rooms"][KEY].get("check")
    assert not vp.notifier.open_keys()


def test_never_confirmed_write_is_repeated_without_pause_and_reported_once(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    eng.states[ENT]["state"] = "50"
    eng.states[KEY]["attributes"]["current_temperature"] = 21.3
    sent = [t for t in range(0, 3601, 30) if step(vp, t)]
    assert sent[:5] == [n * CHECK_S for n in range(5)]  # erst im Minutentakt …
    assert {b - a for a, b in zip(sent[4:], sent[5:])} == {SLOW_S}  # … dann alle 5 min, ohne Ende
    assert set(writes(ha)) == {(ENT, 0)}
    st = vp.state["rooms"][KEY]
    assert "hold_until" not in st and not vp.notifier.open_keys(K_HAND)
    assert len(vp.notifier.open_keys(K_FAIL)) == 1
    fails = eng.store.query("SELECT ts FROM control_log WHERE action = 'valve_check_failed'")
    assert [r["ts"] for r in fails] == [T0 + FAIL_S]
    eng.states[ENT]["state"] = "0"
    assert step(vp, 3630) == 0
    assert not vp.notifier.open_keys()


@pytest.mark.parametrize("time,reported", [(180, 51), (ARRIVE_S + 1, 50)])
def test_unexplained_or_expired_change_still_holds_and_alarm_ends_without_write(tmp_path, time, reported):
    eng, ha, vp = kitchen(tmp_path)
    close_after_open(eng, vp)
    step(vp, 90)
    eng.states[ENT]["state"] = str(reported)
    assert step(vp, time) == 0
    assert vp.state["rooms"][KEY]["hold_until"] == T0 + time + HAND_HOLD_S
    assert len(vp.notifier.open_keys(K_HAND)) == 1
    assert "Möglicher Handeingriff" in vp.notifier.queue[0][1]
    eng.states[ENT]["state"] = "0"
    assert step(vp, time + HAND_HOLD_S) == 0
    assert not vp.notifier.open_keys(K_HAND) and not vp.notifier.queue


def test_rejected_send_not_in_history(tmp_path, monkeypatch):
    eng, ha, vp = kitchen(tmp_path)

    async def reject(*args):
        raise PermissionError("gesperrt")

    with monkeypatch.context() as m:
        m.setattr(vp.control, "set_valve", reject)
        assert not step(vp, 0)
    eng.states[ENT]["state"] = "35"
    eng.states[KEY]["attributes"]["current_temperature"] = 21.3
    assert step(vp, 30) == 1
    eng.states[ENT]["state"] = "0"
    step(vp, 90)
    eng.states[ENT]["state"] = "50"
    assert step(vp, 180) == 0 and vp.notifier.open_keys(K_HAND)


def test_two_shellys_do_not_share_command_history_or_hand_pause(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        await connect(app)
        eng = app.eng
        eng.rooms.clear()
        eng.control_loop.rooms[OLD] = {"desired": 22.0}
        eng.states[VALVE2]["state"] = "unavailable"
        assert await main.valve_pid_step(app, T0) == 1
        assert app.ha.calls[-1]["service_data"]["value"] == 50
        eng.states[VALVE2]["state"] = "30"
        eng.control_loop.rooms[OLD] = {"desired": 19.0}
        assert await main.valve_pid_step(app, T0 + 30) == 2
        eng.states[VALVE2]["state"] = "0"
        assert not await main.valve_pid_step(app, T0 + 90)
        for pos in (VALVE1, VALVE2):
            eng.states[pos]["state"] = "50"
        assert await main.valve_pid_step(app, T0 + 180) == 1
        assert app.ha.calls[-1]["target"]["entity_id"] == VALVE1
        valves = eng.valve_pid.as_dict()["rooms"][OLD]["valves"]
        assert not valves[VALVE1]["hold"] and valves[VALVE2]["hold"]
        assert list(eng.notifier.open_keys(K_HAND)) == [K_HAND + ":" + VALVE2]
    asyncio.run(scenario())


@pytest.mark.parametrize("sp,temp,cap,reason", [(21, 20.9, 100, None), (21, 19, 50, "cap"),
                                                (21, 21.2, 100, "over"), (21, 21.1, 100, "zero")])
def test_trace_uses_actual_contributions_without_changing_controller(sp, temp, cap, reason):
    model = None if reason == "zero" else slow_room(a=0.1, b=0.125)
    one = {"v": 2, "gain": 1.0, "i": 0.6}
    two, trace = dict(one), {}
    want = valve_pid.step(one, sp, temp, 45, 5, model, T0, hi=cap)
    assert valve_pid.step(two, sp, temp, 45, 5, model, T0, hi=cap, trace=trace) == want
    assert one == two and trace["target"] == round(want)
    assert trace["limit"] == reason
    assert trace["raw"] == pytest.approx((trace["feedforward"] or 0) + trace["p"] + trace["i"], abs=0.002)
    if reason is None:
        assert trace["p"] == 2.5 and trace["i"] == .6 and trace["feedforward"] == 83.333


def test_trace_uses_gain_before_learning_and_correct_source_no_stale_values(tmp_path):
    eng, _, vp = kitchen(tmp_path)
    eng.boiler_control = SimpleNamespace(view={"target": Target(heating=True, flow=55, reason="x")})
    vp.state["rooms"] = {KEY: {"pid": {"v": 2, "gain": 1, "slow_since": T0 - 5500}}}
    vp.plan(T0)
    info = vp.as_dict()["rooms"][KEY]
    calc = info["calculation"]
    assert calc["gain"] == 1 and info["gain"] > 1
    assert calc["flow_source"] == "target" and calc["flow"] == 55 and calc["outdoor"] == 5
    assert not calc["model"] and calc["feedforward"] is None
    eng.boiler_control = None
    vp.plan(T0 + 30)
    assert vp.as_dict()["rooms"][KEY]["calculation"]["flow_source"] == "measured"
    eng.states[KEY]["attributes"]["current_temperature"] = None
    vp.plan(T0 + 60)
    assert vp.as_dict()["rooms"][KEY]["calculation"] is None


def test_calculation_in_api_and_home_assistant(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        await connect(app, temperature_mode="min")
        eng = app.eng
        eng.control_now(T0)
        eng.control_loop.rooms[OLD]["desired"] = 21
        await main.valve_pid_step(app, T0)
        (_, _, attrs), = card_bridge.rooms(eng, app.control)
        async with TestClient(TestServer(make_app(app))) as client:
            live, = (await get(client, "heat"))["rooms"]
            summary = await get(client, "summary")
            calc = live["valve_pid"]["calculation"]
            assert calc == attrs["valve_calculation"] == summary["valve_pid"][OLD]["calculation"]
            assert calc["temperature"] == 19.9 and calc["setpoint"] == 21 and calc["target"] == attrs["valve_want"]
    asyncio.run(scenario())


def test_confirmation_in_another_room_does_not_clear_failure(tmp_path):
    from dataclasses import replace

    eng, ha, vp = kitchen(tmp_path)
    eng.states[ENT]["state"] = "50"
    eng.states[KEY]["attributes"]["current_temperature"] = 21.3
    for t in range(0, FAIL_S + 31, 30):
        step(vp, t)
    other, pos = "climate.flur", "number.flur"
    eng.found.rooms.append(replace(eng.found.rooms[0], climate=other, valve_pos=pos, name="Flur"))
    eng.states[other] = eng.states[KEY]
    eng.states[pos] = dict(eng.states[ENT])
    vp.control.valves[pos] = "Flur"
    eng.control_loop.rooms[other] = {"desired": 21}
    assert step(vp, t + 30) == 1
    assert writes(ha)[-1] == (pos, 0)
    eng.states[pos]["state"] = "0"
    step(vp, t + 90)
    assert list(vp.notifier.open_keys(K_FAIL)) == [K_FAIL + ":" + ENT]
    eng.found.rooms.pop(0)
    assert step(vp, t + 120) == 0
    assert not vp.notifier.open_keys(K_FAIL)


def test_contact_suppresses_calculation_until_resumed(tmp_path, monkeypatch):
    from test_contacts_batteries783 import CONTACTS, DOOR, NOW, home, tick

    async def scenario():
        app = await home(tmp_path, monkeypatch)
        await connect(app, sensors=CONTACTS, pause_on_open=True)
        app.eng.control_now(NOW)
        for t, opened in [(0, False), (30, True), (60, False)]:
            app.eng.states[DOOR]["state"] = "on" if opened else "off"
            await tick(app, t)
            calc = app.eng.valve_pid.as_dict()["rooms"][OLD]["calculation"]
            if opened:
                assert calc["limit"] == "contact" and calc["target"] == 0 and "p" not in calc
            else:
                assert "p" in calc and calc["limit"] != "contact"
    asyncio.run(scenario())


def test_calculation_ui_shows_limits_and_flow_source(tmp_path):
    from test_ui_v361 import script, source
    from test_ui_v43 import run_js

    result = run_js(tmp_path, """
const c = {temperature:20.9, setpoint:21, flow_source:'target', flow:41, outdoor:5, feedforward:80,
           p:2.5, i:2.5, gain:1, raw:85, target:85, cap:100};
out({normal:valveCalculation(c), contact:valveCalculation({limit:'contact',target:0}),
     over:valveCalculation({...c,limit:'over',flow_source:'measured',target:0},true),
     blind:valveCalculation({...c,feedforward:null,model:false,flow:null})});
""", extra=source(script(), "valveCalculation") + "\n")
    assert result["normal"].count("+2,5") == 2 and "Vorlaufziel 41 °C" in result["normal"]
    assert "Ziel 0 %" in result["contact"] and "Raummodell" not in result["contact"]
    assert "über Soll" in result["over"] and "Vorlauf gemessen" in result["over"]
    assert "kein nutzbares Raummodell" in result["blind"] and "Vorlauf unbekannt" in result["blind"]


def test_late_confirmation_clears_error_without_new_write(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    eng.states[ENT]["state"] = "50"
    eng.states[KEY]["attributes"]["current_temperature"] = 21.3
    for t in range(0, FAIL_S + 31, 30):
        step(vp, t)
    vp.notifier.state[K_FAIL] = vp.notifier.state.pop(K_FAIL + ":" + ENT)  # Schlüssel aus 0.78: ohne Entität
    n = len(writes(ha))
    eng.states[ENT]["state"] = "0"
    assert step(vp, t + 30) == 0
    assert step(vp, t + 60) == 0
    assert not vp.notifier.open_keys() and len(writes(ha)) == n
