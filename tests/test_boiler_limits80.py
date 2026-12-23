"""0.80: Heizwasser begrenzen – Heiztemperatur des Kessels auf die maximale Vorlauftemperatur (E-004) und
Ausschaltdifferenz auf den eingestellten Höchstwert; wiederholen, melden, zurückstellen."""

import pytest

from heatpilot import boiler_limits as bl
from heatpilot.boiler_flow import compute
from heatpilot.config import Config, validate
from heatpilot.control import Control
from test_boiler41 import FLOW, HEAT, T0, calls, house, step
from test_control34 import run

TOP, HYST = "number.boiler_heatingtemp", "number.boiler_boilhystoff"


def limited(tmp_path, top="90", hyst="10", **cfg_kw):
    cfg_kw = {"max_flow_temp": 55, "boiler_hyst_max": 5, **cfg_kw}
    eng, ha, bc = house(tmp_path, **cfg_kw)
    eng.found.boiler.update(heating_temp=TOP, hyst_off=HYST)
    eng.states[TOP] = {"state": top, "attributes": {"min": 0, "max": 90, "unit_of_measurement": "°C"}}
    eng.states[HYST] = {"state": hyst, "attributes": {"min": 0, "max": 20, "unit_of_measurement": "K"}}
    found = bl.entities(eng.found, eng.states)
    old = bc.control
    ctl = Control(ha, eng.store, eng.found.rooms, states=eng.states, notify_targets=eng.cfg.notify_targets,
                  boiler={"flow": FLOW, "heating": HEAT, "max": eng.cfg.max_flow_temp, "floors": [], "limits": found},
                  boiler_lock=old.boiler_lock)
    eng.boiler_limits = bl.BoilerLimits(eng, ctl, eng.notifier, found)
    return eng, ha, eng.boiler_limits


def values(ha):
    return [(e, d["value"]) for _, _, e, d in calls(ha)]


# ------------------------------------------------------------------ reine Regel
@pytest.mark.parametrize("current, want, sent, orig, out", [
    (90, 55, None, None, 55),    # zu hoch: senken
    (45, 55, None, None, None),  # am Kessel kleiner gewählt: lassen
    (55, 55, 55, 90, None),
    (55, 60, 55, 90, 60),        # Einstellung angehoben: eigener Wert geht mit …
    (5, 12, 5, 10, 10),          # … höchstens bis zum Wert von vorher
    (5, None, 5, 10, 10),        # wieder 0: zurück
    (7, None, 5, 10, None),      # inzwischen von Hand geändert: lassen
    (10, None, None, None, None),
])
def test_decide(current, want, sent, orig, out):
    assert bl.decide(current, want, sent, orig) == out


def test_settings():
    clean, errors = validate({"boiler_hyst_max": "5", "max_flow_temp": "50"})
    assert not errors and (clean["boiler_hyst_max"], clean["max_flow_temp"]) == (5, 50)
    assert validate({"boiler_hyst_max": "21"})[1]
    assert Config().boiler_hyst_max == 0 and bl.wanted("hyst", Config()) is None
    assert bl.wanted("hyst", Config(boiler_hyst_max=1)) == bl.HYST_MIN


# ------------------------------------------------------------------ Schreiben
def test_writes_both_checks_and_stays_quiet(tmp_path):
    eng, ha, lim = limited(tmp_path)
    assert run(lim.step(T0)) == 2 and values(ha) == [(TOP, 55), (HYST, 5)]
    assert run(lim.step(T0 + 30)) == 0
    eng.states[TOP]["state"], eng.states[HYST]["state"] = "55", "5"
    assert run(lim.step(T0 + 60)) == 0 and run(lim.step(T0 + 7200)) == 0
    view = lim.as_dict(T0)
    assert view["top"] == 60 and not view["values"]["top"]["open"]


def fixed(lim, what="top"):
    return lim.as_dict(T0)["values"][what]["fixed"]


def test_dial_is_accepted_for_good_without_a_message(tmp_path):
    """23.12.2026: Drehregler auf „Auto“ gibt 90 °C vor, auch EMS-ESP kann den Wert nicht ändern."""
    eng, ha, lim = limited(tmp_path, boiler_hyst_max=0)
    assert [run(lim.step(T0 + t)) for t in (0, 60, 360)] == [1, 1, 1] and not fixed(lim)  # letzter noch nicht geprüft
    assert [run(lim.step(T0 + t)) for t in (420, 3960, 5 * 86400)] == [0, 0, 0] and fixed(lim)
    eng.cfg.max_flow_temp = 50  # neue Grenze: kein neuer Versuch
    assert [run(lim.step(T0 + 6 * 86400 + t)) for t in (0, 60, 7200)] == [0, 0, 0] and fixed(lim)
    assert not eng.notifier.queue and not eng.notifier.open_keys()


def test_hysteresis_the_boiler_keeps_is_told_once(tmp_path):
    eng, ha, lim = limited(tmp_path, top="55")
    assert [run(lim.step(T0 + t)) for t in (0, 60, 360, 420, 7200)] == [1, 1, 1, 0, 0] and fixed(lim, "hyst")
    ((_, text),) = eng.notifier.queue
    assert "gibt 10 K selbst vor" in text and not eng.notifier.open_keys()


def test_dial_after_an_update_closes_the_old_message(tmp_path):
    """Stand aus 0.80.0–0.80.2: drei Versuche vorbei, Meldung offen, inzwischen eine neue Grenze."""
    eng, ha, lim = limited(tmp_path, top="55", boiler_hyst_max=0, max_flow_temp=50)
    lim.state["top"] = {"orig": 90, "sent": 55, "ts": T0 - 7200, "tries": 4, "due": T0 + 60}
    eng.notifier.problem(f"{bl.K_FAIL}:top", "Kessel nimmt …", T0 - 7200)
    before = len(eng.notifier.queue)
    assert run(lim.step(T0)) == 0 and fixed(lim)
    assert not eng.notifier.open_keys() and len(eng.notifier.queue) == before


def test_silent_retry_finds_a_boiler_that_accepts_after_all(tmp_path):
    eng, ha, lim = limited(tmp_path, boiler_hyst_max=0)
    lim.state["top"] = {"orig": 90, "sent": 55, "ts": T0 - 86400, "tries": 3, "due": T0, "fixed": True, "told": True}
    assert run(lim.step(T0)) == 1 and fixed(lim) and run(lim.step(T0 + 60)) == 0
    eng.states[TOP]["state"] = "55"
    assert run(lim.step(T0 + 90)) == 0 and not fixed(lim) and not eng.notifier.queue


def test_hysteresis_comes_back_when_switched_off(tmp_path):
    eng, ha, lim = limited(tmp_path, top="55")
    run(lim.step(T0))
    eng.states[HYST]["state"] = "5"
    run(lim.step(T0 + 60))
    eng.cfg.boiler_hyst_max = 0
    run(lim.step(T0 + 90))
    assert values(ha) == [(HYST, 5), (HYST, 10)]
    eng.states[HYST]["state"] = "10"
    run(lim.step(T0 + 150))
    assert lim.state["hyst"] == {} and run(lim.step(T0 + 180)) == 0


def test_nothing_without_heatpilot_or_with_regulator(tmp_path):
    eng, ha, lim = limited(tmp_path, mode="trocken")
    assert run(lim.step(T0)) == 0 and lim.as_dict(T0)["blocked"]
    (tmp_path / "b").mkdir()
    eng, ha2, lim = limited(tmp_path / "b", regulator=True)
    assert run(lim.step(T0)) == 0 and not calls(ha) and not calls(ha2)


@pytest.mark.parametrize("dial, hi, top", [("53", 53, 58), ("90", 55, 60), ("0", 55, 60), ("unavailable", 55, 60)])
def test_never_asks_for_more_than_the_dial_allows(tmp_path, dial, hi, top):
    """Der Kessel lehnt ein Vorlauf-Soll über seiner Heiztemperatur ab – nach drei Fehlschlägen pausierte HeatPilot."""
    eng, _, lim = limited(tmp_path, top=dial, hyst="5")
    bc = eng.boiler_control
    target, _ = compute(eng, T0, None, bc.bounds())
    assert target.hi == hi and target.flow <= hi
    assert bc.as_dict()["rules"]["flow_max"] == hi and lim.as_dict(T0)["top"] == top


def test_fallback_to_the_dial_is_no_foreign_writer(tmp_path):
    """EMS-ESP startet neu: Der Kessel zeigt kurz seine 53 °C – keine Meldung, keine Pause. 47 °C wären fremd."""
    for value, foreign in ((53, 0), (47, 1)):
        (tmp_path / str(value)).mkdir()
        eng, _, _ = limited(tmp_path / str(value), top="53")
        bc = eng.boiler_control
        step(bc, T0)
        wrote = calls(eng.boiler_control.control.ha)[0][3]["value"]
        assert wrote not in (47, 53)
        eng.states[FLOW]["state"] = str(wrote)
        step(bc, T0 + 60)
        eng.states[FLOW]["state"] = str(value)
        step(bc, T0 + 90)
        assert len(bc.state.get("foreign") or []) == foreign, value


# ------------------------------------------------------------------ Schutz in Control
def test_control_allows_only_these_two_within_bounds(tmp_path):
    eng, ha, lim = limited(tmp_path)
    ctl = lim.control
    for what, value in (("top", 56), ("top", 34), ("top", 50.0), ("hyst", 21), ("hyst", -1), ("hyst", True)):
        with pytest.raises(PermissionError):
            run(ctl.set_limit(what, value, "x"))
    with pytest.raises(PermissionError):
        run(ctl._call("number", "set_value", "number.boiler_boilhyston", {"value": 5}, "x"))
    eng.states[TOP]["state"] = "unavailable"
    with pytest.raises(PermissionError):
        run(ctl.set_limit("top", 55, "x"))
    eng.ems["thermostat"] = {"hc1_seltemp": 21.0}  # Regler am Bus
    with pytest.raises(PermissionError):
        run(ctl.set_limit("hyst", 5, "x"))
    assert not calls(ha)


def test_flow_and_limit_never_share_an_entity(tmp_path):
    eng, ha, _ = limited(tmp_path)
    ctl = Control(ha, eng.store, [], states=eng.states, boiler={"flow": FLOW, "heating": HEAT, "max": 55, "floors": [],
                                                                "limits": {"top": FLOW, "hyst": HYST}})
    assert ctl.limits == {"hyst": HYST}
