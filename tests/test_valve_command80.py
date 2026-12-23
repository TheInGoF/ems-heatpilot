"""0.80: Stellbefehle wiederholen, bis das Ventil sie zeigt – „Manual mode“, Handwert während eines offenen Befehls,
Deckel bei „von Hand mehr Wärme“, sofort nach dem Knopf (Anlass: 23.12.2026, 100 % kamen nicht an)."""

import asyncio
from types import SimpleNamespace

import pytest

from heatpilot import heat_actions, room_lead, valve_command as vc, valve_device
from heatpilot.discovery import Registry, Room
from heatpilot.valve_pid_control import HAND_HOLD_S, K_HAND, ValvePidControl
from test_valve_feedback784 import KEY, kitchen, step
from test_valve_pid51 import ENT, T0, run, writes

MANUAL = "switch.shelly_trv_manual_mode"


def switches(ha):
    return [(c[1], c[2]) for c in ha.calls if c[0] == "switch"]


def manual(eng, vp, state="off"):
    eng.valve_manual = {ENT: MANUAL}
    vp.control.manual = {MANUAL}
    eng.states[MANUAL] = {"state": state, "attributes": {}}


# ------------------------------------------------------------------ Wiederholen
def test_lost_command_is_sent_again_after_a_minute(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    assert step(vp, 0) == 1 and step(vp, 30) == 0
    assert step(vp, 60) == 1
    assert [v for _, v in writes(ha)] == [50, 51]  # der PID rechnet dabei weiter
    eng.states[ENT]["state"] = "50"
    assert step(vp, 90) == 0
    assert "check" not in vp.state["rooms"][KEY]


def test_new_target_does_not_wait_for_the_old_confirmation(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    step(vp, 0)
    eng.control_loop.rooms[KEY] = {"desired": 25, "phase": "komfort", "own": {"mode": "manuell"}}
    assert step(vp, 30) == 1
    assert writes(ha)[-1] == (ENT, 100)
    chk = vp.state["rooms"][KEY]["check"]
    assert chk["since"] == T0 and chk["tries"] == 2  # seit damals nichts bestätigt


def test_value_set_by_hand_during_an_open_command_is_kept(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    assert step(vp, 0) == 1  # 50 % unterwegs, das Ventil zeigt noch 0 %
    eng.states[ENT]["state"] = "100"  # in Home Assistant von Hand
    assert step(vp, 30) == 0
    st = vp.state["rooms"][KEY]
    assert st["hold_until"] == T0 + 30 + HAND_HOLD_S and "check" not in st
    assert vp.notifier.open_keys(K_HAND)
    assert step(vp, 600) == 0 and writes(ha) == [(ENT, 50)]


def test_button_ends_hand_hold_and_writes_at_once(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    step(vp, 0)
    eng.states[ENT]["state"] = "20"
    step(vp, 30)
    vc.hurry(vp.state["rooms"][KEY])
    assert run(vp.step_now(T0 + 31)) == 1
    assert writes(ha)[-1] == (ENT, 50)


def test_heat_button_writes_valves_immediately():
    calls = []

    async def apply():
        calls.append("soll")

    async def step_now():
        calls.append("ventile")

    eng = SimpleNamespace(control_now=lambda: calls.append("rechnen"), control_loop=SimpleNamespace(apply=apply),
                          valve_pid=SimpleNamespace(step_now=step_now))
    asyncio.run(heat_actions._write_now(SimpleNamespace(eng=eng)))
    assert calls == ["rechnen", "soll", "ventile"]


@pytest.mark.parametrize("own,desired,cap", [(None, 21, 60), ({"mode": "manuell"}, 21, 100),
                                             ({"mode": "manuell"}, 19.5, 60), ({"mode": "boost"}, 19.5, 100)])
def test_opening_cap_is_lifted_when_more_heat_is_asked_by_hand(tmp_path, monkeypatch, own, desired, cap):
    eng, _, vp = kitchen(tmp_path)
    monkeypatch.setattr("heatpilot.balance_auto.cap", lambda *_: 60.0)
    eng.control_loop.rooms[KEY] = {"desired": desired, "phase": "komfort", "own": own}
    step(vp, 0)
    assert vp.state["rooms"][KEY]["cap"] == cap


def test_state_from_079_starts_without_pause(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    old = {"rooms": {KEY: {"pause_until": T0 + 3000, "fails": 3, "last": {"ts": T0, "value": 50, "failed": True},
                           "check": {"due": T0, "value": 50}}}}
    eng.store.put("valve_pid.state", old)
    vp = ValvePidControl(eng, vp.control, vp.notifier)
    st = vp.state["rooms"][KEY]
    assert st == {}  # sonst gälte die alte Stellung als fremde Hand
    assert step(vp, 1200) == 1  # nicht mehr pausiert


# ------------------------------------------------------------------ „Manual mode“
def test_manual_mode_is_switched_on_before_the_valve_and_repeated(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    manual(eng, vp)
    step(vp, 0)
    assert [c[0] for c in ha.calls] == ["switch", "number"]
    assert switches(ha) == [("turn_on", MANUAL)]
    step(vp, 30)
    assert len(switches(ha)) == 1
    step(vp, 60)
    assert len(switches(ha)) == 2
    eng.states[MANUAL]["state"] = "on"
    step(vp, 300)
    assert len(switches(ha)) == 2


def test_change_while_the_thermostat_regulates_itself_is_no_hand(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    step(vp, 0)
    eng.states[ENT]["state"] = "50"
    step(vp, 60)
    manual(eng, vp)
    eng.states[ENT]["state"] = "7"  # das Thermostat verstellt selbst
    step(vp, 300)
    st = vp.state["rooms"][KEY]
    assert "hold_until" not in st and writes(ha)[-1][1] >= 50 and switches(ha)


def test_manual_mode_stays_untouched_without_control(tmp_path):
    eng, ha, vp = kitchen(tmp_path)
    manual(eng, vp)
    eng.cfg.control_mode = "beobachten"
    step(vp, 0)
    assert ha.calls == []


@pytest.mark.parametrize("entity,service,data,state", [
    ("switch.other", "turn_on", {}, "off"), (MANUAL, "turn_off", {}, "on"), (MANUAL, "turn_on", {"x": 1}, "off"),
    (MANUAL, "turn_on", {}, "on"), (MANUAL, "turn_on", {}, "unavailable")])
def test_guard_allows_only_switching_on(entity, service, data, state):
    with pytest.raises(PermissionError):
        room_lead.check_manual_call({MANUAL}, entity, service, data, {"state": state})
    room_lead.check_manual_call({MANUAL}, MANUAL, "turn_on", {}, {"state": "off"})


def test_control_refuses_unknown_switch(tmp_path):
    _, ha, vp = kitchen(tmp_path)
    with pytest.raises(PermissionError):
        run(vp.control.set_manual("switch.irgendwas", "Test"))
    assert ha.calls == []


def test_manual_switch_is_found_on_the_same_device_only():
    ent = [{"entity_id": "climate.trv", "device_id": "d1"}, {"entity_id": ENT, "device_id": "d1"},
           {"entity_id": MANUAL, "device_id": "d1", "original_name": "Manual mode"},
           {"entity_id": "switch.trv_boost", "device_id": "d1", "original_name": "Boost"},
           {"entity_id": "switch.other_manual_mode", "device_id": "d2"}]
    idx = Registry.of(Registry(ent, [], [])).lookup()
    room = Room(name="Küche", climate="climate.trv", managed=True, lead="ventil", valve_pos=ENT)
    assert valve_device.manual_switches([room], idx) == {ENT: MANUAL}
    assert valve_device.manual_switches([Room(name="x", climate="climate.x")], idx) == {}
