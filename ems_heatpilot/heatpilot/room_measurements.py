"""Aktuelle Messwerte eines Raums, Ersatzquellen und Meldungen zu ausgefallenen Fühlern.

Die Auswahl in den Einstellungen bleibt unverändert. Nur innerhalb desselben Raums
und derselben Messgröße ersetzen. Kontakte und Ventilstellungen haben eigene Regeln.
"""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field

from . import fixed_rooms, plausibility
from .values import num, parse_time

log = logging.getLogger(__name__)
STALE_HOURS = 6
STALE_S = STALE_HOURS * 3600
REFRESH_S = 300
PREFIX = "room_sensor:"
CONTACTS = {"window", "door"}
MISSING = (None, "", "unknown", "unavailable")


def _timestamp(value):
    try:
        dt = parse_time(value)
        return dt.timestamp() if dt is not None else None
    except (OSError, OverflowError, ValueError):
        return None


def reported(state: dict) -> float | None:
    """Letzter Bericht, auch bei identischem Wert. HA-Historie ohne Meldezeit nicht nach der Wanduhr bewerten."""
    seen = [ts for key in ("last_reported", "last_updated", "last_changed")
            if (ts := _timestamp(state.get(key))) is not None]
    if not seen:
        return None
    # Tado liefert den Messzeitpunkt separat. Ein HA-Neustart macht einen alten Messwert nicht neu.
    attrs = state.get("attributes") or {}
    if attrs.get("device_class") in ("temperature", "humidity", "carbon_dioxide", "aqi"):
        measured = _timestamp(attrs.get("time"))
        if measured is not None:
            return min(measured, max(seen))
    return max(seen)


def stale(state: dict, now: float) -> bool:
    ts = reported(state)
    return ts is not None and now - ts >= STALE_S


@dataclass
class Measurements:
    temperatures: dict[str, float] = field(default_factory=dict)
    humidity: dict[str, float] = field(default_factory=dict)
    stale: set[str] = field(default_factory=set)
    missing: set[str] = field(default_factory=set)
    fallback: bool = False
    humidity_fallback: bool = False

    def info(self) -> dict:
        return {"temperature_used": list(self.temperatures), "humidity_used": list(self.humidity),
                "temperature_fallback": self.fallback, "humidity_fallback": self.humidity_fallback,
                "stale_sensors": sorted(self.stale), "missing_sensors": sorted(self.missing)}


def _reading(state, kind, value):
    if state.get("state") in MISSING:
        return None
    if kind in ("temperature", "humidity"):
        return plausibility.in_range("room_temp" if kind == "temperature" else "humidity", num(value))
    return value


def _separate(states, room, now, result):
    temp, hum = {}, {}
    for sensor in room.sensors:
        kind, eid = sensor["kind"], sensor["entity"]
        if kind in CONTACTS:
            continue
        st = states.get(eid) or {}
        if stale(st, now):
            result.stale.add(eid)
            continue
        value = _reading(st, kind, st.get("state"))
        if value is None or kind not in fixed_rooms.sensor_kinds(eid, st.get("attributes") or {}):
            result.missing.add(eid)
        elif kind == "temperature":
            temp[eid] = value
        elif kind == "humidity":
            hum[eid] = value
    return temp, hum


def device_temperature(state):
    return _reading(state, "temperature", (state.get("attributes") or {}).get("current_temperature"))


def _devices(states, room, now, result, preferred, separate):
    temp, hum = {}, {}
    for dev in room.devices:
        eid = dev["climate"]
        st = states.get(eid) or {}
        attrs = st.get("attributes") or {}
        if stale(st, now):
            result.stale.add(eid)
        else:
            value = device_temperature(st)
            if value is not None:
                temp[eid] = value
            elif eid in preferred or (not separate and (not room.controller or room.thermostat == eid)):
                result.missing.add(eid)
            if (value := _reading(st, "humidity", attrs.get("current_humidity"))) is not None:
                hum[eid] = value
        if sid := dev.get("humidity"):
            sensor = states.get(sid) or {}
            if stale(sensor, now):
                result.stale.add(sid)
            elif ("humidity" in fixed_rooms.sensor_kinds(sid, sensor.get("attributes") or {})
                  and (value := _reading(sensor, "humidity", sensor.get("state"))) is not None):
                hum.pop(eid, None)
                hum[sid] = value
            else:
                result.missing.add(sid)
    return temp, hum


def read(states, room, now=None) -> Measurements:
    """Gewählte Fühler haben Vorrang. Erst wenn keine Auswahl mehr misst, andere Raumquellen verwenden."""
    now = time.time() if now is None else now
    result = Measurements()
    separate, humidity = _separate(states, room, now, result)
    preferred = [room.temperature_sensor] if room.temperature_mode == "sensor" else room.temperature_sources or []
    devices, device_humidity = _devices(states, room, now, result, preferred, separate)
    # Wie bisher das Mittel der Raumfühler, sonst das erste Gerät mit gültiger Feuchte.
    result.humidity = humidity
    if not humidity and device_humidity:
        eid = next(iter(device_humidity))
        result.humidity = {eid: device_humidity[eid]}
        has_humidity = any(s["kind"] == "humidity" for s in room.sensors)
        replaced = any(d.get("humidity") and d["climate"] == eid for d in room.devices)
        result.humidity_fallback = has_humidity or replaced
    if preferred:
        available = {**separate, **devices}
        result.temperatures = {eid: available[eid] for eid in preferred if eid in available}
        if result.temperatures:
            return result
    if separate:
        result.temperatures = separate
        result.fallback = bool(preferred)
    elif devices:
        controller = room.thermostat if room.controller else None
        result.temperatures = {controller: devices[controller]} if controller in devices else devices
        has_sensor = any(s["kind"] == "temperature" for s in room.sensors)
        result.fallback = bool(preferred or has_sensor or (controller and controller not in devices))
    return result


def message(room, result) -> str:
    """Stabile Texte, damit sich eine Warnung nicht bei jedem Regeltakt ändert."""
    parts = []
    if result.stale:
        parts.append(f"Seit mindestens {STALE_HOURS} h kein neuer Messwert von " + ", ".join(sorted(result.stale)))
    if result.missing:
        parts.append("Kein gültiger Messwert von " + ", ".join(sorted(result.missing)))
    if result.fallback:
        parts.append("Temperatur ersatzweise von " + ", ".join(result.temperatures))
    elif not result.temperatures and (room.devices or any(s["kind"] == "temperature" for s in room.sensors)):
        parts.append("Keine aktuelle Raumtemperatur verfügbar")
    if result.humidity_fallback:
        parts.append("Luftfeuchte ersatzweise von " + ", ".join(result.humidity))
    return f"{room.name} – " + ". ".join(parts) + "."


def check(eng, now=None):
    """Pro Raum eine Meldung. Bei einem Gerätewechsel auch nachts zurückgestellte Meldungen entfernen."""
    now = time.time() if now is None else now
    notifier = eng.notifier
    if notifier is None:
        return
    old = set(notifier.open_keys(PREFIX))
    for room in eng.found.rooms:
        key = PREFIX + room.climate
        result = read(eng.states, room, now)
        if result.stale or result.missing:
            notifier.problem(key, message(room, result), now, notify_unsent=True)
        elif key in old:
            notifier.discard(key)
        old.discard(key)
    for key in old:
        notifier.discard(key)


def _candidates(eng, now):
    """HA sendet bei unveränderten Werten kein state_changed. Vor Ablauf die Meldezeiten neu abfragen."""
    ids = set()
    for room in eng.found.rooms:
        ids.update(s["entity"] for s in room.sensors if s["kind"] not in CONTACTS)
        ids.update(room.climates)
        ids.update(d["humidity"] for d in room.devices if d.get("humidity"))
    return {eid: eng.states.get(eid) for eid in ids
            if eid not in eng.states or stale(eng.states[eid], now + 2 * REFRESH_S)}


async def step(app, now=None):
    """Eine gemeinsame HA-Abfrage bei Bedarf. Neuere Ereignisse und eine neue Engine haben Vorrang."""
    eng = app.eng
    if eng is None:
        return
    now = time.time() if now is None else now
    if now >= getattr(eng, "sensor_refresh_at", 0):
        eng.sensor_refresh_at = now + REFRESH_S
        candidates = _candidates(eng, now)
        if candidates and app.ha.connected.is_set():
            try:
                states = await asyncio.wait_for(app.ha.get_states(), timeout=3)
            except Exception as exc:  # noqa: BLE001 – weiter mit dem letzten bekannten Meldezeitpunkt
                log.warning("Meldezeiten der Raumfühler nicht abrufbar: %s", exc)
            else:
                if app.eng is not eng:
                    return
                for state in states:
                    eid = state["entity_id"]
                    if eid not in candidates or eng.states.get(eid) is not candidates[eid] or state == candidates[eid]:
                        continue
                    previous = reported(candidates[eid] or {})
                    if previous is None or (reported(state) or 0) >= previous:
                        eng.on_state(eid, state)
    if app.eng is eng:
        check(eng, now)
