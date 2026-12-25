"""0.83: Spülphase nach der nachgeholten Desinfektion (Ingo, 25.12.2026: „Dann müsste er die 70 versuchen zu halten beim
ersten Zapfen“, „ruhig 3 h“)."""

from unittest import mock

import pytest

from heatpilot import disinfect_flush as fl
from heatpilot.disinfect_control import DisinfectControl
from heatpilot.values import local
from test_dhw_away82 import AWAY_REC, DAY, HOME_REC, comes, empty_house
from test_disinfect42 import SUN, SW, actions, armed, house, notes, shows, step, switches, ts_of, view

FLUSH = ("Speicher ist heiß – jetzt die Leitungen spülen: jede Zapfstelle 3 bis 5 min ganz auf heiß. Vorsicht, das "
         "Wasser wird bis etwa 76 °C heiß")


def hot(tmp_path, home=True):
    """Ausgesetzte Desinfektion bei der Rückkehr nachgeholt, Speicher eben bei 68 °C. ``home``: noch jemand da."""
    eng, ha, dc, t = empty_house(tmp_path)
    step(eng, dc, t + 30)
    t += 3 * DAY
    comes(eng, t - 60)
    assert step(eng, dc, t)
    if not home:
        eng.persons["person.a"].observe(local(t + 60), False, 5.0)
    shows(eng, switch="on", tank=68)
    step(eng, dc, t + 5000)
    assert dc.state["last"]["ok"]
    return eng, ha, dc, t + 5000


def test_reheats_once_when_the_tank_is_drawn_empty(tmp_path):
    eng, ha, dc, t = hot(tmp_path)
    assert notes(ha)[-1] == FLUSH and dc.state["flush"]["until"] == t + 3 * 3600
    v = view(eng, dc, t + 60)
    assert v["text"] == "Desinfektion: Leitungen jetzt spülen" and "Vorsicht: sehr heiß" in v["hint"]
    shows(eng, switch="off", tank=75)
    assert not step(eng, dc, t + 3600)
    shows(eng, tank=60)
    assert not step(eng, dc, t + 7200) and len(switches(ha)) == 1
    shows(eng, tank=45)                                       # Bad
    assert step(eng, dc, t + 7230) and switches(ha) == [("turn_on", SW)] * 2
    assert actions(eng)[-1] == "disinfect_on" and not dc.active()
    shows(eng, tank=30)
    assert not step(eng, dc, t + 7300) and len(switches(ha)) == 2   # nur einmal
    assert dc.state["last"]["label"] == "So 17:30 (nachgeholt)" and dc.state["last"]["ok"]
    step(eng, dc, t + 3 * 3600)
    assert "flush" not in dc.state and len(notes(ha)) == 2 and not eng.notifier.open_keys()
    assert "spülen" not in view(eng, dc, t + 3 * 3600 + 30)["text"]


def test_boiler_that_still_heats_needs_no_second_press(tmp_path):
    eng, ha, dc, t = hot(tmp_path)
    shows(eng, switch="on", tank=50)
    assert not step(eng, dc, t + 600) and "again" not in dc.state["flush"]
    shows(eng, switch="off")
    assert step(eng, dc, t + 1200)


def test_after_three_hours_the_usual_setpoint_counts(tmp_path):
    eng, ha, dc, t = hot(tmp_path)
    shows(eng, switch="off", tank=40)
    assert not step(eng, dc, t + 3 * 3600 + 30) and "flush" not in dc.state and len(switches(ha)) == 1


def test_waits_until_someone_is_there_and_awake(tmp_path):
    eng, ha, dc, t = hot(tmp_path, home=False)                # kurz da, wieder weg
    assert dc.state["flush"] == {"ready": t} and FLUSH not in notes(ha)
    shows(eng, switch="off", tank=74)
    eng.persons["person.a"].observe(local(t + 3600), True, 0.0)
    eng.dhw_rec = {"target": 35, "why": "Nacht", "drop": True, "away": False}
    step(eng, dc, t + 3600)
    assert FLUSH not in notes(ha)
    eng.dhw_rec = dict(HOME_REC)
    step(eng, dc, t + 10 * 3600)
    assert notes(ha)[-1] == FLUSH and dc.state["flush"]["until"] == t + 13 * 3600


def test_nobody_comes_back(tmp_path):
    eng, ha, dc, t = hot(tmp_path, home=False)
    eng.dhw_rec = dict(AWAY_REC)
    shows(eng, switch="off", tank=55)
    assert not step(eng, dc, t + 11 * 3600) and dc.state["flush"]
    assert not step(eng, dc, t + 12 * 3600) and "flush" not in dc.state and FLUSH not in notes(ha)


def test_weekly_disinfection_has_no_flush(tmp_path):
    eng, ha, dc = house(tmp_path)
    armed(eng, dc)
    eng.dhw_rec = dict(HOME_REC)
    t = ts_of(SUN) + 30
    assert step(eng, dc, t)
    shows(eng, tank=68)
    step(eng, dc, t + 3000)
    shows(eng, tank=40)
    assert dc.state["last"]["ok"] and "flush" not in dc.state
    assert not step(eng, dc, t + 3600) and len(switches(ha)) == 1 and not notes(ha)


def test_failed_disinfection_has_no_flush(tmp_path):
    eng, ha, dc, t = empty_house(tmp_path)
    step(eng, dc, t + 30)
    comes(eng, t + DAY - 60)
    step(eng, dc, t + DAY)
    step(eng, dc, t + 2 * DAY)
    assert dc.state["last"]["ok"] is False and "flush" not in dc.state


@pytest.mark.parametrize("case", ["pause", "error"])
def test_obstacles(tmp_path, case):
    eng, ha, dc, t = hot(tmp_path)
    shows(eng, switch="off", tank=40)
    if case == "pause":
        eng.dhw_control.state["paused"] = {"ts": t, "reason": "Test"}
        assert not step(eng, dc, t + 600) and "again" not in dc.state["flush"]
        eng.dhw_control.state.pop("paused")
        assert step(eng, dc, t + 660)
        return
    with mock.patch.object(dc.control, "start_disinfect", side_effect=RuntimeError("weg")):
        assert not step(eng, dc, t + 600)
    assert actions(eng)[-1] == "disinfect_aborted" and not eng.notifier.open_keys()
    assert not step(eng, dc, t + 660) and len(switches(ha)) == 1


def test_switched_off_or_restarted(tmp_path):
    eng, ha, dc, t = hot(tmp_path)
    again = DisinfectControl(eng, dc.control, eng.notifier, (dc.entity_id, dc.entity_source))
    assert again.state["flush"]["until"] == t + fl.WINDOW_S
    shows(eng, switch="off", tank=40)
    eng.cfg.dhw_control = "aus"
    assert not step(eng, again, t + 60) and "flush" not in again.state
