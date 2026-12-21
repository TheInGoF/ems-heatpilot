"""Feste Räume ab 0.78. Ein Raum besitzt seine Geräte, auch eine leere Liste ist gültig.

Die Kennung kommt vom Server. Der interne Messschlüssel (historisch „climate“) wird einmal
festgelegt und nie aus einem neuen Gerät oder dem Namen rekonstruiert. Für Bestandsräume
bleibt er unverändert, damit auch Ereignisse, Modelle, Aliasse und Tagesstände erhalten
bleiben. Nur Room.thermostat und Room.devices bezeichnen echte HA-Geräte.
"""

from __future__ import annotations

import time
from uuid import uuid4

from . import floor_limit
from .room_lead import SHELLY
from .room_entry import ENTITY, ID, _comfort, clean_room

SENSORS = {"temperature": "Temperatur", "humidity": "Luftfeuchte", "co2": "CO₂",
           "air_quality": "Luftqualität", "window": "Fenster"}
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
    domain = "binary_sensor." if kind == "window" else "sensor."
    if not ENTITY.fullmatch(eid) or not eid.startswith(domain):
        raise ValueError(f"{name}: {SENSORS[kind]} braucht eine {domain}…-Entität")
    return {"kind": kind, "entity": eid}


def clean(value) -> list[dict]:
    """Eingaben der Oberfläche. Schlüssel und Zeitgrenzen stammen ausschließlich aus assign()."""
    if not isinstance(value, list):
        raise ValueError("Raumliste erwartet")
    result, ids, assigned = [], set(), set()
    for item in value:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str) or not item["name"].strip():
            raise ValueError("Bitte jedem Raum einen Namen geben")
        name, rid = item["name"].strip(), item.get("id")
        room = {"name": name, "managed": item.get("managed") is True}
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
        devices = [_device(clean_room(d)) for d in item.get("devices", [])]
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
        result.append({**room, "devices": devices, "sensors": sensors})
    return result


def _actuators(room):
    return [(d["climate"], bool(d.get("controller")), d.get("valve_pos"), d.get("lead") or "temp")
            for d in room["devices"]]


def sensor_kinds(eid: str, attrs: dict) -> list[str]:
    """In Auswahl, Prüfung und Messung dieselben Einheiten verwenden. Auch HA-Templates
    ohne Geräteklasse zulassen, aber z. B. keine Batterie als Feuchte oder °F als °C."""
    cls, unit = attrs.get("device_class"), attrs.get("unit_of_measurement")
    if eid.startswith("binary_sensor."):
        return ["window"] if cls in (None, "window", "opening", "door", "garage_door") else []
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
        shelly = idx.entity.get(c, {}).get("platform") == SHELLY
        if is_air_conditioner(states.get(c)):
            raise ValueError(f"{name}: {c} ist eine Klimaanlage")
        if shelly and room["managed"] and not d.get("valve_pos"):
            raise ValueError(f"{name}: für Shelly bitte die Ventilstellung (number) wählen")
        if pos := d.get("valve_pos"):
            attrs = (states.get(pos) or {}).get("attributes") or {}
            if attrs.get("unit_of_measurement") not in (None, "%"):
                raise ValueError(f"{name}: {pos} ist keine Ventilstellung in Prozent")
            device, valve = (idx.entity.get(e, {}).get("device_id") for e in (c, pos))
            if shelly and device and valve and device != valve:
                raise ValueError(f"{name}: {pos} gehört zu einem anderen Gerät")
            if shelly:
                d["lead"] = "ventil"
        if shelly or d.get("lead") == "ventil":
            direct.append(d)
    if room["managed"] and direct and len(room["devices"]) > 1 and not any(
            d.get("controller") for d in room["devices"]):
        raise ValueError(f"{name}: bei direkter Ventilsteuerung bitte einen alleinigen Raumregler wählen")
    for s in room["sensors"]:
        eid = s["entity"]
        attrs = (states.get(eid) or {}).get("attributes") or {}
        if s["kind"] not in sensor_kinds(eid, attrs):
            raise ValueError(f"{name}: {eid} passt nicht zu {SENSORS[s['kind']]}")


def _sources(room):
    devices = [(d.get("temperature"), d.get("humidity"), d.get("heating_power")) for d in room["devices"]]
    return devices, sorted((s["kind"], s["entity"]) for s in room["sensors"] if s["kind"] in ("temperature", "humidity"))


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
        if room.platform == SHELLY and not room.valve_pos:
            room.managed = False
    else:
        room = Room(name, key, comfort=entry["comfort"])
    room.fixed, room.room_id = True, entry["id"]
    room.sensors = entry["sensors"]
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


async def prepare(app, clean: dict) -> str | None:
    """Vor dem Speichern die aktuelle Belegung prüfen, auch bei einer alten Browserseite."""
    from . import room_identity
    from .discovery import Registry

    if app.eng is None or room_identity.open_switches(app.store):
        return "Bitte erst den offenen Thermostatwechsel abschließen und neu laden."
    try:
        assign(clean["fixed_rooms"], layout(app.cfg, app.eng.found),
               app.eng.states, Registry.of(await app.registry()).lookup())
    except ValueError as err:
        return str(err)
    # Nur eine Quelle für die gespeicherten Zuordnungen.
    clean["rooms"], clean["floor_heating_rooms"] = [], []
    return None
