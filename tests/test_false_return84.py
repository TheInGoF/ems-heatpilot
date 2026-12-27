"""0.84.2: Eine Fahrt zu einem anderen Ziel galt als Heimweg – Speicher und Räume heizten für niemanden."""

from datetime import datetime, timedelta

import pytest

from heatpilot import approach, dhw_lead
from heatpilot.config import Config
from heatpilot.dhw import DhwModel
from heatpilot.dhw_target import recommend
from heatpilot.presence import PersonLearner, next_arrival

CFG = Config(dhw_min_temp=30, dhw_comfort_temp=50, dhw_max_temp=55, night_start="23:00", night_end="05:00")
START = datetime(2026, 2, 10, 14, 20).astimezone()
STEP = timedelta(minutes=5)
# Entfernungen je 5 min (Beispielfahrt); das zweite Handy meldete 30 min lang nichts Neues
FIRST = [141.8, 141.3, 139.7, 138.7, 134.1, 134.1, 127.8, 121.4, 115.0, 109.4, 102.5, 98.1, 92.4,
         90.8, 90.8, 90.8, 90.8, 90.8]
SECOND = [141.8, 141.3, 139.9, 138.5, 138.5, 133.4, 127.6, 124.7, 124.7, 124.7, 124.7, 124.7, 124.7,
          90.8, 90.8, 90.8, 90.8, 90.8]
# Speicher je 5 min: Duschen mit Nachladen, übliche Nachladung
SHOWER = [(39.8, 0), (33.0, 1), (25.8, 1), (33.5, 1), (40.2, 1), (46.0, 1), (50.2, 1), (51.8, 0)]
SHORT = [(45.1, 0), (47.0, 1), (50.1, 1), (51.4, 0)]


def rows(*charges, start=1796000000):
    out = []
    for n, c in enumerate(charges):
        out += [(start + n * 40000 + i * 300, t, on) for i, (t, on) in enumerate(c)]
    return out


def model():
    m = DhwModel()
    m.charge_rate_kh, m.charges = 22.8, 195
    return m


def people():
    out = []
    for name, kmh in (("a", 50.3), ("b", 46.0)):
        p = PersonLearner(person=name)
        p.home, p.long_away, p.approach_speed_kmh, p._away_since = False, True, kmh, START - timedelta(days=3)
        for i in range(36, 0, -1):
            p.observe(START - i * STEP, False, 142.3)
        out.append(p)
    return out


def drive(first, second, seen):
    """Je Takt: (Uhrzeit, Minuten bis zur erwarteten Ankunft, Empfehlung fürs Warmwasser)."""
    ps, m, out = people(), model(), []
    for i, km in enumerate(zip(first, second)):
        now = START + i * STEP
        for p, d in zip(ps, km):
            p.observe(now, False, d)
        nxt = next_arrival(ps, now)
        eta = nxt["eta"] if nxt else None
        rec = recommend(m, now, False, eta, CFG, hyst=-5, temp=27.6, cold=27.6, low=30, seen=seen)
        out.append((now, None if eta is None else (eta - now).total_seconds() / 60, rec))
    return out


def test_a_trip_that_ends_far_from_home_heats_nothing():
    seen = dhw_lead.charges(rows(SHORT, SHOWER, SHORT))
    ticks = drive(FIRST, SECOND, seen)
    assert all(rec["drop"] and rec["target"] == 30 for _, _, rec in ticks)
    assert min(m for _, m, _ in ticks if m is not None) > 65  # auch die Räume heizen höchstens 1 h vorher


def test_on_a_real_way_home_the_water_is_hot_in_time():
    seen = dhw_lead.charges(rows(SHOWER))
    more = [max(90.8 - 6.25 * i, 0.3) for i in range(1, 16)]       # mit 75 km/h weiter bis nach Hause
    ticks = drive(FIRST[:14] + more, SECOND[:14] + more, seen)
    start = next(now for now, _, rec in ticks if not rec["drop"])
    arrival = START + 13 * STEP + timedelta(hours=90.8 / 75)
    assert timedelta(minutes=30) <= arrival - start < timedelta(minutes=50)  # Laden dauert höchstens 30 min
    assert all(not rec["drop"] for now, _, rec in ticks if now >= start)


def test_jump_after_an_old_position_counts_over_the_whole_time():
    track = list(zip((START + i * STEP for i in range(20)), SECOND))
    at = track[13][0]
    assert approach.speed_now(track[:14], at) == pytest.approx((124.7 - 90.8) / 0.5, abs=0.1)     # nicht 200 km/h
    assert approach.speed_now(track[:16], track[15][0]) == pytest.approx((124.7 - 90.8) / (40 / 60), abs=0.1)
    assert approach.speed_now(track[:17], track[16][0]) == pytest.approx(0, abs=0.1)
    steady = [(START + i * STEP, 100 - 6 * i) for i in range(5)]
    assert approach.speed_now(steady, steady[-1][0]) == pytest.approx(72)


def test_nobody_is_faster_than_130():
    """0.84.4 (Ingo: „darf nicht dazu führen, dass er denkt, man ist mit 250 km/h unterwegs“)."""
    def speed(*kms):
        track = [(START + i * STEP, km) for i, km in enumerate(kms)]
        return approach.speed_now(track, track[-1][0])
    assert speed(100, 84, 68, 52, 36) == 130                        # jede Position neu: Zug oder falscher Standort
    assert speed(100, 94, 88, 82, 20) == 130 and speed(20, 26, 32, 38, 100) == -130
    assert speed(*[115.4, 115.2, 115.5] * 2, 81.5) == pytest.approx(67.6, abs=1)    # Schwankung vor dem Sprung
    assert speed(*[115.4] * 58, 81.4) == pytest.approx(34, abs=0.1)  # stundenlang still: über die letzte Stunde
    p = PersonLearner(person="a")
    p.home = False
    for i, km in enumerate([200, 170, 140, 110, 80, 50, 20, 20]):
        p.observe(START + i * STEP, False, km)
    assert p.steady_return(START + 7 * STEP)["speed_kmh"] == 130


def rider(kms, eta_min, source="gps"):
    p = PersonLearner(person="x")
    p.track.extend((START + i * STEP, km) for i, km in enumerate(kms))
    eta = None if eta_min is None else START + timedelta(minutes=eta_min)
    return p, {"eta": eta, "source": source if eta else None}


def test_two_people_in_one_car_arrive_together():
    now = START + 6 * STEP
    often, seldom = [115, 109, 103, 97, 91, 86, 82], [115, 115, 115, 115, 115, 115, 81.5]

    def etas(*riders):
        return [None if e["eta"] is None else (e["eta"] - START).total_seconds() / 60
                for e in approach.same_car([p for p, _ in riders], [e for _, e in riders], now)]
    assert etas(rider(often, 100), rider(seldom, 40)) == [100, 100]         # das Handy mit mehr Positionen gilt
    assert etas(rider(seldom, 40), rider(often, None)) == [None, None]      # es kommt nicht näher: keine Ankunft
    assert etas(rider(often, 100), rider(seldom[:-1] + [70], 40)) == [100, 40]          # nicht am selben Ort
    assert etas(rider(often, 100), rider(seldom, 40, "gewohnheit")) == [100, 40]        # Gewohnheit bleibt
    assert etas(rider([82] * 7, None), rider(often, 60)) == [None, 60]      # einer steht, der andere fährt vorbei
    assert etas(rider(often, 60)) == [60]


def test_only_the_same_route_counts_as_one_car():
    """0.84.5 (Ingo: „nur wenn die beiden Personen scheinbar die gleiche Route haben“)."""
    now = START + 6 * STEP

    def same(p, q):
        return approach._same_route(rider(p, None)[0], rider(q, None)[0], now)
    often = [115, 109, 103, 97, 91, 86, 82]
    assert same([115, 115, 115, 115, 115, 115, 81.5], often)                # am Anfang und nach dem Sprung gleich
    assert same([115, 115, 106, 106, 106, 89, 82], often)                   # dazwischen etwas später gemeldet
    assert not same([98, 98, 98, 98, 98, 98, 81.5], often)                  # von woanders gekommen, jetzt gleich weit weg
    assert not same([115, 115, 90, 90, 90, 90, 81.5], often)                # unterwegs ganz woanders
    assert not same([115, 115, 115, 115, 115, 115, 70], often)              # jetzt nicht am selben Ort
    assert not same([82] * 7, [82, 81, 82, 81, 82, 81, 82])                 # beide an einem Ort, niemand fährt
    assert not same([], often)


def test_real_charging_time_needs_a_charge_from_that_cold_tank():
    short, shower = dhw_lead.charges(rows(SHORT)), dhw_lead.charges(rows(SHORT, SHOWER))
    assert [len(c) for c in shower] == [4, 8]
    assert dhw_lead.load_hours(short, 27.6, 50) is None and dhw_lead.load_hours([], 27.6, 50) is None
    assert dhw_lead.load_hours(shower, 27.6, 50) == 0.5
    assert dhw_lead.load_hours(shower, 27.6, 55) is None            # so warm wurde er dabei nicht
    paused = [(27.6, 0), (31.0, 1), (34.6, 0), (38.2, 1), (43.4, 1), (47.3, 1), (50.1, 1)]
    assert dhw_lead.load_hours(dhw_lead.charges(rows(paused, SHOWER)), 27.6, 50) == 0.5  # eine Pause: eine Ladung
    slow = SHOWER[:5] + [(42.0, 1), (44.0, 1)] + SHOWER[5:]
    assert dhw_lead.load_hours(dhw_lead.charges(rows(slow, SHOWER)), 27.6, 50) == pytest.approx(40 / 60)  # die längste


def test_without_such_a_charge_the_learned_rate_counts():
    now = START
    for seen, minutes, drop in ((None, 85, False), (None, 95, True), ("shower", 50, True), ("shower", 40, False)):
        charges = dhw_lead.charges(rows(SHOWER)) if seen else None
        rec = recommend(model(), now, False, now + timedelta(minutes=minutes), CFG, hyst=-5, temp=27.6, cold=27.6,
                        low=30, seen=charges)
        assert rec["drop"] is drop, (seen, minutes)
