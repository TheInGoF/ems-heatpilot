"""0.80: Nachfüllen erkennen – langsames Füllen, Aufheizen, Pumpenwechsel; Liste für den Heizungsbauer
(Anlass: Die Füllung vom 23.12.2026, 1,0 → 1,6 bar in 2 min, stand in keiner Liste)."""

from heatpilot import refill
from test_anlage76 import events, make, sample

T0 = 1_795_000_000


def points(rows):
    """[(Minute, bar, Pumpe, Rücklauf)] → Punkte von ``refill``."""
    return [(T0 + m * 60, p, pump, ret, 45.0) for m, p, pump, ret in rows]


def test_slow_filling_in_small_steps():
    rows = [(0, 1.0, 1, 38), (5, 1.0, 1, 38), (10, 1.2, 1, 36), (15, 1.4, 1, 33), (20, 1.6, 1, 32), (25, 1.6, 1, 33)]
    (hit,) = refill.find(points(rows))
    assert (hit["from"], hit["to"], hit["ts"]) == (1.0, 1.6, T0 + 900)


def test_heating_up_is_no_refill():
    rows = [(0, 0.7, 1, 25), (5, 0.8, 1, 31), (10, 1.0, 1, 37), (15, 1.1, 1, 41), (20, 1.1, 1, 42)]
    assert refill.find(points(rows)) == []


def test_pump_start_is_no_refill():
    rows = [(0, 1.0, 0, 30), (5, 1.0, 0, 30), (10, 1.3, 1, 30), (15, 1.3, 1, 30), (20, 1.0, 0, 30)]
    assert refill.find(points(rows)) == []


def test_filled_during_a_gap():
    assert len(refill.find(points([(0, 0.5, 1, 35), (600, 1.4, 1, 35)]))) == 1
    assert refill.find(points([(0, 0.5, 1, 35), (600, 0.8, 1, 35)])) == []       # 0,3 bar nach 10 h: zu wenig
    assert refill.find(points([(0, 0.5, 1, 35), (2 * 1440, 1.4, 1, 35)])) == []  # Lücke über einen Tag


def test_without_return_sensor_only_large_steps_count():
    assert refill.find(points([(0, 0.7, 1, None), (10, 1.1, 1, None)])) == []
    assert len(refill.find(points([(0, 0.7, 1, None), (10, 1.5, 1, None)]))) == 1


def test_merge_keeps_one_entry_per_filling():
    known = [{"ts": T0, "from": 0.5, "to": 1.3}]
    found = [{"ts": T0 + 300, "from": 0.6, "to": 1.4, "flow": 40}, {"ts": T0 + 86400 * 9, "from": 0.8, "to": 1.5}]
    everything, new = refill.merge(known, found)
    assert [(r["from"], r["to"]) for r in everything] == [(0.5, 1.4), (0.8, 1.5)] and new == [found[1]]


def test_first_run_lists_old_fillings_without_events(tmp_path):
    _, store, _, health = make(tmp_path)
    for day, press in ((0, 0.5), (10, 0.6)):
        for i in range(6):
            sample(store, T0 + day * 86400 + i * 300, press if i < 3 else 1.5, 1)
    health.step(T0 + 12 * 86400)
    assert [(r["from"], r["to"]) for r in health.state["refills"]] == [(0.5, 1.5), (0.6, 1.5)]
    assert events(store, "refill") == []
    for i in range(6):
        sample(store, T0 + 20 * 86400 + i * 300, 0.7 if i < 3 else 1.4, 1)
    health.step(T0 + 20 * 86400 + 1800)
    assert len(health.state["refills"]) == 3
    assert [e["text"] for e in events(store, "refill")] == ["Anlage nachgefüllt: 0,7 bar → 1,4 bar"]
