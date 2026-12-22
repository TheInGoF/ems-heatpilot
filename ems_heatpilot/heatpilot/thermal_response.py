"""Echte Vorhersagen je Raum, Nachwärme und getrennte Beobachtung der Heizkörper.

Es zählt ausschließlich der Informationsstand beim Erstellen einer Prognose.
Die Nachprüfung findet erst am Zielzeitpunkt statt. Die Kennlinie eines Ventils
beschreibt die gemeldete Öffnung bei einer Sollabweichung, keinen Durchfluss.
"""

from __future__ import annotations

import math
import statistics

from . import room_heating
from .values import num

HORIZONS = (30, 60, 120)
DAY = 86400
TAIL_S = 900
MIN_CLOSURES = 3
MAX_TAIL = 0.25
BANDS = ("warm", "near", "cold")


def heating(sample):
    if sample.get("dhw"):
        return False
    if sample.get("pump_mod") is not None:
        return sample["pump_mod"] > 0
    return bool(sample.get("heating") if sample.get("heating") is not None else sample.get("burner_on"))


def forecast(model, temp, sample, valve, tail=0.0):
    """Fortschreibung bei unverändertem Wetter, Heizbetrieb, Vorlauf und Öffnung. Kein Eingriff ins Modell."""
    outside, flow = sample.get("t_out"), sample.get("flow")
    if outside is None or flow is None or valve is None:
        return {}
    sun = sum(g * (sample.get("sun_" + key) or 0) for key, g in zip("esw", model.solar))
    active = heating(sample)
    floor = model.floor_u
    result = {}
    for minute in range(5, 121, 5):
        warm = max(0, flow - temp) if active else 0
        if model.floor:
            floor += (1 - math.exp(-1 / (12 * model.floor_lag_h))) * (warm - floor)
        change = model.heating(flow, temp, valve / 100) if active else 0
        change += model.b * (outside - temp) + model.c + model.f * floor + sun
        temp += change / 12 + (tail / 3 if minute <= 15 else 0)
        if not math.isfinite(temp) or not 0 <= temp <= 40:
            return {}
        if minute in HORIZONS:
            result[str(minute)] = round(temp, 4)
    return result


def compare(state, ts, temp, step):
    """Ein Istwert je fälliger Prognose. Auch bei ungeradem Messtakt maximal einen halben Takt versetzt."""
    waiting = []
    for origin, initial, preds in state.get("pending", []):
        future = {}
        for minutes, value in preds.items():
            delay = ts - origin - int(minutes) * 60
            if delay < -step / 2:
                future[minutes] = value
            elif abs(delay) <= step / 2:
                days = state.setdefault("scores", {}).setdefault(minutes, {})
                day = str(ts // DAY)
                row = days.setdefault(day, [0, 0.0, 0.0, 0.0])
                row[0] += 1
                row[1] += abs(value - temp)
                row[2] += abs(initial - temp)
                row[3] += value - temp
                for old in list(days):
                    if int(old) <= int(day) - 14:
                        days.pop(old)
        if future:
            waiting.append([origin, initial, future])
    state["pending"] = waiting


def scores(state, ts):
    latest = (state.get("pending") or [[0, None, {}]])[-1]
    result = []
    for h in HORIZONS:
        rows = (state.get("scores") or {}).get(str(h), {})
        data = [v for k, v in rows.items() if 0 <= ts // DAY - int(k) < 14]
        n, mae, baseline, bias = map(sum, zip([0, 0, 0, 0], *data))
        predicted = latest[2].get(str(h)) if 0 <= ts - latest[0] <= 900 else None
        result.append({"minutes": h, "n": n, "mae": round(mae / n, 3) if n else None,
                       "baseline": round(baseline / n, 3) if n else None,
                       "bias": round(bias / n, 3) if n else None, "forecast": predicted,
                       "due": latest[0] + h * 60 if predicted is not None else None})
    return result


def positions(eng, room, ts):
    """Echte Öffnungen, keine 0/100-Schätzung aus hvac_action."""
    out = {}
    for d in room.devices:
        eid = d.get("valve_pos") or d.get("heating_power")
        if not eid:
            continue
        st = eng.states.get(eid) or {}
        value = num(st.get("state"))
        attrs = (eng.states.get(d["climate"]) or {}).get("attributes") or {}
        if value is None or not 0 <= value <= 100:
            continue
        if not d.get("valve_pos") and room_heating.stale(st, value, attrs.get("hvac_action"), ts):
            continue
        out[eid] = value
    return out


def observe_devices(state, positions, gap, dt):
    """Je Gerät zeitgewichtetes Mittel bei gleicher Sollabweichung, mit langsam abklingendem Gewicht."""
    band = BANDS[0 if gap < -0.2 else 2 if gap > 0.2 else 1]
    for eid, value in positions.items():
        bins = state.setdefault("devices", {}).setdefault(eid, {})
        for old in bins.values():
            old[0] *= 0.5 ** (dt / (30 * DAY))
        entry = bins.setdefault(band, [0, 0.0, 0])
        entry[0] += dt
        entry[2] += dt  # echte Beobachtungszeit ohne Vergessensfaktor
        entry[1] += (value - entry[1]) * dt / entry[0]


def observe_tail(state, ts, temp, opening, warm):
    """Nach dem Schließen 15 min tatsächlichen weiteren Anstieg messen, auch Nullanstiege zählen."""
    previous = state.get("point")
    state["point"] = [ts, temp, opening, warm]
    hist = state.setdefault("trend", [])
    hist[:] = [p for p in hist if ts - p[0] <= 1200] + [[ts, temp]]
    if opening > 5:
        state.pop("closing", None)
        return
    if previous and previous[2] >= 20 and previous[3]:
        state["closing"] = [ts, temp]
    if "closing" not in state:
        return
    start, initial = state["closing"]
    if ts - start >= TAIL_S:
        state.pop("closing")
        if ts - start <= TAIL_S + 300 and abs(temp - initial) <= 0.6:
            values = state.setdefault("tail", [])
            values[:] = (values + [round(max(0.0, temp - initial), 3)])[-20:]


def residual(state):
    values = state.get("tail", [])
    if len(values) < MIN_CLOSURES:
        return None
    return min(MAX_TAIL, statistics.median(values))


def remaining(state, ts):
    """Nach dem Schließen ist ein Teil der Nachwärme schon in der Messung enthalten."""
    if not state.get("closing"):
        return 0.0
    elapsed = max(0, ts - state["closing"][0])
    return (residual(state) or 0) * max(0, 1 - elapsed / TAIL_S)


def lead(state, ts, temp, sp, step):
    """Nur bei belegtem Anstieg kurz vor dem Soll drosseln. Keine zusätzliche Wärme anfordern."""
    trend, point = state.get("trend", []), state.get("point")
    if not point or not point[3] or point[2] < 15 or not 0 <= ts - point[0] <= step + 30:
        return 0.0
    if len(trend) < 2 or not 600 <= ts - trend[0][0] <= 2100 or not -0.15 <= sp - temp <= 0.3:
        return 0.0
    rise = temp - trend[0][1]
    if rise < 0.05 or temp < point[1] - 0.02 or abs(temp - point[1]) > 0.3 or rise > 0.6:
        return 0.0
    future = min(residual(state) or 0, rise * TAIL_S / (ts - trend[0][0]))
    return round(max(0, future - max(sp - temp, 0)), 3)


def devices(state, room, states):
    rows = []
    for d in room.devices:
        eid = d.get("valve_pos") or d.get("heating_power")
        if not eid:
            continue
        bins = state.get("devices", {}).get(eid, {})
        attrs = (states.get(d["climate"]) or {}).get("attributes") or {}
        curve = {key: {"hours": round(s / 3600, 1), "mean": round(mean, 1) if s >= 1800 else None}
                 for key, (_, mean, s) in bins.items()}
        rows.append({"entity": eid, "name": attrs.get("friendly_name") or d["climate"], "curve": curve})
    return rows
