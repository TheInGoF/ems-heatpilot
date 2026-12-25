"""Den Vorlauf zum Halten in Außentemperaturbereichen von 5 K vorsichtig absenken.

Ein Versuch erfordert belegten Heizbetrieb mit bestätigtem Vorlaufziel. Laufzeit
und Starts stammen von den Heizungszählern des Kessels (ohne Warmwasser).
Der normale Bedarf, Zuschläge und Schutzgrenzen haben Vorrang. Kein Schreibweg.
"""

from __future__ import annotations

import math
from dataclasses import replace

from . import away_run, boiler_rule, fill_mode, room_contacts, room_measurements

HOUR = 3600
DAY = HOUR * 24
MAX_TRIM = 3
EXPIRY = 14 * DAY


def band(outdoor):
    return str(math.floor(outdoor / 5) * 5)


def _comfort(eng, readings):
    """Größtes Defizit aller aktiven Räume. Unklarer Bedarf erlaubt keinen Versuch."""
    loop = eng.control_loop
    if not loop or not eng.cfg.is_managing() or loop.paused() or not any(r.managed for r in eng.found.rooms):
        return None
    worst = None
    for room in eng.found.rooms:
        if room.ems or not room.thermostat:
            continue
        key = room.climate
        info = loop.rooms.get(key) or {}
        if room_contacts.paused(eng, room) or any(info.get(k) for k in ("own", "manual", "boost", "paused", "errors")):
            return None
        if room.managed and info.get("phase") != "komfort":
            return None
        if any((eng.states.get(s["entity"]) or {}).get("state") != "off"
               for s in room.sensors if s["kind"] in room_measurements.CONTACTS):
            return None
        row = readings.get(key)
        if not row or row[1] is None or room_measurements.read(eng.states, room).fallback:
            return None
        target = info.get("desired") if room.managed else row[2]
        if target is None:
            return None
        deficit = round(target - row[1], 3)
        worst = deficit if worst is None else max(worst, deficit)
    return worst


def _allowed(bc, t):
    return (bc.mode == "heatpilot" and not bc.paused() and t is not None and t.heating
            and t.flow is not None and t.base is not None and t.t_out is not None and not t.charging
            and not t.idle and not t.limited and not t.stall_k and not t.boost_k and not t.boost_wanted
            and not t.stalled and not t.waiting and not t.cap_off and t.flow <= t.base)


def _reset(cell, ts, reason):
    cell.update(trim=0, until=ts + DAY, reason=reason, last=ts)
    for k in ("block", "reference"):
        cell.pop(k, None)


def accumulate(cell, ts, seconds, runtime, starts, deficit, *, limited=False):
    """Mindestens zwei vergleichbare Betriebsstunden je Grad, bei Verschlechterung zurück."""
    if ts < cell.get("until", 0):
        return
    block = cell.setdefault("block", [0, 0, 0, 0])
    if limited:
        cell["clamped"] = True
    block[0] += seconds
    block[1] += runtime
    block[2] += starts
    block[3] = max(block[3], deficit)
    cell["last"] = ts
    elapsed, minutes, n, worst = block
    if elapsed < 2 * HOUR:
        return
    cell.pop("block")
    cell["checks"] = cell.get("checks", 0) + 1
    cell.update(minutes=round(minutes, 1), starts=n, deficit=worst)
    clamped = cell.pop("clamped", False)
    mean = minutes / max(1, n)
    previous = cell.get("reference")
    if (n >= 3 and mean < 6) or (n >= 2 and previous and mean < 0.75 * previous):
        _reset(cell, ts, "Kurze Brennerläufe · Grundkurve für 24 h")
    elif minutes < 15:
        cell["reason"] = "Zu wenig Brennerlaufzeit für einen Vergleich"
    elif clamped:
        cell["reason"] = "Absenkung teilweise begrenzt · Stufe halten"
    elif worst > 0.1:
        cell["reason"] = "Temperatur knapp unter Soll · Stufe halten"
    elif cell.get("trim", 0) < MAX_TRIM:
        cell["trim"] = cell.get("trim", 0) + 1
        cell.update(reference=mean, reason="Soll gehalten · 1 K weniger erproben")
    else:
        cell["reason"] = "Soll gehalten · maximale Absenkung erreicht"


def observe(eng, ts, now, sample, rooms):
    state = eng.learning["curve"]
    if state.get("ts", -1) >= ts:
        return
    state["ts"] = ts
    prev = state.pop("prev", None)
    state.pop("meter", None)
    bc = eng.boiler_control
    if (not bc or eng.room_ext or sample.get("dhw") or sample.get("vacation") or sample.get("away_long")
            or away_run.demand(eng) is not None):
        return
    view = getattr(bc, "view", {}) or {}
    t = view.get("target")
    if not t or not 0 <= now - view.get("ts", 0) <= 120 or view.get("blocked") or not _allowed(bc, t):
        return
    runtime, starts, outside = (sample.get(k) for k in ("heat_min", "heat_starts", "t_out"))
    actual = (view.get("current") or {}).get("flow")
    if None in (runtime, starts, outside, actual) or band(outside) != band(t.t_out):
        return
    # Senken wartet mindestens 10 Minuten. Die Zähler bleiben auch in dieser Zeit aktuell,
    # für die Bewertung zählen erst Intervalle mit bestätigtem Vorlauf-Soll an beiden Enden.
    state["meter"] = ts
    if abs(actual - t.flow) >= 0.5:
        return
    key = band(outside)
    cell = state.setdefault("bands", {}).setdefault(key, {})
    if ts - cell.get("last", ts) > EXPIRY:
        cell.clear()
    deficit = _comfort(eng, {r[0]: r for r in rooms})
    trim = cell.get("trim", 0)
    if deficit is None or deficit > 0.2 or t.curve_k > trim or (trim and not t.curve_k):
        return
    # Keine Absenkung lernen, wenn schon die Untergrenze die Vorlauftemperatur vorgibt.
    low, _ = boiler_rule.flow_limits(eng.cfg, t.cap, bc.bounds())
    if t.flow <= max(low, t.load or 0) and not t.curve_k:
        return
    state["prev"] = [ts, runtime, starts, key, t.curve_k, deficit]
    if not prev or prev[3:5] != [key, t.curve_k] or ts - prev[0] != eng.cfg.sample_interval_s:
        return
    seconds, minutes, n = ts - prev[0], runtime - prev[1], starts - prev[2]
    if 0 <= minutes <= seconds / 60 + 1 and 0 <= n <= seconds / 60 + 1:
        accumulate(cell, ts, seconds, minutes, n, max(prev[5], deficit), limited=t.curve_k < trim)


def adjust(bc, target, ts):
    """Nur im echten Haltebetrieb, vor den unveränderten Schreibprüfungen."""
    eng = bc.eng
    state = getattr(eng, "learning", {}).get("curve", {})
    if (not state.get("bands") or target.t_out is None or bc.paused() or target.charging
            or fill_mode.active(eng, ts) or away_run.demand(eng) is not None):
        return target
    cell = state["bands"].get(band(target.t_out), {})
    trim = cell.get("trim", 0)
    if not trim or not 0 <= ts - cell.get("last", 0) <= EXPIRY:
        return target
    deficit = _comfort(eng, {r.climate: eng.room_reading(r) for r in eng.found.rooms if not r.ems})
    if deficit is None:
        return target
    if deficit > 0.2:
        _reset(cell, ts, "Raum unter Soll · Grundkurve für 24 h")
        return target
    if not _allowed(bc, target) or eng.room_ext or not 0 <= ts - state.get("meter", 0) <= eng.cfg.sample_interval_s + 120:
        return target
    low, _ = boiler_rule.flow_limits(eng.cfg, target.cap, bc.bounds())
    value = max(low, target.load or 0, target.flow - min(MAX_TRIM, trim))
    if value >= target.flow:
        return target
    reduction = target.flow - value
    return replace(target, flow=value, curve_k=reduction,
                   reason=f"{target.reason} · gelernte Heizkurve −{reduction} K")


def summary(eng, ts):
    curve = getattr(eng, "learning", {}).get("curve", {})
    target = (getattr(getattr(eng, "boiler_control", None), "view", None) or {}).get("target")
    return {"active": getattr(target, "curve_k", 0),
            "bands": [{"lower": int(k), "trim": v.get("trim", 0), "checks": v.get("checks", 0),
                       "minutes": v.get("minutes"), "starts": v.get("starts"), "reason": v.get("reason"),
                       "hours": round((v.get("block") or [0])[0] / HOUR, 1)}
                      for k, v in sorted(curve.get("bands", {}).items(), key=lambda item: int(item[0]))
                      if 0 <= ts - v.get("last", 0) <= EXPIRY]}
