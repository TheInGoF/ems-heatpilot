"""0.84.8: Der Brenner lief lange durch, Räume warten noch – dann höchstens 15 statt 25 min Sperre.

Die Abnahme aus den Raummodellen kann zu klein sein. Lief der Brenner fürs Heizen lange am Stück, nehmen die Räume die
Wärme ab, egal was das Modell sagt (``analysis.longest_run``, ``boiler_period.want``)."""

import pytest
from heatpilot import analysis, valve_dry
from heatpilot import boiler_period as bp
from test_boiler41 import T0, climate, house
from test_boiler_period48 import per_calls, setup, step
from test_takt742 import _target


def burner(store, *runs):
    """Läufe als (Beginn, Ende) in Minuten vor ``T0``; Ende None = läuft noch."""
    for a, b in runs:
        store.add_burner_event(T0 - a * 60, True)
        if b is not None:
            store.add_burner_event(T0 - b * 60, False)


@pytest.fixture
def store(tmp_path):
    return house(tmp_path)[0].store


def test_longest_run_counts_finished_and_running(store):
    assert analysis.longest_run(store, T0) is None
    burner(store, (100, 30), (29, 28.5), (4, None))
    assert analysis.longest_run(store, T0) == pytest.approx(70)  # der lange Lauf endete in der letzten Stunde
    assert analysis.longest_run(store, T0 + 31 * 60) == pytest.approx(35)  # jetzt zählt der Lauf, der noch andauert
    assert analysis.heat_runs(store, T0 - 3600, T0) == (pytest.approx(35.25), 2)  # Mittel wie bisher, ohne laufenden


def test_longest_run_over_hours_but_not_without_end(store):
    burner(store, (300, None))
    assert analysis.longest_run(store, T0) == pytest.approx(300)  # kaltes Haus: heizt stundenlang durch
    assert analysis.longest_run(store, T0 + 8 * 3600) is None     # Aufzeichnungslücke


def test_hot_water_is_no_proof_for_the_rooms(store):
    burner(store, (50, 10))
    store.add_sample(T0 - 30 * 60, {"dhw": 1})
    assert analysis.longest_run(store, T0) is None


# ------------------------------------------------------------------ Regel
def test_long_run_and_waiting_rooms_get_the_medium_lock():
    long = {"cycling": False, "starts_h": 2, "run_min": 41.0, "long_min": 82.0}
    assert bp.want(_target(cycling=long), 25) == (
        15, "Küche warten auf Wärme, der Brenner lief 82 min am Stück – mittlere Sperre")
    assert bp.want(_target(cycling=long), 40)[0] == 15               # auch bei höherem Grundwert
    assert bp.want(_target(cycling=long, load=38), 25)[0] == 5       # Abnahme reicht: weiter am kürzesten
    assert bp.want(_target(cycling=long, waiting=[]), 25)[0] == 25   # kein Raum wartet
    assert bp.want(_target(cycling={**long, "long_min": 19.0}), 25)[0] == 25
    assert bp.want(_target(cycling={**long, "long_min": None}), 25)[0] == 25


def test_cycling_still_gets_the_long_lock():
    cyc = {"cycling": True, "starts_h": 4, "run_min": 8.0, "long_min": 22.0}
    assert bp.want(_target(cycling=cyc), 25) == (25, "Kessel taktet (4 Starts in 1 h) – lange Sperre")


# ------------------------------------------------------------------ im Ablauf
def test_written_during_the_long_run(tmp_path):
    eng, ha, bc = setup(tmp_path, enough=False)  # Abnahme unbekannt, Wz wartet
    burner(eng.store, (10, None))
    step(bc, T0)
    assert per_calls(ha) == [] and bc.period.view["value"] == 25  # 10 min Lauf sagen noch nichts
    step(bc, T0 + 600)
    assert per_calls(ha) == [15] and "lief 20 min am Stück" in bc.period.view["reason"]
    climate(eng, "climate.wz", 21.0, 21.0, hvac_action="heating")  # am Soll: niemand wartet
    step(bc, T0 + 630)
    assert bc.period.view["value"] == 25


def test_the_short_restart_after_a_long_run_does_not_count_as_cycling(store):
    burner(store, (100, 18), (17.5, 17))  # langer Lauf, danach der Start für 30 s
    cyc = {**valve_dry.cycling(store, T0), "long_min": analysis.longest_run(store, T0)}
    assert not cyc["cycling"] and bp.want(_target(cycling=cyc), 25)[0] == 15
