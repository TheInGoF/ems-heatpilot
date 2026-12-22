"""Laufende Lernkontrolle. Frühere Raumparameter und Messreihen bleiben beim Gerätewechsel erhalten.

Zusätzliche Anpassung nur bei wiederholtem, gleichgerichtetem Fehler unter realer Heizleistung.
Die bisherigen Modellprüfungen, das reguläre RLS und historische Importe bleiben unabhängig.
"""

from __future__ import annotations

import math
import statistics

from . import guards, room_contacts, room_measurements, thermal_response as response, valve_since

from .room_model import EXT_LEARNED_P_FRAC, EXT_LEARNED_STEPS, ROOM_PRIOR

KV = "learning.live.v1"
DAY = 86400
NEW_DAYS = 14
FAST_STEPS = 48
MAX_RATIO = 1.25


def _basis(room):
    """Ein zusätzlicher Feuchtefühler ändert die Temperaturmessung nicht."""
    if room.temperature_mode == "sensor":
        return ["sensor", room.temperature_sensor]
    sensors = room.temperature_sources or [s["entity"] for s in room.sensors if s["kind"] == "temperature"]
    return [room.temperature_mode, sorted(sensors), room.controller]


def load(eng):
    saved = eng.store.get(KV) or {}
    cuts = valve_since.get(eng.store)
    rooms = {}
    for room in eng.found.rooms:
        key = room.climate
        cut = cuts.get(key, 0)
        config = [cut, sorted(room.climates), sorted(d.get("valve_pos") or d.get("heating_power") or "" for d in room.devices)]
        st = saved.get("rooms", {}).get(key, {})
        if config != st.get("config"):
            st = {"config": config, "cut": cut, "changed": bool(st)}
        rooms[key] = st
    # Bei einer anderen Raumbelegung alte Kesselversuche nicht weiterführen.
    signature = {r.climate: [rooms[r.climate]["config"], _basis(r), r.managed] for r in eng.found.rooms}
    curve = saved.get("curve", {}) if signature == saved.get("signature") else {}
    return {"rooms": rooms, "curve": curve, "signature": signature}


def _state(eng, key):
    return getattr(eng, "learning", {}).get("rooms", {}).get(key, {})


def _clear(st, ts):
    for key in ("pending", "point", "trend", "closing", "errors", "under", "source"):
        st.pop(key, None)
    st["break"] = ts


def _blocked(eng, room, sample, temp):
    if temp is None or sample.get("vacation") or sample.get("away_long") or room.climate in eng.room_ext:
        return True
    if room_contacts.paused(eng, room):
        return True
    return any((eng.states.get(s["entity"]) or {}).get("state") != "off"
               for s in room.sensors if s["kind"] in room_measurements.CONTACTS)


def observe(eng, ts, sample, rows):
    """Erst mit der eingetroffenen Temperatur prüfen, dann eine neue Prognose beginnen. Einmal je Messtakt."""
    readings = {r[0]: r for r in rows}
    step = eng.cfg.sample_interval_s
    for room in eng.found.rooms:
        key = room.climate
        st = _state(eng, key)
        if room.ems or key not in eng.rooms or not st or st.get("ts", -1) >= ts:
            continue
        dt = ts - st.get("ts", ts)
        st["ts"] = ts
        _, temp, target, valve, _ = readings.get(key, (None,) * 5)
        sources = room_measurements.read(eng.states, room)
        ids = sorted(sources.temperatures)
        if not ids or _blocked(eng, room, sample, temp):
            _clear(st, ts)
            continue
        basis = _basis(room)
        if dt > step or ids != st.get("source") or basis != st.get("basis"):
            _clear(st, ts)
            dt = 0
        if basis != st.get("basis"):
            for name in ("scores", "tail", "devices"):
                st.pop(name, None)
        st.update(source=ids, basis=basis)
        if st.pop("changed", False):
            st["cut"] = st["cut"] or ts
        response.compare(st, ts, temp, step)
        model = eng.rooms[key]
        good = guards.check_room(model)["ok"]
        pos = response.positions(eng, room, ts)
        devs = room.members if room.controller and not (room.valve_pos or room.heating_power) else room.devices
        complete = bool(pos) and len(pos) == len(devs) and key not in eng.valve_subst
        warm = response.heating(sample) and (sample.get("flow") or 0) > temp + 5
        if dt and warm and target is not None and not sources.fallback:
            response.observe_devices(st, pos, round(target - temp, 3), dt)
        clean = complete and not sources.fallback and not sample.get("dhw")
        if not clean or target is None or valve is None:
            st["unsafe"] = ts
            for name in ("point", "trend", "closing", "under"):
                st.pop(name, None)
        else:
            _thermal(st, model, sample, ts, temp, target, valve, warm)
        if good and not sample.get("dhw") and key not in eng.valve_subst:
            preds = response.forecast(model, temp, sample, valve, response.remaining(st, ts))
            if preds:
                st["pending"].append([ts, temp, preds])


def _thermal(st, model, sample, ts, temp, target, valve, warm):
    gap = round(target - temp, 3)
    if not model.floor and max(sample.get("sun_" + k) or 0 for k in "esw") < 0.2:
        response.observe_tail(st, ts, temp, valve, warm)
    else:
        for name in ("point", "trend", "closing"):
            st.pop(name, None)
    if warm and gap > 0.3 and valve < 95:
        initial = st.setdefault("under", [ts, temp, target])
        if initial[2] != target or temp >= initial[1] + 0.1:
            st["under"] = [ts, temp, target]
    else:
        st.pop("under", None)


def recent(st, ts):
    return bool(st.get("cut") and 0 <= ts - st["cut"] < NEW_DAYS * DAY and st.get("heated", 0) < FAST_STEPS)


def calibrate(eng, key, model, start, end, error, heat, solar):
    """Zusätzliches skalares Lernen nur für den Heizkörperkoeffizienten a.

    Die normalen RLS-Schritte laufen weiter. Das Extra ist auf 2 % je Heizschritt
    und insgesamt Faktor 0,8 bis 1,25 pro Gerätekonfiguration beschränkt.
    """
    st = _state(eng, key)
    if (not st or not st.get("source") or model.floor or st.get("ts", 0) < end or
            st.get("unsafe", -1) >= start or st.get("break", -1) > start or st.get("last_heat", -1) >= end
            or heat < 0.04 or not guards.check_room(model)["ok"]):
        return
    if abs(error) > 0.5 or (solar and max(solar) >= 0.2):
        st.pop("errors", None)
        return
    if end - st.get("last_heat", 0) > 6 * 3600:
        st.pop("errors", None)
    st["last_heat"] = end
    fast = recent(st, end)
    st["heated"] = st.get("heated", 0) + 1
    window = 3 if fast else 8
    errors = st["errors"] = (st.get("errors", []) + [error])[-window:]
    if len(errors) < window:
        return
    bias = statistics.median(errors)
    if abs(bias) < 0.05 or sum(e * bias > 0 for e in errors) < (3 if fast else 7):
        return
    rate = 0.02 if fast else 0.01
    delta = max(-rate, min(rate, 0.05 * bias / heat))
    old = st.get("factor", 1.0)
    factor = min(MAX_RATIO, max(1 / MAX_RATIO, old * (1 + delta)))
    if factor == old:
        return
    previous = [r.theta[0] for r in model.rlss]
    for r, value in zip(model.rlss, previous):
        if value > 0:
            r.theta[0] = value * factor / old
    if not guards.check_room(model)["ok"]:
        for r, value in zip(model.rlss, previous):
            r.theta[0] = value
        return
    st.update(factor=factor, adjusted=end, changes=st.get("changes", 0) + 1)


def mixed(eng, key, start, end):
    """Ein Wechsel der Messbasis ist kein Aufheizen oder Abkühlen."""
    st = _state(eng, key)
    return start < st.get("break", -1) <= end


def anticipation(eng, room, ts, temp, target):
    """(erwartetes Überschwingen in K, früheres Nachstellen bei belegtem Stillstand)."""
    st = _state(eng, room.climate)
    step = eng.cfg.sample_interval_s
    if not st.get("source") or not 0 <= ts - st["ts"] <= step + 30:
        return 0.0, False
    if _blocked(eng, room, {}, temp) or sorted(room_measurements.read(eng.states, room).temperatures) != st["source"]:
        return 0.0, False
    under = st.get("under")
    slow = bool(under and under[2] == target and ts - under[0] >= 2700 and temp < under[1] + 0.1)
    return response.lead(st, ts, temp, target, step), slow


def _uncertainty(model, i):
    """Geschätzte relative Streuung wie in guards.check_room, bezogen auf den jeweiligen Koeffizienten."""
    r = model.rls
    if (r.updates < guards.LIMITS["room_min_updates"] or r.err_sq_ewma is None
            or r.theta[i] <= 0 or r.P[i][i] <= 0):
        return None
    return round(100 * math.sqrt(r.P[i][i] * r.err_sq_ewma) / r.theta[i], 1)


def summary(eng, key, ts):
    st = _state(eng, key)
    room = eng.found.room_of(key)
    if not room or not st:
        return {}
    model = eng.rooms[key]
    wind = (model.rls.updates >= EXT_LEARNED_STEPS
            and model.rls.P[-1][-1] <= ROOM_PRIOR["w"][1] ** 2 * EXT_LEARNED_P_FRAC)
    return {"wind": wind, "fast": recent(st, ts) and not model.floor, "floor": model.floor,
            "gain_pct": _uncertainty(model, 0), "loss_pct": _uncertainty(model, 2 if model.floor else 1),
            "heated": st.get("heated", 0), "changes": st.get("changes", 0),
            "factor": round(st.get("factor", 1.0), 4), "adjusted": st.get("adjusted"),
            "tail_n": len(st.get("tail", [])), "tail_k": response.residual(st),
            "forecast": response.scores(st, ts), "devices": response.devices(st, room, eng.states),
            "sun": [model.inputs_learned(tuple(int(i == j) for j in range(3))) for i in range(3)]}
