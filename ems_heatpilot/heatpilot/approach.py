"""Annäherungstempo aus den letzten Positionen einer Person (seit 0.84.2 eigenes Modul, vorher in ``presence``).

Meldet ein Handy lange keine neue Position, steht im Takt immer wieder dieselbe Entfernung, und dann springt sie. Als
Tempo der letzten Minuten gerechnet wären das leicht 400 km/h und eine viel zu frühe Ankunft (so heizten Speicher und
Räume einmal für niemanden). Ein solcher Sprung zählt deshalb über die ganze Zeit seit der letzten
neuen Position.
"""

from __future__ import annotations

from datetime import datetime

WINDOW_S = 900        # Regression über so viele Sekunden
MAX_KMH = 130.0       # schneller nähert sich niemand (Luftlinie): Sprung nach alter Position
SAME_KM = 0.01        # so genau gleich ist nur eine nicht erneuerte Position


def speed_now(track, now: datetime) -> float | None:
    """Annäherungsgeschwindigkeit km/h (positiv = kommt näher); ``track``: [(Zeit, km)], älteste zuerst."""
    pts = [(t, d) for t, d in track if (now - t).total_seconds() <= WINDOW_S]
    if len(pts) < 2:
        return None
    jump = _since_stale(list(track), len(pts))
    if jump is not None:
        return jump
    t0 = pts[0][0]
    xs = [(t - t0).total_seconds() / 3600 for t, _ in pts]
    ys = [d for _, d in pts]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    var = sum((x - mx) ** 2 for x in xs)
    if var < 1e-6:
        return None
    return -sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / var


def _since_stale(track: list, n: int) -> float | None:
    """Tempo seit der letzten neuen Position, wenn unter den letzten ``n`` Punkten ein Sprung nach mindestens zwei
    gleichen Positionen liegt; sonst None."""
    for i in range(len(track) - 1, max(len(track) - n, 1), -1):
        (t0, d0), (t1, d1) = track[i - 1], track[i]
        if abs(d1 - d0) <= MAX_KMH * (t1 - t0).total_seconds() / 3600 or abs(track[i - 2][1] - d0) > SAME_KM:
            continue
        first = i - 1
        while first > 0 and abs(track[first - 1][1] - d0) <= SAME_KM:
            first -= 1
        t_end, d_end = track[-1]
        return (d0 - d_end) / ((t_end - track[first][0]).total_seconds() / 3600)
    return None
