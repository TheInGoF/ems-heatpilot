"""Annäherungstempo aus den letzten Positionen einer Person (seit 0.84.2 eigenes Modul, vorher in ``presence``).

Meldet ein Handy lange keine neue Position (Stromsparmodus), steht im Takt immer wieder dieselbe Entfernung, und dann
springt sie. Als Tempo der letzten Minuten gerechnet wären das leicht 400 km/h und eine viel zu frühe Ankunft (so heizten
Speicher und Räume einmal für niemanden). Dagegen helfen drei Regeln:

* Ein Sprung zählt über die ganze Zeit seit der letzten neuen Position, höchstens über ``LOOK_BACK_S`` (0.84.2).
* Schneller als ``MAX_KMH`` ist niemand (0.84.4) – auch nicht nach einem einzelnen falschen Standort.
* Hatten zwei Personen in der letzten Stunde denselben Weg (``_same_route``, 0.84.5), fahren sie wohl zusammen: Es gilt
  das Handy mit den meisten neuen Positionen (``same_car``, 0.84.4).
"""

from __future__ import annotations

from datetime import datetime

WINDOW_S = 900        # Regression über so viele Sekunden
LOOK_BACK_S = 3600    # so weit zurück zählt die Zeit ohne neue Position, und so lange werden neue Positionen gezählt
MAX_KMH = 130.0       # schneller nähert sich niemand (Luftlinie)
SAME_KM = 0.5         # so wenig Unterschied ist GPS-Schwankung, keine neue Position
ROUTE_KM = 5.0        # so nah beieinander liegen die Entfernungen auf demselben Weg (ein Handy meldet später) …
ROUTE_MIN_KM = 10.0   # … und so weit müssen beide dabei gefahren sein


def capped(kmh: float) -> float:
    return max(-MAX_KMH, min(MAX_KMH, kmh))


def speed_now(track, now: datetime) -> float | None:
    """Annäherungsgeschwindigkeit km/h (positiv = kommt näher); ``track``: [(Zeit, km)], älteste zuerst."""
    pts = [(t, d) for t, d in track if (now - t).total_seconds() <= WINDOW_S]
    if len(pts) < 2:
        return None
    jump = _since_stale(list(track), len(pts))
    if jump is not None:
        return capped(jump)
    t0 = pts[0][0]
    xs = [(t - t0).total_seconds() / 3600 for t, _ in pts]
    ys = [d for _, d in pts]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    var = sum((x - mx) ** 2 for x in xs)
    if var < 1e-6:
        return None
    return capped(-sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / var)


def _since_stale(track: list, n: int) -> float | None:
    """Tempo seit der letzten neuen Position, wenn unter den letzten ``n`` Punkten ein Sprung nach mindestens zwei
    gleichen Positionen liegt; sonst None."""
    for i in range(len(track) - 1, max(len(track) - n, 1), -1):
        (t0, d0), (t1, d1) = track[i - 1], track[i]
        if abs(d1 - d0) <= MAX_KMH * (t1 - t0).total_seconds() / 3600 or abs(track[i - 2][1] - d0) > SAME_KM:
            continue
        first = i - 1
        while (first > 0 and abs(track[first - 1][1] - d0) <= SAME_KM
               and (t1 - track[first - 1][0]).total_seconds() <= LOOK_BACK_S):
            first -= 1
        t_end, d_end = track[-1]
        return (d0 - d_end) / ((t_end - track[first][0]).total_seconds() / 3600)
    return None


def _news(learner, now: datetime) -> int:
    """So viele neue Positionen hat das Handy in der letzten Stunde gemeldet."""
    kms = [d for t, d in learner.track if (now - t).total_seconds() <= LOOK_BACK_S]
    return sum(abs(b - a) > SAME_KM for a, b in zip(kms, kms[1:]))


def _same_route(p, q, now: datetime) -> bool:
    """Hatten beide in der letzten Stunde denselben Weg? Verglichen wird die Entfernung von zu Hause am Anfang und bei
    jeder neuen Position von ``p``; dazwischen kann dessen Handy geschwiegen haben. Ohne Fahrt kein gemeinsamer Weg."""
    other = dict(q.track)
    pts = [(t, d) for t, d in p.track if (now - t).total_seconds() <= LOOK_BACK_S and t in other]
    new = pts[:1] + [b for a, b in zip(pts, pts[1:]) if abs(b[1] - a[1]) > SAME_KM]
    kms = [d for _, d in new]
    return (len(new) > 1 and max(kms) - min(kms) >= ROUTE_MIN_KM
            and all(abs(d - other[t]) <= ROUTE_KM for t, d in [*new, pts[-1]]))


def same_car(learners: list, etas: list[dict], now: datetime) -> list[dict]:
    """GPS-Ankünfte (``PersonLearner.eta``) abgleichen: Hatte jemand denselben Weg und meldet öfter neue Positionen, gilt
    dessen Ankunft auch für den anderen – kommt der nicht näher, zählt keine der beiden. Gewohnheiten bleiben."""
    out = []
    for p, e in zip(learners, etas):
        if e["source"] == "gps":
            news, best = max(((_news(q, now), i) for i, q in enumerate(learners) if q is not p and _same_route(p, q, now)),
                             default=(0, None))
            if news > _news(p, now):
                e = etas[best] if etas[best]["source"] == "gps" else {**e, "eta": None}
        out.append(e)
    return out
