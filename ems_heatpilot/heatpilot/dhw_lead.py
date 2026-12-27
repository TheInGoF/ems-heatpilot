"""Wie lange der Speicher bis zum Soll wirklich lädt (seit 0.84.2) – aus den gespeicherten Ladungen.

Die gelernte Ladegeschwindigkeit stammt fast nur aus kurzen Nachladungen (45 → 50 °C in 10 min plus Nachlauf: rund
23 K/h). Von einem kalten Speicher aus lädt der Kessel viel schneller (28 → 50 °C in 25 min statt der gerechneten
59 min): Der Anlauf fällt nur einmal an. Vor der Ankunft (``dhw_target``) zählt deshalb die längste der letzten
``LAST_N`` Ladungen, die mindestens so tief begannen und das Soll erreichten. Ohne eine solche bleibt es bei der
gelernten Ladegeschwindigkeit.
"""

from __future__ import annotations

DAYS = 90               # so weit zurück wird gesucht
LAST_N = 5
GAP_S = 660             # kürzere Pausen gehören zur selben Ladung (zwei Messpunkte)
FROM_K = 1.0            # so viel wärmer darf der Beginn sein
TO_K = 0.5              # so nah am Soll gilt es als erreicht
CACHE_S = 6 * 3600


def charges(rows) -> list[list[tuple[int, float]]]:
    """Ladungen als Listen von (Zeit, Speichertemperatur) ab dem Messpunkt davor; ``rows``: (ts, Temperatur, lädt)."""
    out, cur, prev, last_on = [], None, None, 0
    for ts, temp, on in rows:
        if temp is None:
            continue
        if on and (cur is None or ts - last_on > GAP_S):
            cur = [prev] if prev is not None and ts - prev[0] <= GAP_S else []
            out.append(cur)
        if on:
            last_on = ts
        if cur is not None and ts - last_on <= GAP_S:
            cur.append((ts, temp))
        prev = (ts, temp)
    return out


def load_hours(seen, t_from: float, t_to: float) -> float | None:
    """Ladedauer von ``t_from`` auf ``t_to`` in Stunden nach den Ladungen ``seen`` – None ohne passende."""
    fits = []
    for c in seen or ():
        low = min(range(len(c)), key=lambda i: c[i][1])
        end = next((ts for ts, temp in c[low:] if temp >= t_to - TO_K), None)
        if c[low][1] <= t_from + FROM_K and end is not None:
            fits.append((end - c[0][0]) / 3600)
    return max(fits[-LAST_N:], default=None)


def seen(eng, now: float) -> list:
    """Ladungen der letzten ``DAYS`` Tage aus den Messwerten, alle ``CACHE_S`` neu gelesen."""
    at, found = getattr(eng, "_charges_seen", (None, []))
    if at is None or not 0 <= now - at < CACHE_S:
        found = charges((r["ts"], r["dhw_temp"], r["dhw"]) for r in eng.store.query(
            "SELECT ts, dhw_temp, dhw FROM samples WHERE ts >= ? AND ts <= ? ORDER BY ts", (now - DAYS * 86400, now)))
        eng._charges_seen = (now, found)
    return found
