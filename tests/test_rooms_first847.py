"""0.84.7: Nach der Rückkehr erst die Räume, dann die Desinfektion – und nach ihrem Ende sofort wieder heizen."""
import time

import pytest

from heatpilot import dhw_away
from heatpilot.discovery import Room
from heatpilot.dhw_away import ROOMS, ROOMS_MAX_S, SETTLE_S, SETTLES
from heatpilot.values import local
from test_boiler41 import FLOW, T0, actions as boiler_actions, calls
from test_boiler493 import DHW
from test_control34 import climate, run
from test_dhw_away82 import DAY, HOME_REC, comes, empty_house
from test_disinfect42 import SUN, SW, armed, house, notes, shows, step, switches, ts_of, view
from test_disinfect_flush83 import hot
from test_disinfect_hold565 import DIS, _setup


def rooms(eng, *temps, target=21.0):
    """Räume mit diesen Temperaturen, Soll 21 °C."""
    eng.found.rooms = [Room(name=f"Raum {i}", climate=f"climate.r{i}") for i in range(len(temps))]
    for r, temp in zip(eng.found.rooms, temps):
        climate(eng, r.climate, temp, target)


def back(tmp_path, *temps):
    """Ausgesetzte Desinfektion, jemand kommt ins kalte Haus."""
    eng, ha, dc, t = empty_house(tmp_path)
    step(eng, dc, t + 30)
    rooms(eng, *temps)
    t += 3 * DAY
    comes(eng, t - 30)
    return eng, ha, dc, t


@pytest.mark.parametrize("temps,cold", [((18.0, 18.0), True), ((19.9, 20.0), True), ((20.0, 20.0), False),
                                        ((17.0, 21.0, 21.0, 24.0, 21.0), False), ((), False)])
def test_the_mean_shortfall_decides(tmp_path, temps, cold):
    """Ein einzelner kalter Raum hält nichts auf, ein zu warmer gleicht nichts aus."""
    eng, *_ = house(tmp_path)
    rooms(eng, *temps)
    assert dhw_away.house_cold(eng) is cold


def test_after_the_return_the_rooms_come_first(tmp_path):
    eng, ha, dc, t = back(tmp_path, 17.0, 18.0)
    for k in range(0, 7200, 600):
        assert not step(eng, dc, t + k)
    assert not switches(ha) and dc.state["waiting"]["why"] == ROOMS and dc.state["owed"]
    assert notes(ha) == [f"Desinfektion So 17:30 folgt, sobald die Räume warm sind, spätestens um "
                         f"{local(t + ROOMS_MAX_S):%H:%M} – bis dahin möglichst nicht duschen oder baden"]
    v = view(eng, dc, t + 7200)
    assert v["text"] == "Desinfektion: wartet auf warme Räume" and "35 bis 50 min" in v["hint"]
    rooms(eng, 20.2, 20.5)
    assert step(eng, dc, t + 7230) and switches(ha) == [("turn_on", SW)] and "owed" not in dc.state
    step(eng, dc, t + 7260)
    assert "läuft – Vorsicht" in notes(ha)[-1] and dc.state["run"]["late"]


def test_the_wait_ends_after_four_hours(tmp_path):
    eng, ha, dc, t = back(tmp_path, 17.0, 18.0)
    step(eng, dc, t)
    assert not step(eng, dc, t + ROOMS_MAX_S - 30) and step(eng, dc, t + ROOMS_MAX_S)


def test_right_after_the_return_the_old_setpoint_does_not_count(tmp_path):
    """Das Raumsoll steht im ersten Moment noch auf Abwesenheit – das Haus sähe warm aus."""
    eng, ha, dc, t = back(tmp_path, 16.0, 16.5)
    rooms(eng, 16.0, 16.5, target=16.0)
    assert not step(eng, dc, t) and dc.state["waiting"]["why"] == SETTLES and not notes(ha)
    rooms(eng, 16.0, 16.5)
    assert not step(eng, dc, t + 60) and dc.state["waiting"]["why"] == ROOMS and len(notes(ha)) == 1
    rooms(eng, 21.0, 21.0)
    assert not step(eng, dc, t + SETTLE_S - 30) and step(eng, dc, t + SETTLE_S)


def test_switched_on_by_hand_starts_at_once(tmp_path):
    eng, ha, dc, t = back(tmp_path, 17.0, 18.0)
    assert not step(eng, dc, t)
    shows(eng, switch="on")
    assert step(eng, dc, t + 30) and dc.active() and dc.state["run"]["late"]


def test_the_weekly_disinfection_waits_too(tmp_path):
    eng, ha, dc = house(tmp_path)
    t = ts_of(SUN)
    rooms(eng, 17.0, 18.0)
    armed(eng, dc)
    assert not step(eng, dc, t) and not step(eng, dc, t + 3600) and not notes(ha)
    assert view(eng, dc, t + 3600)["text"] == "Desinfektion: wartet auf warme Räume"
    assert step(eng, dc, t + ROOMS_MAX_S) and dc.state["run"]["label"] == "So 17:30"


def test_the_weekly_disinfection_is_on_time_in_a_warm_house(tmp_path):
    eng, ha, dc = house(tmp_path)
    rooms(eng, 20.5, 21.0)
    armed(eng, dc)
    assert step(eng, dc, ts_of(SUN))


def test_no_second_heating_while_the_house_is_cold(tmp_path):
    eng, ha, dc, t = hot(tmp_path)
    rooms(eng, 18.0, 18.5)
    shows(eng, switch="off", tank=40)
    assert not step(eng, dc, t + 600) and "again" not in dc.state["flush"]
    rooms(eng, 20.5, 20.8)
    eng.control_loop, eng.dhw_rec = object(), None  # Neustart: noch kein Takt
    assert not step(eng, dc, t + 1800)
    eng.dhw_rec = dict(HOME_REC)
    assert step(eng, dc, t + 3600) and len(switches(ha)) == 2


# ------------------------------------------------------------------ Schalter noch an, Programm fertig
def _disinfection(eng, ha, bc, minutes, end=40, refuses=False, again=()):
    """Schalter von Minute 10 bis 70 an; der Kessel lädt mit 90 °C nur bis ``end`` (und in ``again``), danach Ruhewert
    7 °C. ``refuses``: Er nimmt bei eingeschaltetem Schalter kein Vorlauf-Soll an."""
    writes = []
    for k in range(0, minutes * 60, 30):
        t, m = T0 + k, k / 60
        climate(eng, "climate.wz", 20.0, 21.0, hvac_action="heating")
        eng.states[DIS]["state"] = "on" if 10 <= m < 70 else "off"
        loads = 11 <= m < end or m in again
        eng.states[DHW]["state"] = "on" if loads else "off"
        if loads:
            eng.states[FLOW]["state"] = "90"
        elif m == end or eng.states[FLOW]["state"] == "90":
            eng.states[FLOW]["state"] = "7"
        eng.ems, eng.ems_ts = {"boiler": {"curflowtemp": 60.0}}, time.time()
        n = len(calls(ha))
        bc.plan(t)
        run(bc.apply(t))
        for c in calls(ha)[n:]:
            if c[2] == FLOW:
                writes.append(m)
                if not (refuses and 10 <= m < 70):
                    eng.states[FLOW]["state"] = str(c[3]["value"])
    return writes


def test_heats_again_three_minutes_after_the_end(tmp_path):
    eng, ha, bc = _setup(tmp_path)
    writes = _disinfection(eng, ha, bc, 90)
    pause = [m for m in writes if m >= 10]
    assert 42 <= pause[0] <= 43 and pause[1] < 45  # nicht erst ab Minute 73
    assert "boiler_check_failed" not in boiler_actions(eng) and not bc.paused() and "program" not in bc.state


def test_the_start_is_not_taken_for_the_end(tmp_path):
    """Schalter eben eingeschaltet, der Kessel lädt noch nicht und steht auf seinem Ruhewert."""
    eng, ha, bc = _setup(tmp_path)
    eng.states[DIS]["state"], eng.states[FLOW]["state"] = "on", "7"
    for k in range(0, 1200, 30):
        assert bc.charging(T0 + k)


def test_loading_again_holds_the_setpoint_again(tmp_path):
    eng, ha, bc = _setup(tmp_path)
    writes = _disinfection(eng, ha, bc, 90, again=[50 + k / 2 for k in range(10)])
    assert [m for m in writes if 45 <= m < 50] and not [m for m in writes if 50 <= m < 57.5]
    assert [m for m in writes if 57.5 <= m < 70]


def test_a_boiler_that_waits_for_the_switch_is_no_fault(tmp_path):
    eng, ha, bc = _setup(tmp_path)
    writes = _disinfection(eng, ha, bc, 90, refuses=True)
    assert [m for m in writes if 45 <= m < 70] and "dropped" not in bc.state
    assert not eng.store.query("SELECT 1 FROM boiler_events WHERE kind = 'ignored'")
    assert not eng.notifier.open_keys() and not bc.paused()
