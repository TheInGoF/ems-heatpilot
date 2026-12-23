"""Nachfüllen erkennen. 0.80: langsames Füllen (23.12.2026, 1,0 → 1,6 bar in 2 min, stand in keiner Liste).
0.80.1: Der Druck muss höher bleiben – das Anlaufen der Pumpe (+0,3 bar) stand viermal als Füllung im PDF."""

from heatpilot import boiler_health as bh, refill
from test_anlage76 import events, make, sample

T0 = 1_795_000_000
DAY = 86400


def points(rows):
    """[(Minute, bar, Pumpe, Rücklauf)] → Punkte von ``refill``."""
    return [(T0 + m * 60, p, pump, ret, 45.0) for m, p, pump, ret in rows]


def cycle(start_min, days, low, step=5):
    """Betrieb mit taktender Pumpe: je 2 h eine Stunde aus (``low``) und eine Stunde an (``low`` + 0,3)."""
    return [(m, round(low + (0.3 if m // 60 % 2 else 0.0), 1), m // 60 % 2, 35)
            for m in range(start_min, start_min + int(days * 1440), step)]


def test_slow_filling_in_small_steps():
    rows = [*cycle(-1440, 1, 0.7), (0, 1.0, 1, 38), (5, 1.0, 1, 38), (10, 1.2, 1, 36), (15, 1.4, 1, 33), (20, 1.6, 1, 32),
            (25, 1.6, 1, 33)]
    (hit,) = refill.find(points(rows))
    assert (hit["from"], hit["to"], hit["ts"]) == (1.0, 1.6, T0 + 900)


def test_heating_up_is_no_refill():
    rows = [*cycle(-1440, 1, 0.4), (0, 0.7, 1, 25), (5, 0.8, 1, 31), (10, 1.0, 1, 37), (15, 1.1, 1, 41), (20, 1.1, 1, 42)]
    assert refill.find(points(rows)) == []


def test_pump_start_with_a_late_pressure_value_is_no_refill():
    """Wie am 25.11.2026: „Pumpe an“ ist schon da, der Druckwert noch der von „Pumpe aus“ – auch über zwei Messwerte."""
    rows = cycle(0, 3, 1.3)
    for late in (1, 2):
        spoiled = [(m, 1.3 if pump and m % 60 < 5 * late else p, pump, ret) for m, p, pump, ret in rows]
        assert refill.find(points(spoiled)) == []


def test_first_pump_start_after_a_long_pause_is_no_refill():
    rows = [(m, 0.9, 0, 22) for m in range(-3000, 0, 5)]
    rows += [(m, 0.9 if m < 10 else 1.2, 1, 22) for m in range(0, 2 * 1440, 5)]
    assert refill.find(points(rows)) == []


def test_small_filling_counts_after_a_day():
    """Kalt gefüllt und nicht deutlich über dem heißen Vortag: erst der Vergleich Tag gegen Tag entscheidet."""
    def hot(rows, start):
        return [(m, p + 0.5, pump, 55) if pump and start <= m < start + 60 else (m, p, pump, ret) for m, p, pump, ret in rows]

    before, after = hot(cycle(-1440, 1, 0.5), -1020), hot(cycle(20, 1.2, 0.9), 660)
    fill = [(0, 0.5, 0, 30), (5, 0.5, 0, 30), (10, 0.7, 0, 28), (15, 0.9, 0, 27)]
    assert refill.find(points([*before, *fill, *after[:200]])) == []
    (hit,) = refill.find(points([*before, *fill, *after]))
    assert (hit["from"], hit["ts"]) == (0.5, T0 + 900)


def test_pump_start_the_day_after_a_filling_is_not_a_second_one():
    after = [(m, 1.2 if pump and m % 60 < 10 else p, pump, ret) for m, p, pump, ret in cycle(10, 3, 1.2)]
    rows = [*cycle(-1440, 1, 0.4), (0, 0.7, 1, 35), (5, 1.5, 1, 30), *after]
    assert [(h["from"], h["to"]) for h in refill.find(points(rows))] == [(0.7, 1.5)]


def test_pump_running_all_day_after_a_filling_is_not_a_second_one():
    """Wie am 21.11.2026: nachts Pumpe aus mit 0,1 bar, um 7:20 gefüllt, dann lief die Pumpe bis 21:20 durch."""
    night = [(m, 0.1, 0, 26) for m in range(-60, 0, 5)]
    fill = [(0, 0.4, 1, 18), (5, 0.4, 1, 25), (10, 1.7, 1, 30)]
    day = [(m, 1.7, 1, 45) for m in range(15, 14 * 60, 5)]
    rows = [*cycle(-1500, 1, 0.1), *night, *fill, *day, *cycle(14 * 60, 3, 1.4)]
    assert [(h["from"], h["to"]) for h in refill.find(points(rows))] == [(0.4, 1.7)]


def test_second_filling_the_next_day_still_counts():
    rows = [*cycle(-1440, 1, 0.2), (0, 0.5, 1, 35), (5, 1.1, 1, 32)]
    rows += [(m, 1.1, 1, 40) for m in range(10, 20 * 60, 5)] + [(m, 1.7, 1, 38) for m in range(20 * 60, 24 * 60, 5)]
    assert [(h["from"], h["to"]) for h in refill.find(points([*rows, *cycle(24 * 60, 3, 1.4)]))] == [(0.5, 1.1), (1.1, 1.7)]


def test_filled_during_a_gap():
    before = cycle(-1440, 1, 0.2)
    assert len(refill.find(points([*before, (0, 0.5, 1, 35), (5, 0.5, 1, 35), (600, 1.4, 1, 35)]))) == 1
    assert refill.find(points([*before, (0, 0.5, 1, 35), (5, 0.5, 1, 35), (600, 0.8, 1, 35)])) == []
    assert refill.find(points([*before, (0, 0.5, 1, 35), (5, 0.5, 1, 35), (2 * 1440, 1.4, 1, 35)])) == []  # über einen Tag


def test_without_return_sensor_only_large_steps_count():
    before = [(m, p, pump, None) for m, p, pump, _ in cycle(-1440, 1, 0.4)]
    assert refill.find(points([*before, (0, 0.7, 1, None), (5, 0.7, 1, None), (10, 1.1, 1, None)])) == []
    assert len(refill.find(points([*before, (0, 0.7, 1, None), (5, 0.7, 1, None), (10, 1.5, 1, None)]))) == 1


def test_mark_from_the_fill_mode_counts_only_when_the_pressure_stays():
    mark = {"ts": T0 + 1800, "start": T0, "from": 0.7, "to": 1.4, "flow": 34}
    slow = [(m, round(0.7 + 0.7 * m / 40, 1), 1, 35) for m in range(0, 45, 5)]  # 0,1 bar je 5 min: kein Sprung
    assert len(refill.find(points([*cycle(-1440, 1, 0.4), *slow]), [mark])) == 1
    heat = {**mark, "to": 1.0}
    assert refill.find(points(cycle(-1440, 3, 0.7)), [heat]) == []


def test_merge_keeps_one_entry_per_filling():
    known = [{"ts": T0, "from": 0.5, "to": 1.3}]
    found = [{"ts": T0 + 300, "from": 0.6, "to": 1.4, "flow": 40}, {"ts": T0 + DAY * 9, "from": 0.8, "to": 1.5}]
    everything, new = refill.merge(known, found)
    assert [(r["from"], r["to"]) for r in everything] == [(0.5, 1.4), (0.8, 1.5)] and new == [found[1]]


def test_new_rule_rebuilds_the_list_once_without_events(tmp_path):
    _, store, _, health = make(tmp_path)

    def filled(day, low, high):
        for i in range(-300, 12):
            sample(store, T0 + day * DAY + i * 300, low if i < 0 else high, 1)

    filled(0, 0.5, 1.5)
    filled(10, 0.6, 1.5)
    old = {"refills": [{"ts": T0 + 5 * DAY, "from": 0.9, "to": 1.2}], "refill_ts": T0 + 12 * DAY - 60}  # aus 0.80.0
    store.put(bh.KV, old)
    health = bh.BoilerHealth(health.eng, health.notifier)  # Neustart eine Minute nach der letzten Suche
    health.step(T0 + 12 * DAY)
    assert [(r["from"], r["to"]) for r in health.state["refills"]] == [(0.5, 1.5), (0.6, 1.5)]
    assert events(store, "refill") == []
    filled(20, 0.7, 1.4)
    health.step(T0 + 20 * DAY + 3600)
    assert len(health.state["refills"]) == 3
    assert [e["text"] for e in events(store, "refill")] == ["Anlage nachgefüllt: 0,7 bar → 1,4 bar"]
