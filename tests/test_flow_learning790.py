"""Lernende Heizkurve – nur bei gehaltenem Soll, bestätigtem Vorlauf und gemessenen Heiztakten."""

from dataclasses import replace

import pytest

from heatpilot import flow_learning as flow
from heatpilot.boiler_flow import Target
from test_boiler41 import FLOW, T0, house, shows
from test_control34 import climate

KEY = "climate.wz"


def setup(tmp_path):
    eng, ha, bc = house(tmp_path, temp=21)
    eng.control_loop.rooms[KEY] = {"phase": "komfort", "desired": 21}
    shows(eng, 41, True)
    target = Target(True, 41, "Wz hält 21 °C", base=41, hi=65, t_out=5)
    return eng, ha, bc, target


def feed(eng, bc, target, i, confirmed=True, **override):
    ts = T0 + i * 300
    bc.view = {"ts": ts - 10, "target": target, "current": {"flow": target.flow if confirmed else target.flow + 2}}
    sample = {"t_out": target.t_out, "heat_min": 100 + i * 2, "heat_starts": 5 + i // 8, **override}
    flow.observe(eng, ts, ts, sample, [eng.room_reading(eng.found.rooms[0])])
    return ts


def test_confirmed_hold_then_lower_once_and_rollback_on_deficit(tmp_path):
    eng, ha, bc, target = setup(tmp_path)
    for i in range(24):
        ts = feed(eng, bc, target, i)
        assert flow.adjust(bc, target, ts) == target
    ts = feed(eng, bc, target, 24)
    reduced = flow.adjust(bc, target, ts)
    assert reduced.flow == 40 and reduced.base == 41 and reduced.curve_k == 1
    assert target.flow == 41 and "Heizkurve" in reduced.reason
    assert flow.adjust(bc, replace(target, t_out=4.9), ts).flow == 41
    assert flow.adjust(bc, target, ts + 500).flow == 41  # keine veralteten Zählerdaten
    climate(eng, KEY, 20.7, 21)
    assert flow.adjust(bc, target, ts).flow == 41
    cell = eng.learning["curve"]["bands"]["5"]
    assert cell["trim"] == 0 and cell["until"] == ts + flow.DAY
    climate(eng, KEY, 21, 21)
    assert flow.adjust(bc, target, ts).flow == 41
    assert not ha.payloads


def test_actual_boiler_plan_limits_and_charge_override(tmp_path):
    eng, ha, bc, target = setup(tmp_path)
    for i in range(25):
        ts = feed(eng, bc, target, i)
    bc.plan(ts)
    actual = bc.view["target"]
    assert actual.curve_k == 1 and actual.flow == actual.base - 1
    assert not any(w == "flow" for w, *_ in bc.pending)  # vorhandene 10-min-Sperre
    for extra in (dict(stall_k=1), dict(boost_wanted=True), dict(boost_k=2), dict(waiting=["Wz"]),
                  dict(charging=True), dict(limited=True), dict(heating=False), dict(idle=True),
                  dict(load=41), dict(flow=35, base=35)):
        assert flow.adjust(bc, replace(target, **extra), ts).curve_k == 0
    eng.states[FLOW]["attributes"]["min"] = 41
    assert flow.adjust(bc, target, ts).curve_k == 0
    assert not ha.payloads


@pytest.mark.parametrize("reason", ["manual", "boost", "window", "night", "dry", "gap", "counter",
                                    "charging", "unconfirmed", "pause", "stale"])
def test_no_experiments_without_clean_data(tmp_path, reason):
    eng, ha, bc, target = setup(tmp_path)
    if reason in ("manual", "boost"):
        eng.control_loop.rooms[KEY][reason] = True
    if reason == "window":
        eng.found.rooms[0].sensors = [{"kind": "door", "entity": "binary_sensor.door"}]
        eng.states["binary_sensor.door"] = {"state": "on"}
    if reason == "night":
        eng.control_loop.rooms[KEY]["phase"] = "nacht"
    if reason == "dry":
        eng.cfg.boiler_control = "trocken"
    if reason == "charging":
        target.charging = True
    if reason == "pause":
        bc.state["paused"] = True
    if reason == "stale":
        eng.states[KEY]["last_updated"] = "2020-01-01T10:00:00Z"
    for i in range(25):
        if reason == "gap" and i == 12:
            continue
        extra = {"heat_starts": 0} if reason == "counter" and i == 12 else {}
        ts = feed(eng, bc, target, i, confirmed=reason != "unconfirmed", **extra)
    assert flow.adjust(bc, target, ts).curve_k == 0
    assert not any(b.get("trim") for b in eng.learning["curve"].get("bands", {}).values())
    assert not ha.payloads


def test_shorter_burner_cycles_restore_baseline_and_limit_trials():
    cell = {}
    for hour in range(1, 9):
        flow.accumulate(cell, T0 + hour * 3600, 3600, 28, 2, 0)
    assert cell["trim"] == 3 and cell["checks"] == 4
    flow.accumulate(cell, T0 + 10 * 3600, 7200, 40, 5, 0)
    assert cell["trim"] == 0 and "Brenner" in cell["reason"]
    flow.accumulate(cell, T0 + 12 * 3600, 7200, 50, 2, 0)
    assert cell["trim"] == 0


def test_lower_flow_survives_wait_until_boiler_confirms(tmp_path):
    from test_boiler41 import calls, step
    eng, ha, bc, target = setup(tmp_path)
    for i in range(25):
        ts = feed(eng, bc, target, i)
    for offset in range(0, 601, 30):
        if offset in (300, 600):
            # Die Zähler melden weiter, obwohl der Kessel noch den alten Sollwert zeigt.
            flow.observe(eng, ts + offset, ts + offset,
                         {"t_out": 5, "heat_min": 148, "heat_starts": 8}, [eng.room_reading(eng.found.rooms[0])])
            assert "prev" not in eng.learning["curve"]
        step(bc, ts + offset)
        assert bc.view["target"].curve_k == 1
        if offset < 600:
            assert not calls(ha)
    assert calls(ha) == [("number", "set_value", FLOW, {"value": 40})]
    shows(eng, 40, True)
    step(bc, ts + 660)
    step(bc, ts + 870)
    flow.observe(eng, ts + 900, ts + 900,
                 {"t_out": 5, "heat_min": 150, "heat_starts": 8}, [eng.room_reading(eng.found.rooms[0])])
    assert eng.learning["curve"]["prev"][4] == 1
    assert len(calls(ha)) == 1


def test_partial_reduction_evaluates_short_cycles_even_below_15_minutes(tmp_path):
    eng, ha, bc, target = setup(tmp_path)
    for i in range(25):
        ts = feed(eng, bc, target, i)
    cell = eng.learning["curve"]["bands"]["5"]
    cell["trim"] = 3
    limited = flow.adjust(bc, replace(target, load=40), ts)
    assert limited.curve_k == 1
    for i in range(25, 50):
        feed(eng, bc, limited, i, heat_min=148 + (i - 25) // 2, heat_starts=8 + (i - 25) // 6)
    assert cell["minutes"] == 12 and cell["starts"] == 4
    assert cell["trim"] == 0 and "Brenner" in cell["reason"]


def test_missing_counters_suspend_active_trial_immediately(tmp_path):
    eng, _, bc, target = setup(tmp_path)
    for i in range(25):
        ts = feed(eng, bc, target, i)
    reduced = flow.adjust(bc, target, ts)
    assert reduced.curve_k == 1
    ts = feed(eng, bc, reduced, 25, heat_min=None)
    assert flow.adjust(bc, target, ts).curve_k == 0
    assert "prev" not in eng.learning["curve"]
