"""Batterien der eingebundenen Geräte über die Home-Assistant-Geräteregistry zuordnen."""

from __future__ import annotations

from .values import num

PREFIX = "battery:"
LOW, CLEAR = 20, 25
KV = "battery.warnings"


def attach(eng, idx) -> None:
    """Jedes Gerät einmal erfassen, auch wenn mehrere seiner Entitäten oder Räume eingebunden sind."""
    devices = {}

    def add(eid, room=None):
        entry = idx.entity.get(eid, {})
        if not eid or entry.get("disabled_by"):
            return
        did = entry.get("device_id")
        key = did or eid
        if key not in devices:
            dev = idx.device_of(eid)
            attrs = (eng.states.get(eid) or {}).get("attributes") or {}
            name = dev.get("name_by_user") or dev.get("name") or attrs.get("friendly_name") or eid
            devices[key] = {"name": name, "rooms": {}, "sources": {
                s for s in idx.by_device.get(did, ()) if s.startswith(("sensor.", "binary_sensor."))
                and not idx.entity[s].get("disabled_by")}}
        devices[key]["sources"].add(eid)
        if room:
            devices[key]["rooms"][room.climate] = room.name

    for room in eng.found.rooms:
        for device in room.devices:
            for field in ("climate", "temp_sensor", "humidity", "heating_power", "valve_pos"):
                add(device.get(field), room)
        for sensor in room.sensors:
            add(sensor["entity"], room)
    for eid in eng.found.all_sensor_ids():
        add(eid)
    eng.battery_devices = devices
    eng.battery_warnings = eng.store.get(KV) or {}
    for key in eng.battery_warnings.keys() - devices.keys():
        eng.notifier.discard(PREFIX + key)
    check(eng)


def _percent(value):
    if isinstance(value, bool):
        return None
    n = num(value)
    return n if n is not None and 0 <= n <= 100 else None


def _read(states, sources):
    levels, flags, known = [], [], False
    for eid in sources:
        state = states.get(eid) or {}
        value, attrs = state.get("state"), state.get("attributes") or {}
        cls, unit = attrs.get("device_class"), attrs.get("unit_of_measurement")
        named = eid.endswith(("_battery", "_battery_level", "_batterie", "_batteriestand"))
        weak = eid.endswith(("_battery_low", "_low_battery", "_batterie_schwach"))
        level = eid.startswith("sensor.") and (
            cls == "battery" and unit in (None, "%") or not cls and unit == "%" and named)
        low = eid.startswith("binary_sensor.") and (cls == "battery" or (cls in (None, "", "problem") and weak))
        known |= level or low or any(k in attrs for k in ("battery_level", "battery", "battery_low", "low_battery"))
        if value in (None, "unknown", "unavailable"):
            continue
        for v in (value if level else None, attrs.get("battery_level"), attrs.get("battery")):
            if (n := _percent(v)) is not None:
                levels.append(n)
        for text in (attrs.get("battery"), value if level else None):
            if str(text).lower() in ("low", "normal", "ok"):
                flags.append(str(text).lower() == "low")
        for v in (value if low else None, attrs.get("battery_low"), attrs.get("low_battery")):
            status = str(v).lower()
            if status in ("on", "true", "1", "off", "false", "0"):
                flags.append(status in ("on", "true", "1"))
    return known, min(levels, default=None), any(flags) if flags else None


def check(eng, now=None) -> None:
    """Eine Warnung je Gerät. Fehlende Werte sind weder leere Batterien noch eine Entwarnung."""
    rows, warnings, keep = [], {}, {}
    notifier = eng.notifier
    for key, device in eng.battery_devices.items():
        known, level, flag = _read(eng.states, device["sources"])
        previous = eng.battery_warnings.get(key, {})
        if not known and not previous:
            continue
        percent_low = previous.get("percent", False)
        if level is not None:
            percent_low = level <= (CLEAR if percent_low else LOW)
        reported = previous.get("reported", False) if flag is None else flag
        low = percent_low or reported
        name, rooms = device["name"], device["rooms"]
        label = " · ".join([*rooms.values(), name])
        rows.append({"name": name, "rooms": list(rooms), "room_names": list(rooms.values()), "level": level, "low": low,
                     "available": level is not None or flag is not None})
        if low:
            warnings[key] = {"percent": percent_low, "reported": reported}
            detail = f" ({level:g} %)" if level is not None else ""
            text = f"{label} – Batterie schwach{detail}. Bitte wechseln oder aufladen."
            keep[PREFIX + key] = text
            notifier.problem(PREFIX + key, text, now, notify_unsent=True)
        elif previous:
            notifier.solved(PREFIX + key, f"{label} – Batterie wieder in Ordnung.", now)
    notifier.settle(PREFIX, keep, now)
    if warnings != eng.battery_warnings:
        eng.store.put(KV, warnings)
        eng.battery_warnings = warnings
    eng.batteries = sorted(rows, key=lambda x: (not x["low"], x["name"]))


async def step(app, now=None):
    if getattr(app.eng, "battery_devices", None):
        check(app.eng, now)
