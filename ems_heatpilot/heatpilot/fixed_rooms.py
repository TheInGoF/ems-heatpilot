"""Feste Räume ab 0.78. Ein Raum besitzt seine Geräte, auch eine leere Liste ist gültig.

Die Kennung kommt vom Server. Der interne Messschlüssel (historisch „climate“) wird einmal
festgelegt und nie aus einem neuen Gerät oder dem Namen rekonstruiert. Für Bestandsräume
bleibt er unverändert, damit auch Ereignisse, Modelle, Aliasse und Tagesstände erhalten
bleiben. Nur Room.thermostat und Room.devices bezeichnen echte HA-Geräte.
"""

from __future__ import annotations

import time
from uuid import uuid4

from . import floor_limit, valve_device
from .room_entry import ENTITY, ID, _comfort, clean_room

SENSORS = {"temperature": "Temperatur", "humidity": "Luftfeuchte", "co2": "CO₂",
           "air_quality": "Luftqualität", "window": "Fenster", "door": "Tür"}
DEVICE_FIELDS = ("climate", "controller", "temperature", "humidity", "heating_power",
                 "valve_pos", "lead", "preset", "preset_max")


def _device(entry: dict) -> dict:
    return {k: entry[k] for k in DEVICE_FIELDS if entry.get(k) is not None}


def layout(cfg, found) -> list[dict]:
    """Alte Einzelgeräte und Gruppen genau so übernehmen, wie sie bisher gemessen wurden.
    Auch in HA fehlende Geräte bleiben sichtbar und lassen sich gezielt entfernen."""
    if cfg.fixed_rooms is not None:
        return cfg.fixed_rooms
    entries = {d["climate"]: d for d in cfg.rooms}
    floors = {f.climate: f for f in floor_limit.floor_rooms(cfg, found.rooms)}
    result = []
    for r in found.rooms:
        devices = []
        for d in r.devices:
            saved = entries.get(d["climate"])
            device = _device(saved if saved else {**d, "temperature": d.get("temp_sensor")})
            if d["climate"] == r.thermostat and r.climate in found.valve_found:
                device.setdefault("heating_power", found.valve_found[r.climate]["sensor"])
            devices.append(device)
        room = {"id": r.room_id, "key": r.climate, "name": r.name, "managed": r.managed,
                "comfort": r.comfort, "devices": devices, "sensors": []}
        if f := floors.get(r.climate):
            room.update(floor_type=f.kind, floor_max_flow=f.max_flow)
        result.append(room)
    return result


def _sensor(s: dict, name: str) -> dict:
    kind, eid = s.get("kind"), str(s.get("entity") or "").strip()
    if not isinstance(kind, str) or kind not in SENSORS:
        raise ValueError(f"{name}: unbekannter Sensortyp")
    domain = "binary_sensor." if kind in ("window", "door") else "sensor."
    if not ENTITY.fullmatch(eid) or not eid.startswith(domain):
        raise ValueError(f"{name}: {SENSORS[kind]} braucht eine {domain}…-Entität")
    return {"kind": kind, "entity": eid}


def _temperature(item: dict, name: str, sensors: list, devices: list) -> dict:
    """Nur die im Raum eingerichteten Fühler und Thermostate zulassen."""
    mode = item.get("temperature_mode", "avg")
    if mode not in ("avg", "max", "min", "sensor"):
        raise ValueError(f"{name}: ungültige Auswahl für die Raumtemperatur")
    choices = [s["entity"] for s in sensors if s["kind"] == "temperature"] + [d["climate"] for d in devices]
    if mode == "sensor":
        source = item.get("temperature_sensor")
        if source not in choices:
            raise ValueError(f"{name}: bitte einen zugeordneten Temperaturfühler wählen")
        return {"temperature_mode": mode, "temperature_sensor": source}
    sources = item.get("temperature_sources")
    if sources is None:
        return {"temperature_mode": mode}
    if not isinstance(sources, list) or not sources or any(e not in choices for e in sources):
        raise ValueError(f"{name}: bitte mindestens einen Temperaturfühler dieses Raums oder Automatik wählen")
    if len(set(sources)) != len(sources):
        raise ValueError(f"{name}: Temperaturfühler doppelt ausgewählt")
    return {"temperature_mode": mode, "temperature_sources": [e for e in choices if e in sources]}


def clean(value, resolve_device=None) -> list[dict]:
    """Eingaben der Oberfläche. Schlüssel und Zeitgrenzen stammen ausschließlich aus assign()."""
    if not isinstance(value, list):
        raise ValueError("Raumliste erwartet")
    result, ids, assigned = [], set(), set()
    for item in value:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"].strip():
            raise ValueError("Bitte jedem Raum einen Namen geben")
        name, rid = item["name"].strip(), item.get("id")
        room = {"name": name, "managed": item.get("managed") is True}
        if not isinstance(item.get("pause_on_open", False), bool):
            raise ValueError(f"{name}: ungültiger Schalter für die Lüftungspause")
        if item.get("pause_on_open"):
            room["pause_on_open"] = True
        if rid is not None:
            if not isinstance(rid, str) or not ID.fullmatch(rid) or rid in ids:
                raise ValueError(f"{name}: ungültige oder doppelte Raumkennung")
            ids.add(rid)
            room["id"] = rid
        room["comfort"] = _comfort(item, name) if item.get("comfort") not in (None, "") else 21.0
        unknown = item.get("floor_type") == floor_limit.UNKNOWN
        room.update(floor_limit.clean_entry({**item, "floor_type": ""} if unknown else item, name))
        if unknown:
            room["floor_type"] = floor_limit.UNKNOWN
        for field in ("devices", "sensors"):
            rows = item.get(field, [])
            if not isinstance(rows, list) or not all(isinstance(d, dict) for d in rows):
                raise ValueError(f"{name}: ungültige Geräteliste")
        devices = [_device(clean_room(resolve_device(d) if resolve_device else d)) for d in item.get("devices", [])]
        for d in devices:
            if not d["climate"].startswith("climate."):
                raise ValueError(f"{name}: ein Thermostat braucht eine climate-Entität")
            for eid in (d["climate"], d.get("valve_pos")):
                if eid and eid in assigned:
                    raise ValueError(f"{name}: {eid} ist schon zugeordnet")
                assigned.add(eid)
        if sum(bool(d.get("controller")) for d in devices) > 1:
            raise ValueError(f"{name}: nur ein Raumregler möglich")
        sensors = [_sensor(s, name) for s in item.get("sensors", [])]
        if len({s["entity"] for s in sensors}) != len(sensors):
            raise ValueError(f"{name}: Sensor doppelt zugeordnet")
        result.append({**room, "devices": devices, "sensors": sensors, **_temperature(item, name, sensors, devices)})
    return result


def _actuators(room):
    return [(d["climate"], bool(d.get("controller")), d.get("valve_pos"), d.get("lead") or "temp")
            for d in room["devices"]]


def sensor_kinds(eid: str, attrs: dict) -> list[str]:
    """In Auswahl, Prüfung und Messung dieselben Einheiten verwenden. Auch HA-Templates
    ohne Geräteklasse zulassen, aber z. B. keine Batterie als Feuchte oder °F als °C."""
    cls, unit = attrs.get("device_class"), attrs.get("unit_of_measurement")
    if eid.startswith("binary_sensor."):
        # Dieselben Magnetkontakte werden an Türen und Fenstern eingesetzt.
        return ["window", "door"] if cls in (None, "", "window", "opening", "door", "garage_door", "contact") else []
    if not eid.startswith("sensor.") or eid.startswith("sensor.heatpilot_"):
        return []
    kinds = ["air_quality"]
    for kind, expected, units in (("temperature", "temperature", ("°C", "C", "℃")),
                                  ("humidity", "humidity", ("%",)),
                                  ("co2", "carbon_dioxide", ("ppm",))):
        if (not cls or cls == expected) and (not unit or unit in units):
            kinds.append(kind)
    return kinds


def _check_devices(room, states, idx):
    from .discovery import is_air_conditioner

    name, direct = room["name"], []
    for d in room["devices"]:
        c = d["climate"]
        shelly = valve_device.shelly(c, idx)
        if is_air_conditioner(states.get(c)):
            raise ValueError(f"{name}: {c} ist eine Klimaanlage")
        if shelly and room["managed"] and not d.get("valve_pos"):
            raise ValueError(f"{name}: bitte am Gerät {c} „Valve position“ (number, 0–100 %) wählen")
        if pos := d.get("valve_pos"):
            attrs = (states.get(pos) or {}).get("attributes") or {}
            if attrs.get("unit_of_measurement") not in (None, "", "%"):
                raise ValueError(f"{name}: {pos} ist keine Ventilstellung in Prozent")
            device, valve = (idx.entity.get(e, {}).get("device_id") for e in (c, pos))
            if device and valve and device != valve:
                raise ValueError(f"{name}: {pos} gehört zu einem anderen Gerät")
            if shelly:
                d["lead"] = "ventil"
        if shelly or d.get("lead") == "ventil":
            direct.append(d)
    if room["managed"] and 0 < len(direct) < len(room["devices"]) and not any(
            d.get("controller") for d in room["devices"]):
        raise ValueError(f"{name}: für die gemeinsame Steuerung müssen alle Thermostate im Raum "
                         "dieselbe Führung verwenden (Ventilstellung oder Solltemperatur).")
    for s in room["sensors"]:
        eid = s["entity"]
        attrs = (states.get(eid) or {}).get("attributes") or {}
        if s["kind"] not in sensor_kinds(eid, attrs):
            raise ValueError(f"{name}: {eid} passt nicht zu {SENSORS[s['kind']]}")


def aggregate(values, mode: str):
    """Mehrere gültige Messwerte eines Raums zusammenfassen."""
    if not values:
        return None
    if mode == "min":
        return min(values)
    if mode == "max":
        return max(values)
    return sum(values) / len(values)


def _sources(room):
    devices = [(d.get("temperature"), d.get("humidity"), d.get("heating_power")) for d in room["devices"]]
    sensors = sorted((s["kind"], s["entity"]) for s in room["sensors"] if s["kind"] in ("temperature", "humidity"))
    return (devices, sensors, room.get("temperature_mode", "avg"), room.get("temperature_sensor"),
            sorted(room.get("temperature_sources") or []))


def assign(rooms: list[dict], before: list[dict], states: dict, idx) -> None:
    """Beim Speichern Schlüssel binden. Fremde Historie und Ventilzustände nicht weiterverwenden."""
    known = {r["id"]: r for r in before}
    now = int(time.time())
    for r in rooms:
        prev = known.get(r.get("id"))
        if "id" not in r:
            r["id"] = "r" + uuid4().hex
            r["key"] = "room." + r["id"]
        elif prev is None:
            raise ValueError(f"{r['name']}: Raum nicht mehr vorhanden – bitte neu laden")
        else:
            r["key"] = prev["key"]
            for field in ("since", "valve_since"):
                if field in prev:
                    r[field] = prev[field]
        if prev is None or any(prev.get(k) != r[k] for k in ("devices", "managed", "sensors")):
            _check_devices(r, states, idx)
        if prev is None or _actuators(prev) != _actuators(r):
            r["since"] = now
            if prev is not None:
                r["valve_since"] = max(now, prev.get("valve_since", 0) + 1)
        elif _sources(prev) != _sources(r):
            r["since"] = now


def from_settings(rooms: list[dict]) -> list[dict]:
    """Vollständige Einträge auch bei direkt eingelesenen Konfigurationen."""
    from .room_ids import new_id

    result, used = [], set()
    for r in rooms:
        rid = r.get("id") or new_id(r["name"], used)
        used.add(rid)
        result.append({"managed": False, "comfort": 21.0, "devices": [], "sensors": [],
                       **r, "id": rid, "key": r.get("key") or "room." + rid})
    return result


def entries(rooms: list[dict]) -> list[dict]:
    """Geräteansicht für die bisherige Entitäten- und Hydraulikdiagnose."""
    return [{**d, "id": r["id"], "name": r["name"], "group": r["name"],
             "comfort": r["comfort"], "managed": r["managed"]}
            for r in rooms for d in r["devices"]]


def fixed_room(entry: dict, by_id: dict, idx):
    """Nur die Geräte dieses Raums gruppieren. Der Name ist nie die Identität."""
    from .discovery import Room, climate_info, group_rooms

    name, key = entry["name"], entry["key"]
    devices = [{**d, "group": name, "managed": entry["managed"], "comfort": entry["comfort"]}
               for d in entry["devices"]]
    if devices:
        info = {d["climate"]: climate_info(d["climate"], idx, by_id) for d in devices}
        room, = group_rooms(devices, by_id, idx.entity, info)
        room.primary, room.climate = room.climate, key
        # Nur ausdrücklich zugewiesene Ventile freigeben. Die Plattform bleibt z. B. „mqtt“.
        by_climate = {d["climate"]: d for d in devices}
        if valve_device.shelly(room.primary, idx):
            room.lead = "ventil"
            if not room.valve_pos:
                room.managed = False
        for member in room.members:
            d = by_climate[member["climate"]]
            if d.get("lead") == "ventil" or valve_device.shelly(d["climate"], idx):
                member["lead"] = "ventil"
    else:
        room = Room(name, key, comfort=entry["comfort"])
    room.fixed, room.room_id = True, entry["id"]
    room.sensors = entry["sensors"]
    room.pause_on_open = entry.get("pause_on_open") is True
    room.temperature_mode = entry.get("temperature_mode", "avg")
    room.temperature_sensor = entry.get("temperature_sensor")
    room.temperature_sources = entry.get("temperature_sources")
    room.since = entry.get("since", 0)
    return room


def reset_actuators(store, rooms: list[dict], old) -> None:
    """Nach dem Sichern der alten Engine, vor dem Laden der neuen. Auch nach Abbruch
    zwischen settings.json und SQLite genau einmal. Raumwerte und Raummodell bleiben."""
    from . import control, controlloop, room_adopt, valve_control, valve_dry, valve_pid_control, valve_since

    cut = valve_since.get(store)
    changed = {r["key"]: r["valve_since"] for r in rooms if r.get("valve_since", 0) > cut.get(r["key"], 0)}
    if not changed:
        return
    pid = getattr(old, "valve_pid", None)
    state = pid.state if pid else store.get(valve_pid_control.KV) or {}
    boosts = store.get(control.KV) or {}
    loop = store.get(controlloop.KV_STATE) or {}
    guides = {k: store.get(k) or {} for k in (valve_control.KV_STATE, valve_dry.KV_STATE)}
    previous = getattr(old, "control_loop", None)
    with store.db:
        for key in changed:
            store.db.execute("DELETE FROM kv WHERE key = ?", (f"model.valve.{key}",))
            boosts.pop(key, None)
            # „Aus“, manuelles Soll und eigene Boosts gehören zum Raum. Schreibversuche gehören zum Gerät.
            if key in loop:
                loop[key] = {k: v for k, v in loop[key].items() if k in ("own", "tune", "damp")}
            if previous is not None:
                # release() kann beim Abschalten eines anderen Raums noch einmal alles sichern.
                previous.state[key] = loop.get(key, {})
                for values in previous.guide.st.values():
                    values.pop(key, None)
            state.get("rooms", {}).pop(key, None)
            for part in (state.get("bal", {}), *guides.values()):
                for values in part.values():
                    if isinstance(values, dict):
                        values.pop(key, None)
        for k, v in {control.KV: boosts, controlloop.KV_STATE: loop, valve_pid_control.KV: state,
                     **guides, valve_since.KEY: {**cut, **changed}}.items():
            room_adopt._put(store.db, k, v)


def prepare(app, clean: dict, idx) -> str | None:
    """Vor dem Speichern die aktuelle Belegung prüfen, auch bei einer alten Browserseite."""
    from . import room_identity

    if app.eng is None or room_identity.open_switches(app.store):
        return "Bitte erst den offenen Thermostatwechsel abschließen und neu laden."
    try:
        assign(clean["fixed_rooms"], layout(app.cfg, app.eng.found), app.eng.states, idx)
    except ValueError as err:
        return str(err)
    # Nur eine Quelle für die gespeicherten Zuordnungen.
    clean["rooms"], clean["floor_heating_rooms"] = [], []
    return None
