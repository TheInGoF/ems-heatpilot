"""Live-Ansicht: was Heizung und Haus gerade tun – und in den letzten Stunden getan haben.

Alle 30 s merkt sich HeatPilot die wichtigsten Werte im Speicher (12 h). Ältere
Abschnitte – etwa nach einem Neustart – kommen aus der Datenbank (alle 5 min).
Über ``FINE_H`` Stunden (0.84, bis ``MAX_H``) reicht das 5-min-Raster überall, sonst wird die Antwort zu groß.
"""

from __future__ import annotations

import time
from collections import deque
from datetime import datetime

STEP_S = 30
KEEP_H = 12
FINE_H = 24   # so weit zurück zeigt die Ansicht die letzten 12 h im 30-s-Raster
MAX_H = 168   # längster Zeitraum der Ansicht (7 Tage)
KEYS = ("t_out", "flow", "sel_flow", "calc_flow", "ret", "boiler_temp", "burner_pow", "burner_on",
        "heating", "dhw", "dhw_temp", "dhw_set", "pump_mod", "pump_on", "flame", "hc_day")


class LiveBuffer:
    def __init__(self, hours: int = KEEP_H, step_s: int = STEP_S) -> None:
        self.points: deque = deque(maxlen=hours * 3600 // step_s + 10)

    def add(self, ts: int, sample: dict, rooms: list[tuple]) -> None:
        self.points.append((
            ts,
            {k: sample.get(k) for k in KEYS},
            {r[0]: (r[1], r[2], r[3], r[4] if len(r) > 4 else None) for r in rooms},
        ))

    def since(self, ts: int) -> list[tuple]:
        return [p for p in self.points if p[0] >= ts]


def _mean(values) -> float | None:
    vals = [v for v in values if v is not None]
    return round(sum(vals) / len(vals), 2) if vals else None


def series(eng, hours: float = 12, now_ts: int | None = None) -> dict:
    """Zeitreihen der letzten ``hours`` Stunden: Datenbank (5 min) + Live-Puffer (30 s, bei langen Zeiträumen nur,
    was noch nicht in der Datenbank steht)."""
    now_ts = now_ts or int(time.time())
    start = now_ts - int(hours * 3600)
    ring = eng.live.since(start)
    if hours > FINE_H:
        last = eng.store.query("SELECT MAX(ts) AS ts FROM samples WHERE ts <= ?", (now_ts,))[0]["ts"] or 0
        ring = [p for p in ring if p[0] > last]
    ring_start = ring[0][0] if ring else now_ts + 1
    names = {r.climate: r.name for r in eng.found.rooms}

    out = {k: [] for k in ("ts",) + KEYS + ("t_in",)}
    rooms = {c: {"name": n, "ts": [], "temp": [], "target": [], "valve": [], "humidity": []} for c, n in names.items()}

    db_rooms: dict[int, dict] = {}
    for r in eng.store.query(
        "SELECT ts, room, temp, target, valve, humidity FROM room_samples WHERE ts >= ? AND ts < ? ORDER BY ts",
        (start, ring_start),
    ):
        db_rooms.setdefault(r["ts"], {})[r["room"]] = (r["temp"], r["target"], r["valve"], r["humidity"])
    for r in eng.store.query("SELECT * FROM samples WHERE ts >= ? AND ts < ? ORDER BY ts", (start, ring_start)):
        row = dict(r)
        if row.get("pump_mod") is not None:
            row["pump_on"] = int(row["pump_mod"] > 0)
        else:
            row.setdefault("pump_on", row.get("heating"))  # ältere Daten: Pumpensignal als „heating“
        _append(out, rooms, r["ts"], {k: row.get(k) for k in KEYS}, db_rooms.get(r["ts"], {}))
    for ts, sample, rmap in ring:
        _append(out, rooms, ts, sample, rmap)
    gas = [[r["ts"], None if r["gas_kwh"] is None else round(r["gas_kwh"], 3)] for r in eng.store.query(
        "SELECT ts, gas_kwh FROM hourly WHERE ts >= ? ORDER BY ts", (start - 3600,))]
    return {"series": out, "rooms": [{"climate": c, **v} for c, v in rooms.items()], "step_s": STEP_S,
            "gas_hours": gas}


def _append(out: dict, rooms: dict, ts: int, sample: dict, rmap: dict) -> None:
    out["ts"].append(ts)
    for k in KEYS:
        out[k].append(sample.get(k))
    out["t_in"].append(_mean(v[0] for v in rmap.values()))
    for climate, r in rooms.items():
        temp, target, valve, hum = (tuple(rmap.get(climate, ())) + (None,) * 4)[:4]
        r["ts"].append(ts)
        r["temp"].append(temp)
        r["target"].append(target)
        r["valve"].append(valve)
        r["humidity"].append(hum)


def now(eng) -> dict:
    """Aktueller Zustand für die Anzeigen."""
    sample, rooms, persons = eng.snapshot()
    names = {r.climate: r.name for r in eng.found.rooms}
    prev = eng._live_prev or {}
    period = sample.get("min_period")
    lock_left = None
    code = str(eng._boiler("service_code") or "").strip().upper()
    # 0.48: nur, wenn der Kessel die Taktsperre selbst meldet (0A) – bei 0H („keine Wärmeanforderung“) ist es keine;
    # ohne Statuscode bleibt die Schätzung aus der Antipendelzeit
    if period and eng._last_off_ts is not None and not sample.get("burner_on") and code in ("", "0A"):
        left = period * 60 - (time.time() - eng._last_off_ts)
        lock_left = round(left / 60) if left > 0 else None
    from .engine import num  # spät: engine importiert dieses Modul

    nom = eng.cfg.boiler_nominal_kw or num(eng._boiler("nom_power"))
    power = sample.get("burner_pow")
    return {
        "ts": int(time.time()),
        **{k: sample.get(k) for k in KEYS},
        "t_in": _mean(r[1] for r in rooms),
        "humidity": _mean(r[4] for r in rooms),
        "power_kw": None if power is None or not nom else round(power / 100 * nom, 1),
        "nom_kw": nom,  # 0.50.6: abgenommene Wärme aus der Spreizung (Live-Kachel Rücklauf)
        "dhw_hyst": _dhw_hyst(eng),  # 0.50.6: Einschaltschwelle Warmwasser = Soll − Hysterese
        "syspress": num(eng._boiler("sys_press")),
        **gas_now(eng, sample.get("gas")),  # 0.76.3: Gaszählerstand, heute verbraucht
        "service_code": eng._boiler("service_code"),
        "pump_delay": num(eng._boiler("pump_delay")),
        "hc_mode": eng._thermo("hc_mode"),
        "setpoint_demand": eng.setpoint_demand(),
        "lock_left_min": lock_left,
        "blocked": bool(prev.get("blocked")),
        "overrun": bool(prev.get("overrun")),
        "home": sample.get("home_count"),
        "persons": len(persons),
        "source": "EMS-ESP direkt" if eng.ems.get("boiler") else "Home Assistant",
        "rooms": [{"climate": c, "name": names.get(c, c), "temp": t, "target": tg, "valve": v, "humidity": h}
                  for c, t, tg, v, h in rooms],
    }


def gas_now(eng, gas: float | None) -> dict:
    """Gaszähler für die Kachel (0.76.3): Stand, Einheit des Sensors, seit Mitternacht verbraucht (aus den Messwerten)
    und das in kWh (m³ mal Brennwert und Zustandszahl; zählt der Sensor schon kWh, dasselbe)."""
    sensor = getattr(eng.found, "gas", None)
    unit = ((eng.states.get(sensor) or {}).get("attributes") or {}).get("unit_of_measurement") if sensor else None
    out = {"gas": gas, "gas_unit": unit or "m³", "gas_today": None, "gas_today_kwh": None}
    if gas is None:
        return out
    midnight = int(datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp())
    rows = eng.store.query("SELECT gas FROM samples WHERE ts >= ? AND gas IS NOT NULL ORDER BY ts LIMIT 1", (midnight,))
    if rows and rows[0]["gas"] is not None and gas >= rows[0]["gas"]:
        used = round(gas - rows[0]["gas"], 3)
        kwh = used if str(unit or "").lower() == "kwh" else used * eng.cfg.gas_kwh_per_m3
        out.update(gas_today=used, gas_today_kwh=round(kwh, 1))
    return out


def _dhw_hyst(eng) -> float:
    """Einschalthysterese des Speichers (K) – vom Kessel, sonst angenommen (``dhw_target.hysteresis``)."""
    from .dhw_target import hysteresis

    return hysteresis(eng._boiler("dhw_hyst_on"))[0]
