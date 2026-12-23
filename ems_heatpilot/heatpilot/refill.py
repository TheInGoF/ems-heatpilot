"""Nachfüllen erkennen (seit 0.80 eigene Datei, vorher in ``boiler_health``) – reine Funktionen auf den Messwerten.

Eine Füllung braucht zweierlei:

1. **Anstieg** (``_source``): ``RISE_BAR`` in ``WINDOW_S`` bei gleichem Pumpenzustand – ohne den Teil, den das Aufheizen
   erklärt (``gain``: je Grad, das der Rücklauf wärmer wird, ``HEAT_BAR_K``).
2. **Der Druck bleibt höher** (``lasting``, seit 0.80.1): Bis dahin stand auch das Anlaufen der Pumpe in der Liste. Es
   hebt die Anzeige um bis zu 0,3 bar; kommt der Druckwert dabei später an als „Pumpe an“, sah das wie eine Füllung
   aus (23.12.2026: vier von sieben Einträgen – 30.10., 03.11., 06.11., 25.11., jeweils genau 0,3 bar). Am Tag danach war der Druck dort wie
   am Tag davor. Eine Füllung zählt deshalb
   * sofort, wenn der Druck ``CLEAR_BAR`` über dem höchsten Wert der 24 h davor liegt,
   * sonst nach 24 h, wenn tiefster **und** höchster Druck um ``LASTS_BAR`` gestiegen sind.

   Der Wert vor dem Anstieg muss nach der letzten Füllung liegen (seit 0.80.4): Lief die Pumpe danach über 12 h durch, verglich
   das erste Ausschalten mit dem Wert vor dem Füllen – eine Füllung stand zweimal da (21.11.2026, 07:25 und 21:25).

   Verglichen wird auf „Pumpe an“ umgerechnet (``PUMP_BAR``); der erste Messwert nach jedem Pumpenwechsel zählt nicht.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right

DAY = 86400
WINDOW_S = 900        # Anstieg in dieser Zeit …
RISE_BAR = 0.3        # … um so viel (ohne den Teil durch Wärme)
GAP_RISE_BAR = 0.4    # nach einer Lücke oder Pumpenpause (höchstens 24 h): ab so viel
HEAT_UNKNOWN_BAR = 0.4  # ohne Rücklauf-Fühler: so viel kann das Aufheizen in WINDOW_S ausmachen
HEAT_BAR_K = 0.03     # Druckanstieg durch Wärme je Grad Rücklauf (bar/K), eher zu hoch als zu niedrig
PUMP_BAR = 0.3        # so viel hebt die laufende Pumpe die Anzeige (gemessen 0,2–0,3 bar)
CLEAR_BAR = 0.3       # so weit über dem höchsten Druck des Tages davor: sicher nachgefüllt
LASTS_BAR = 0.2       # sonst: um so viel höher am Tag danach (tiefster und höchster Druck)
HISTORY_S = DAY // 2  # so lange zurück müssen die Messwerte für ``CLEAR_BAR`` mindestens reichen
SAME_S = DAY // 2     # weitere Anstiege in dieser Zeit gehören zur selben Füllung
SETTLE_S = 3600       # so lange danach zählt noch der höchste Druck als Ergebnis
BACK_S = 3 * DAY      # so viele Messwerte braucht ``find``, um laufend zu suchen (Tag davor, Tag danach, Reserve)
_EPS = 1e-9


def gain(before: tuple, after: tuple) -> float:
    """Druckanstieg ohne den Teil, den das Aufheizen erklärt. Punkte: (ts, bar, Pumpe, Rücklauf, Vorlauf)."""
    if before[3] is None or after[3] is None:
        return after[1] - before[1] - HEAT_UNKNOWN_BAR
    return after[1] - before[1] - HEAT_BAR_K * max(after[3] - before[3], 0.0)


def steady(points: list[tuple]) -> list[tuple]:
    """Nur Punkte mit Druck und Pumpenzustand, ohne den ersten nach einem Pumpenwechsel (Druckwert noch alt)."""
    known = [p for p in points if p[1] is not None and p[2] is not None]
    return [p for i, p in enumerate(known) if i == 0 or int(known[i - 1][2]) == int(p[2])]


def _source(point: tuple, window: list[tuple], last: tuple | None) -> tuple | None:
    """Wert vor dem Anstieg, wenn ``point`` einer ist: der tiefste passende Punkt im Fenster, sonst der letzte davor."""
    hits = [p for p in window if gain(p, point) >= RISE_BAR - _EPS]
    if hits:
        return min(hits, key=lambda p: (p[1], -p[0]))
    if last is not None and point[0] - last[0] <= DAY and gain(last, point) >= GAP_RISE_BAR - _EPS:
        return last
    return None


def _level(p: tuple) -> float:
    """Druck umgerechnet auf „Pumpe an“."""
    return p[1] + (0.0 if p[2] else PUMP_BAR)


class _Days:
    """Druck am Tag vor und nach einem Zeitpunkt (``points`` aus ``steady``)."""

    def __init__(self, points: list[tuple]):
        self.ts = [p[0] for p in points]
        self.level = [_level(p) for p in points]

    def between(self, start: float, end: float) -> list[float]:
        return self.level[bisect_left(self.ts, start):bisect_right(self.ts, end)]

    def lasting(self, start: float, ts: float, level: float, previous: float | None) -> bool:
        """Bleibt der Druck nach dem Anstieg von ``start`` bis ``ts`` auf ``level`` höher als am Tag davor? ``previous``:
        Zeit der Füllung davor – ihr Anstieg darf nicht noch einmal zählen."""
        before = self.between(start - DAY, start)
        if before and start - self.ts[0] >= HISTORY_S and level >= max(before) + CLEAR_BAR - _EPS:
            return True
        if previous is not None:
            before = self.between(max(start - DAY, previous + SETTLE_S), start)
        after = self.between(ts + SETTLE_S, ts + DAY)
        if not before or not after or self.ts[-1] < ts + DAY:
            return False  # noch nicht zu entscheiden – der nächste Lauf sieht mehr
        return (min(after) >= min(before) + LASTS_BAR - _EPS and max(after) >= max(before) + LASTS_BAR - _EPS)


def find(points: list[tuple], marks: list[dict] = ()) -> list[dict]:
    """Füllungen aus Punkten (ts, bar, Pumpe an, Rücklauf, Vorlauf) in zeitlicher Folge: {ts, from, to, flow}.
    ``marks``: gemeldete Füllungen {ts, start, from, to, flow} (``fill_mode``) – auch sie zählen nur, wenn sie bleiben."""
    points = steady(points)
    if not points:
        return []
    days, out = _Days(points), []
    windows: dict[int, list[tuple]] = {}
    rise: dict | None = None  # laufender Anstieg {start, from, ts}
    for p in points:
        key = int(p[2])
        old = windows.get(key, [])
        window = [q for q in old if p[0] - q[0] <= WINDOW_S]
        source = _source(p, window, old[-1] if old else None)
        windows[key] = [*window, p]
        running = out[-1] if out and p[0] - out[-1]["ts"] <= SAME_S else None
        if running is not None:
            if key == running["pump"] and p[1] > running["to"] and (source or p[0] - running["ts"] <= SETTLE_S):
                running["to"] = p[1]
            continue
        if source is None or (out and source[0] < out[-1]["ts"]):
            continue  # Vergleichswert von vor der letzten Füllung: ihr Anstieg zählt nicht noch einmal
        if rise is None or p[0] - rise["ts"] > WINDOW_S:
            rise = {"start": source[0], "from": source[1], "first": int(p[0])}
        rise["ts"] = p[0]
        if days.lasting(rise["start"], p[0], _level(p), out[-1]["ts"] if out else None):
            out.append({"ts": rise["first"], "from": rise["from"], "to": p[1], "flow": p[4], "pump": key})
    for m in marks:
        if not any(abs(m["ts"] - r["ts"]) <= SAME_S for r in out) and days.lasting(m["start"], m["ts"], m["to"], None):
            out.append({k: m.get(k) for k in ("ts", "from", "to", "flow")})
    return sorted(out, key=lambda r: r["ts"])


def merge(known: list[dict], found: list[dict]) -> tuple[list[dict], list[dict]]:
    """Bekannte Füllungen um neu gefundene ergänzen: (alle nach Zeit, nur die neuen)."""
    new = [f for f in found if not any(abs(f["ts"] - k["ts"]) <= SAME_S for k in known)]
    for f in found:
        for k in known:
            if abs(f["ts"] - k["ts"]) <= SAME_S:
                k.update({**f, **k, "to": max(k["to"], f["to"])})
    return sorted([*known, *new], key=lambda r: r["ts"]), new
