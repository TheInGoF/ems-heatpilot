"""0.82: Warmwasser im leeren Haus – der Speicher kühlt aus, die Desinfektion wird ausgesetzt und nachgeholt
(Ingo, 25.12.2026: „Wasser Speicher away Temperatur ist 35. Ist das logisch oder ganz aus?“)."""

import asyncio
import time
from datetime import datetime, timedelta
from unittest import mock

import pytest

import test_dhw_control38 as w38
from heatpilot import dhw_away, dhw_disinfect
from heatpilot.config import Config
from heatpilot.dhw import DhwModel
from heatpilot.dhw_control import DhwControl
from heatpilot.dhw_entity import check_call
from heatpilot.dhw_rule import LOW_C, decide, unrounded, wish
from heatpilot.dhw_target import AWAY, VACATION
from heatpilot.dhw_target import recommend as rec
from heatpilot.disinfect_control import DisinfectControl
from heatpilot.presence import PersonLearner
from heatpilot.values import local
from test_disinfect42 import SUN, actions, house, notes, shows, step, switches, ts_of, view

CFG = Config(dhw_min_temp=30, dhw_comfort_temp=50, dhw_max_temp=55)
NOW = datetime(2026, 12, 25, 12, 0).astimezone()
AWAY_REC = {"target": LOW_C, "why": AWAY, "drop": True, "away": True}
HOME_REC = {"target": 50, "why": "jemand zu Hause", "drop": False, "away": False}
DAY = 86400


def model(rate=20.0):
    m = DhwModel()
    m.charge_rate_kh = rate
    return m


# ------------------------------------------------------------------ Speicher auskühlen
@pytest.mark.parametrize("vacation,why", [(False, AWAY), (True, VACATION)])
def test_tank_cools_down_in_the_empty_house(vacation, why):
    r = rec(model(), NOW, False, None, CFG, hyst=-5, vacation=vacation, low=LOW_C)
    assert (r["target"], r["hold"], r["drop"], r["away"]) == (15, 10.0, True, True)
    assert r["reason"] == f"{why} – Speicher darf bis 10 °C fallen"
    r = rec(model(), NOW, False, None, CFG, hyst=-5, vacation=vacation)  # ohne Entität: Minimum
    assert (r["target"], r["hold"]) == (35, 30.0)


def test_night_and_people_at_home_keep_the_minimum():
    cfg = Config(dhw_min_temp=30, dhw_comfort_temp=50, dhw_max_temp=55, night_start="22:00", night_end="06:00")
    night = rec(model(), NOW.replace(hour=23), True, None, cfg, hyst=-5, temp=45, low=LOW_C)
    assert night["target"] in (35, 50) and night["target"] != LOW_C and not night["away"]
    assert rec(model(), NOW, True, None, CFG, hyst=-5, low=LOW_C)["target"] >= 50


def test_cold_tank_starts_earlier_before_the_arrival():
    def target(hours, **kw):
        return rec(model(), NOW, False, NOW + timedelta(hours=hours), CFG, hyst=-5, low=LOW_C, **kw)["target"]
    assert (target(1.6), target(1.4)) == (15, 50)                       # ab 30 °C: 1 h + 0,5 h Puffer
    assert (target(2.2, cold=18.0), target(2.0, cold=18.0)) == (15, 50)  # ab 18 °C: 1,6 h + 0,5 h


@pytest.mark.parametrize("low,target", [(30, 30), (30.4, 31), (20, 30), (33, 33), (45, 35), (None, 35), (LOW_C, 15)])
def test_lowest_value_of_the_boiler_counts(low, target):
    """0.82.1: nie unter dem Minimum, nie über Minimum + Hysterese."""
    r = rec(model(), NOW, False, None, CFG, hyst=-5, low=low)
    assert (r["target"], r["hold"], r["away"]) == (target, target - 5, True)
    night = rec(model(), NOW.replace(hour=23), True, None, CFG, hyst=-5, temp=45, low=low)
    assert night["target"] >= 35  # jemand da: wie bisher


def test_unknown_arrival_never_keeps_the_cold_setpoint():
    kw = {"hyst": -5, "unknown_from": NOW, "low": LOW_C}
    for cold in (15, 30):
        assert rec(model(), NOW, False, None, CFG, current_set=cold, **kw)["target"] == 35
    assert rec(model(), NOW, False, None, CFG, current_set=50, **kw)["target"] == 50


def test_only_this_one_value_below_the_minimum_can_be_written():
    assert (wish(15, CFG), unrounded(15, CFG), wish(16, CFG), wish(14, CFG)) == (15, 15, 30, 30)
    assert decide(15, 35.0, 0, exact=15).write
    state = {"state": "35", "attributes": {"unit_of_measurement": "°C", "min": 0, "max": 254,
                                           "friendly_name": "Boiler WWK"}}
    check_call(w38.ENT, w38.ENT, (30, 55), {"value": 15}, state)
    for bad in (14, 16, 29, 56, 15.0, True):
        with pytest.raises(PermissionError):
            check_call(w38.ENT, w38.ENT, (30, 55), {"value": bad}, state)
    state["attributes"]["min"] = 30
    with pytest.raises(PermissionError):
        check_call(w38.ENT, w38.ENT, (30, 55), {"value": 15}, state)


def tank(tmp_path, lowest=0):
    eng, ha, dc = w38.make(tmp_path, entity_state="35", dhw_min_temp=30, dhw_comfort_temp=50, dhw_max_temp=55)
    eng.states[w38.ENT]["attributes"]["min"] = lowest
    return eng, ha, dc


def test_boiler_accepts_the_low_setpoint(tmp_path):
    eng, ha, dc = tank(tmp_path)
    t = int(time.time())
    assert dhw_away.low_set(eng, t) == LOW_C
    assert w38.step(eng, dc, t, 15) and ha.writes()[-1]["service_data"] == {"value": 15}
    w38.boiler(eng, 15)
    assert dc.verify(t + 61) and dc.state["last_check"]["ok"]
    assert dhw_away.low_set(eng, t + 61) == LOW_C and "lowest" not in dc.state
    assert w38.step(eng, dc, t + 400, 50) and ha.writes()[-1]["service_data"] == {"value": 50}  # Rückkehr


def test_boiler_makes_30_of_it_and_that_stays(tmp_path):
    """25.12.2026, 09:45: 15 °C geschrieben, Kessel zeigt 30 °C – 0.82.0 stellte fünf Minuten später wieder 35 °C ein."""
    eng, ha, dc = tank(tmp_path)
    t = int(time.time())
    w38.step(eng, dc, t, 15)
    w38.boiler(eng, 30)                     # Kessel begrenzt von selbst
    assert dc.verify(t + 61)
    assert dc.state["lowest"] == {"ts": t + 61, "value": 30.0} and not dc.state.get("fails") and not dc.paused()
    row = dc.as_dict(t + 70)["log"][0]        # 0.83.1: stand rot als „nicht übernommen 15 °C“ im Protokoll
    assert (row["action"], row["value"]) == ("lowest", 30.0)
    assert row["reason"] == "tiefer geht der Kessel nicht, geschrieben waren 15 °C"
    assert dc.state["last_check"]["ok"] and dc.state["last_check"]["value"] == 30
    asyncio.run(eng.notifier.flush())
    assert not ha.notes() and not eng.notifier.open_keys()
    assert dhw_away.low_set(eng, t + 6 * DAY) == 30 and dhw_away.low_set(eng, t + 8 * DAY) == LOW_C
    n = len(ha.writes())
    for i in range(1, 20):
        target = rec(model(), NOW, False, None, CFG, hyst=-5, low=dhw_away.low_set(eng, t + i * 300))["target"]
        assert target == 30 and not w38.step(eng, dc, t + i * 300, target)
    assert len(ha.writes()) == n and not dc.state.get("foreign") and "30 °C seit" in dc.status_text(t + 6000)
    assert w38.step(eng, dc, t + 7000, 50)  # Rückkehr


def test_boiler_that_ignores_the_low_setpoint_gets_the_usual_one(tmp_path):
    eng, ha, dc = tank(tmp_path)
    t = int(time.time())
    w38.boiler(eng, 50)
    assert w38.step(eng, dc, t, 15)
    assert dc.verify(t + 61) and dhw_away.low_set(eng, t + 61) == 50  # zeigt weiter 50 °C
    assert dc.as_dict(t + 70)["log"][0]["action"] == "check_failed" and not dc.state["last_check"]["ok"]
    assert rec(model(), NOW, False, None, CFG, hyst=-5, low=50)["target"] == 35
    assert w38.step(eng, dc, t + 400, 35) and ha.writes()[-1]["service_data"] == {"value": 35}


def test_boiler_that_drops_the_low_setpoint_later_is_no_foreign_writer(tmp_path):
    eng, ha, dc = tank(tmp_path)
    t = int(time.time())
    w38.step(eng, dc, t, 15)
    w38.boiler(eng, 15)
    dc.verify(t + 61)
    w38.step(eng, dc, t + 400, 15)
    w38.boiler(eng, 40)
    w38.step(eng, dc, t + 700, 15)
    assert dc.state["lowest"] == {"ts": t + 700, "value": 40.0} and not dc.state.get("foreign")
    w38.boiler(eng, 45)                     # danach zählt eine fremde Änderung wieder
    dc.state.pop("check", None)
    w38.step(eng, dc, t + 730, 35)
    assert dc.state["foreign"]


def test_low_setpoint_needs_an_entity_that_allows_it(tmp_path):
    eng, _, dc = tank(tmp_path, lowest=30)
    assert dhw_away.low_set(eng, time.time()) == 30
    eng.states[w38.ENT]["attributes"].pop("min")
    assert dhw_away.low_set(eng, time.time()) == LOW_C
    dc.entity_id = None
    assert dhw_away.low_set(eng, time.time()) is None


def test_engine_and_status_use_it(tmp_path):
    eng, _, dc = tank(tmp_path)
    with mock.patch("heatpilot.engine_dhw.guards.check_dhw", return_value={"ok": True, "reasons": []}):
        _, (hold, top) = eng.dhw_recommend(int(time.time()), {"vacation": 1, "dhw_set": 35, "dhw_temp": 34})
    assert eng.dhw_rec["target"] == top == 15 and hold == 10.0
    eng.cfg.dhw_control = "aus"
    dc.state["stopped"] = {"ts": int(time.time()), "value": 15}
    assert "behält 15 °C (so lädt er den Speicher nicht)" in dc.hints(int(time.time()))[0]


# ------------------------------------------------------------------ Desinfektion aussetzen und nachholen
def empty_house(tmp_path, away_days=5.0, **kw):
    """Termin So 17:30; seit ``away_days`` Tagen vor dem Termin ist niemand da."""
    eng, ha, dc = house(tmp_path, tank=20.0, dhw_min_temp=30, **kw)
    t = ts_of(SUN)
    p = PersonLearner(person="person.a")
    p.observe(local(t - int(away_days * DAY)), False, 5.0)
    eng.persons = {"person.a": p}
    eng.dhw_rec = dict(AWAY_REC)
    step(eng, dc, t - 3600)                 # ab jetzt zählen Termine
    return eng, ha, dc, t


def comes(eng, ts):
    """Jemand kommt nach Hause."""
    eng.persons["person.a"].observe(local(ts), True, 0.0)
    eng.dhw_rec = dict(HOME_REC)


def test_disinfection_is_postponed_and_caught_up(tmp_path):
    eng, ha, dc, t = empty_house(tmp_path)
    assert not step(eng, dc, t + 30) and not switches(ha) and not notes(ha)
    assert dc.state["owed"]["label"] == "So 17:30" and "disinfect_skipped" in actions(eng)
    assert eng.cfg.disinfect_triggered is None and not dhw_disinfect.plan_counts(eng.dhw, eng.cfg, local(t + 30))
    v = view(eng, dc, t + 60)
    assert v["text"] == "Desinfektion: im leeren Haus ausgesetzt" and v["uncounted"] == dhw_away.PAUSED
    assert v["waiting"]["why"].startswith("niemand zu Hause")
    assert not step(eng, dc, t + 2 * DAY) and not switches(ha)
    eng.dhw_rec = {**HOME_REC, "why": "vor der Ankunft aufheizen"}
    back = t + 3 * DAY
    assert not step(eng, dc, back - 60) and dc.state["owed"]  # 0.83: unterwegs noch nicht
    comes(eng, back - 30)
    assert step(eng, dc, back) and len(switches(ha)) == 1
    assert "owed" not in dc.state and dc.state["run"]["label"] == "So 17:30 (nachgeholt)"
    step(eng, dc, back + 30)
    assert notes(ha) == ["Desinfektion So 17:30 (nachgeholt) läuft – Vorsicht, das Warmwasser wird bis etwa 76 °C heiß"]
    assert not eng.notifier.open_keys()
    assert dc.state["run"]["deadline"] - back > 3600 + 1.5 * 3600  # lädt ab 20 °C, nicht ab dem Komfortwert
    shows(eng, tank=68)
    step(eng, dc, back + 9000)
    assert dc.state["last"]["ok"] and not dc.active()
    assert not step(eng, dc, back + 9100) and len(switches(ha)) == 1  # nur einmal


def test_catching_up_waits_for_the_morning_and_for_obstacles(tmp_path):
    eng, ha, dc, t = empty_house(tmp_path)
    step(eng, dc, t + 30)
    eng.dhw_rec = {"target": 35, "why": "Nacht", "drop": True, "away": False}
    eng.persons["person.a"].observe(local(t + DAY - 60), True, 0.0)
    assert not step(eng, dc, t + DAY)
    eng.dhw_rec = dict(HOME_REC)
    eng.dhw_control.state["paused"] = {"ts": t, "reason": "Test"}
    assert not step(eng, dc, t + DAY + 60) and "pausiert" in dc.state["waiting"]["why"]
    eng.dhw_control.state.pop("paused")
    assert step(eng, dc, t + DAY + 120) and "waiting" not in dc.state


@pytest.mark.parametrize("case", ["short", "home", "unknown", "arrival"])
def test_usual_appointment_stays(tmp_path, case):
    eng, ha, dc, t = empty_house(tmp_path, away_days=0.5 if case == "short" else 5)
    if case == "home":
        eng.persons["person.a"].observe(local(t - 60), True, 0.0)
        eng.dhw_rec = dict(HOME_REC)
    elif case == "unknown":
        eng.persons["person.a"].home = None
    elif case == "arrival":
        eng.dhw_rec = {**HOME_REC, "why": "vor der Ankunft aufheizen"}
    assert step(eng, dc, t + 30) and len(switches(ha)) == 1 and "owed" not in dc.state


def test_vacation_postpones_at_once(tmp_path):
    eng, ha, dc, t = empty_house(tmp_path, away_days=0.1)
    eng.dhw_rec["why"] = VACATION
    assert not step(eng, dc, t + 30) and dc.state["owed"]


def test_regular_run_in_between_settles_the_postponed_one(tmp_path):
    eng, ha, dc, t = empty_house(tmp_path)
    step(eng, dc, t + 30)
    eng.dhw_control.state["paused"] = {"ts": t, "reason": "Test"}
    comes(eng, t + 7 * DAY - 90)
    step(eng, dc, t + 7 * DAY - 60)
    eng.dhw_control.state.pop("paused")
    assert step(eng, dc, t + 7 * DAY + 30) and len(switches(ha)) == 1
    shows(eng, tank=68)
    step(eng, dc, t + 7 * DAY + 9000)
    assert not step(eng, dc, t + 7 * DAY + 9030) and len(switches(ha)) == 1 and "owed" not in dc.state


def test_regular_appointment_soon_after_catching_up_is_skipped(tmp_path):
    eng, ha, dc, t = empty_house(tmp_path)
    step(eng, dc, t + 30)
    comes(eng, t + 7 * DAY - 6 * 3600 - 60)
    assert step(eng, dc, t + 7 * DAY - 6 * 3600)
    shows(eng, tank=68)
    step(eng, dc, t + 7 * DAY - 3 * 3600)
    assert not step(eng, dc, t + 7 * DAY + 30) and len(switches(ha)) == 1


def test_missed_in_the_empty_house_gives_no_alarm(tmp_path):
    eng, ha, dc, t = empty_house(tmp_path)
    assert not step(eng, dc, t + 20 * 3600) and dc.state["owed"] and not notes(ha)  # HeatPilot lief zum Termin nicht


def test_appointment_switched_off_and_dry_run(tmp_path):
    eng, ha, dc, t = empty_house(tmp_path)
    step(eng, dc, t + 30)
    eng.cfg.dhw_disinfect_day = ""
    step(eng, dc, t + 60)
    assert "owed" not in dc.state
    eng, ha, dc, t = empty_house(tmp_path / "dry", mode="trocken")
    step(eng, dc, t + 30)
    assert "owed" not in dc.state and actions(eng) == ["disinfect_dry"]


def test_restart_keeps_it_and_waits_for_the_first_reading(tmp_path):
    eng, ha, dc, t = empty_house(tmp_path)
    eng.dhw_rec, eng.control_loop = None, object()
    assert not step(eng, dc, t + 30) and "owed" not in dc.state and not switches(ha)
    eng.dhw_rec = dict(AWAY_REC)
    step(eng, dc, t + 60)
    again = DisinfectControl(eng, dc.control, eng.notifier, (dc.entity_id, dc.entity_source))
    assert again.state["owed"]["label"] == "So 17:30"
    eng.dhw_rec = None
    assert not step(eng, again, t + 90) and again.state["owed"]
    assert DhwControl(eng, None, None, (w38.ENT, "erkannt")).state is not None
