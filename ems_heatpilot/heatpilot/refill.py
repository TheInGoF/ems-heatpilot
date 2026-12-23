"""Nachfüllen erkennen (seit 0.80 eigene Datei, vorher in ``boiler_health``) – reine Funktionen auf den Messwerten.

Bis 0.79 verglich HeatPilot den Druck mit dem Wert 30 s davor: Eine normale Füllung (23.12.2026: 1,0 → 1,6 bar in
2 min) stieg in kleinen Schritten und fiel nicht auf, erst Stunden später bei stehender Pumpe. Jetzt zählt der
Anstieg über ``WINDOW_S`` in den gespeicherten Messwerten – damit stehen auch frühere Füllungen in der Liste.

Druck steigt auch beim Aufheizen (gemessen bis 0,4 bar in 15 min, bei leerem Ausdehnungsgefäß). Deshalb zieht ``gain``
je Grad, das der Rücklauf wärmer wird, ``HEAT_BAR_K`` ab. Kaltes Füllwasser senkt den Rücklauf sogar. Verglichen wird
nur bei gleichem Pumpenzustand (die Pumpe hebt die Anzeige um 0,2–0,3 bar).
"""

from __future__ import annotations

WINDOW_S = 900        # Anstieg in dieser Zeit …
RISE_BAR = 0.3        # … um so viel (ohne den Teil durch Wärme): nachgefüllt
GAP_WINDOW_S = 86400  # nach einer Lücke oder Pumpenpause: letzter Wert mit gleichem Pumpenzustand, höchstens so alt …
GAP_RISE_BAR = 0.4    # … dann ab so viel
HEAT_UNKNOWN_BAR = 0.4  # ohne Rücklauf-Fühler: so viel kann das Aufheizen in WINDOW_S ausmachen
HEAT_BAR_K = 0.03     # Druckanstieg durch Wärme je Grad Rücklauf (bar/K), eher zu hoch als zu niedrig
SAME_S = 12 * 3600    # weitere Anstiege in dieser Zeit gehören zur selben Füllung
SETTLE_S = 3600       # so lange danach zählt noch der höchste Druck als Ergebnis


def gain(before: tuple, after: tuple) -> float:
    """Druckanstieg ohne den Teil, den das Aufheizen erklärt. Punkte: (ts, bar, Pumpe, Rücklauf, Vorlauf)."""
    if before[3] is None or after[3] is None:
        return after[1] - before[1] - HEAT_UNKNOWN_BAR
    return after[1] - before[1] - HEAT_BAR_K * max(after[3] - before[3], 0.0)


def _source(point: tuple, window: list[tuple], last: tuple | None) -> tuple | None:
    """Wert vor der Füllung, wenn ``point`` eine ist: der tiefste passende Punkt im Fenster, sonst der letzte davor."""
    hits = [p for p in window if gain(p, point) >= RISE_BAR - 1e-9]
    if hits:
        return min(hits, key=lambda p: (p[1], -p[0]))
    if last is not None and point[0] - last[0] <= GAP_WINDOW_S and gain(last, point) >= GAP_RISE_BAR - 1e-9:
        return last
    return None


def find(points: list[tuple]) -> list[dict]:
    """Füllungen aus Punkten (ts, bar, Pumpe an, Rücklauf, Vorlauf) in zeitlicher Folge: {ts, from, to, flow}."""
    out: list[dict] = []
    windows: dict[int, list[tuple]] = {}
    for p in points:
        if p[1] is None or p[2] is None:
            continue
        key = int(p[2])
        old = windows.get(key, [])
        window = [q for q in old if p[0] - q[0] <= WINDOW_S]
        source = _source(p, window, old[-1] if old else None)
        windows[key] = [*window, p]
        running = out[-1] if out and p[0] - out[-1]["ts"] <= SAME_S else None
        if running is None:
            if source is not None:
                out.append({"ts": int(p[0]), "from": source[1], "to": p[1], "flow": p[4], "pump": key})
        elif key == running["pump"] and p[1] > running["to"] and (source is not None
                                                                 or p[0] - running["ts"] <= SETTLE_S):
            running["to"] = p[1]
    return out


def merge(known: list[dict], found: list[dict]) -> tuple[list[dict], list[dict]]:
    """Bekannte Füllungen um neu gefundene ergänzen: (alle nach Zeit, nur die neuen)."""
    new = [f for f in found if not any(abs(f["ts"] - k["ts"]) <= SAME_S for k in known)]
    for f in found:
        for k in known:
            if abs(f["ts"] - k["ts"]) <= SAME_S:
                k.update({**f, **k, "to": max(k["to"], f["to"])})
    return sorted([*known, *new], key=lambda r: r["ts"]), new
