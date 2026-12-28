"""Feste Räume vom alten settings.json bis zu den HA-Schreibzielen und zum Neustart."""

import asyncio
import json
import time
from copy import deepcopy

import pytest
from aiohttp.test_utils import TestClient, TestServer

from heatpilot import backfill, card_bridge, config, fixed_rooms, floor_limit, main, room_identity, valve_since, web
from heatpilot.control import ControlError
from heatpilot.ha_client import HAClient
from heatpilot.web import make_app

OLD, NEW, POS = "climate.tado", "climate.shelly", "number.shelly_valve"
LEGACY = {"rooms": [{"climate": OLD, "name": "Wohnzimmer", "comfort": 22.5, "managed": True,
                     "floor_type": "rtl", "floor_max_flow": 39, "heating_power": "sensor.tado_power"}],
          "backfill_days": 0, "control_mode": "heatpilot"}
SENSORS = [{"kind": "temperature", "entity": "sensor.air_temp"}, {"kind": "humidity", "entity": "sensor.rh"},
           {"kind": "window", "entity": "binary_sensor.window"}, {"kind": "co2", "entity": "sensor.co2"},
           {"kind": "air_quality", "entity": "sensor.air"}]


def state(eid, value, **attrs):
    return {"entity_id": eid, "state": str(value), "attributes": {"friendly_name": eid, **attrs}}


class Home(HAClient):
    def __init__(self):
        super().__init__()
        self.calls = []
        self.states = [state(OLD, "auto", current_temperature=19, temperature=20),
                       state(NEW, "heat", current_temperature=24, temperature=17, current_humidity=50),
                       state("climate.extra", "heat", current_temperature=23, temperature=21),
                       state(POS, 35, min=0, max=100, unit_of_measurement="%"),
                       state("sensor.tado_power", 91, unit_of_measurement="%"),
                       state("sensor.air_temp", 20.5, unit_of_measurement="°C", device_class="temperature"),
                       state("sensor.rh", 44, unit_of_measurement="%", device_class="humidity"),
                       state("sensor.co2", 721, unit_of_measurement="ppm", device_class="carbon_dioxide"),
                       state("sensor.air", 31, device_class="aqi"),
                       state("binary_sensor.window", "on", device_class="window")]

    async def get_states(self):
        return self.states

    async def entity_registry(self):
        return [{"entity_id": eid, "device_id": "s" if eid in (NEW, POS) else eid,
                 "platform": "shelly" if eid in (NEW, POS) else "tado" if eid == OLD else "test"}
                for eid in (s["entity_id"] for s in self.states)]

    async def devices(self):
        return []

    device_registry = area_registry = list_statistic_ids = devices

    async def get_services(self):
        return {}

    async def call(self, payload, timeout=30):
        self.calls.append(payload)
        return []

    async def history(self, ids, start, end, attributes=False):
        return {NEW: [{"lu": start.timestamp(), "s": "heat", "a": {"current_temperature": 26}}]} if NEW in ids else {}


def setup(tmp_path, monkeypatch, raw=LEGACY):
    monkeypatch.setenv("HEATPILOT_LOG_DIR", str(tmp_path))
    for module in (config, main):
        monkeypatch.setattr(module, "DATA_DIR", tmp_path)
    monkeypatch.setattr(config, "BACKUP_DIR", tmp_path / "backup")
    (tmp_path / config.SETTINGS_NAME).write_text(json.dumps(raw))
    app = main.App()
    app.ha = Home()
    return app


async def get(client, route):
    response = await client.get("/api/" + route)
    assert response.status == 200, (route, await response.text())
    return await response.json()


async def save(client, *rooms):
    response = await client.post("/api/settings", json={"fixed_rooms": list(rooms), "flow_set_entity": ""})
    body = await response.json()
    assert response.status == 200 and not body["switches"], body


def test_tado_empty_restart_shelly_with_history_and_control(tmp_path, monkeypatch):
    async def scenario():
        app = setup(tmp_path, monkeypatch)
        await app.build(False)
        eng, store = app.eng, app.store
        now = int(time.time())
        store.add_room_samples([(now - 3600, OLD, 19.4, 21, 33, 41), (now - 300, OLD, 19.8, 21, 40, 42)])
        store.add_room_event(now - 3600, now - 900, OLD, 2.4)
        eng.rooms[OLD].rls.updates = 456
        eng.valves[OLD].valve_n = 567
        eng.save()
        stored = [tuple(x) for x in store.query("SELECT * FROM room_samples")]
        model = store.get(f"model.room.{OLD}")
        async with TestClient(TestServer(make_app(app))) as client:
            room, = (await get(client, "settings"))["room_layout"]
            rid = room["id"]
            assert rid and room["devices"][0]["climate"] == OLD
            room.update(devices=[], sensors=SENSORS)
            await save(client, room)
            empty, = app.eng.found.rooms
            assert not empty.write_targets and not empty.managed and app.control.rooms == set()
            assert app.eng.room_reading(empty) == (OLD, 20.5, None, None, 44)
            assert floor_limit.flow_cap(floor_limit.floor_rooms(app.cfg, [empty]), {})[0] == 39
            with pytest.raises(ControlError):
                await app.control.set_temp(OLD, 22)
            app.eng.control_now()
            app.eng.record_live()
            for route in ("settings", "summary", "heat", "entity_map", "sensors", "preview", "live", "diagnostics"):
                await get(client, route)
            assert not app.ha.calls
        store.db.close()
        app = main.App()
        app.ha = Home()
        await app.build(False)
        async with TestClient(TestServer(make_app(app))) as client:
            room, = (await get(client, "settings"))["room_layout"]
            assert room["id"] == rid and room["managed"] and room["devices"] == []
            room["devices"] = [{"climate": NEW, "valve_pos": POS, "lead": "ventil"}]
            monkeypatch.setattr(type(app.cfg), "is_night_at", lambda *_: False)
            await save(client, room)
            await verify_swap(app, client, rid, stored, model)
    asyncio.run(scenario())


async def verify_swap(app, client, rid, stored, model):
    eng, store = app.eng, app.store
    r, = eng.found.rooms
    assert (r.room_id, r.name, r.comfort, r.managed) == (rid, "Wohnzimmer", 22.5, True)
    assert r.thermostat == NEW and r.climates == [NEW] and r.lead == "ventil"
    assert app.control.rooms == {NEW} and app.control.valves == {POS: r.name}
    assert eng.room_reading(r) == (OLD, 20.5, 22.5, 35, 44)
    assert not app.job and not room_identity.open_switches(store)
    assert [tuple(x) for x in store.query("SELECT * FROM room_samples")] == stored
    assert len(store.query("SELECT * FROM room_events WHERE room=?", (OLD,))) == 1
    assert eng.rooms[OLD].to_dict() == model and eng.valves[OLD].valve_n == 0
    assert valve_since.of(store, OLD) and not eng.valves[OLD].binary_dev
    heat, = (await get(client, "heat"))["rooms"]
    assert heat["temp"] == 20.5 and heat["humidity"] == 44 and heat["target"] == 22.5
    assert heat["devices"][0]["target"] == 17 and heat["control"]["desired"] == 22.5
    assert not heat["tado_cloud"] and heat["thermostat"] == NEW
    assert [s["value"] for s in heat["sensors"]] == ["20.5", "44", "on", "721", "31"]
    (_, temp, card), = card_bridge.rooms(eng, app.control)
    assert temp == 20.5 and card["thermostat"] == NEW and card["sensors"] == heat["sensors"]
    # Das Ventil folgt dem separaten Fühler (20,5 °C), obwohl das TRV selbst 24 °C meldet.
    assert await main.valve_pid_step(app) == 1
    assert app.ha.calls[0]["service_data"]["value"] > 35
    eng.on_state("sensor.air_temp", None)
    assert eng.room_reading(r)[1] == 24
    assert await backfill.backfill_rooms(app.ha, eng, [r], 2) == 0
    with pytest.raises(PermissionError):
        await app.control.apply(OLD, 22, "Test")
    assert [c["target"]["entity_id"] for c in app.ha.calls] == [POS]
    await app.build(False)
    assert app.eng.rooms[OLD].rls.updates == 456 and app.eng.found.rooms[0].sensors == SENSORS


def test_same_save_swap_and_move_old_device_no_cross_writes(tmp_path, monkeypatch):
    async def scenario():
        app = setup(tmp_path, monkeypatch)
        await app.build(False)
        old, = fixed_rooms.layout(app.cfg, app.eng.found)
        app.eng.rooms[OLD].rls.updates = 901
        old.update(name="Wohnen", devices=[{"climate": "climate.extra"}], key="climate.forged")
        other = {"name": "Küche", "devices": [{"climate": OLD}]}
        assert not await app.apply_settings({"fixed_rooms": [other, old]})
        kitchen, living = app.eng.found.rooms
        assert living.climate == OLD and living.thermostat == "climate.extra"
        assert kitchen.climate != OLD and kitchen.thermostat == OLD
        assert app.eng.rooms[living.climate].rls.updates == 901
        assert app.eng.rooms[kitchen.climate].rls.updates == 0
        assert app.control.target(living.climate) == 21 and app.control.target(kitchen.climate) == 20
        app.eng.on_state(OLD, None)
        assert app.eng.setpoint_demand() is False  # 23 °C bei Soll 21 °C am neuen Gerät
        app.eng.on_state("climate.extra", state("climate.extra", "heat", current_temperature=19, temperature=21))
        assert app.eng.setpoint_demand() is True
        await app.control.set_temp(living.climate, 23)
        await app.control.set_temp(kitchen.climate, 20)
        assert [p["target"]["entity_id"] for p in app.ha.calls] == ["climate.extra", OLD]
        assert not await app.apply_settings({"fixed_rooms": []})
        assert app.eng.found.rooms == []  # keine automatische Wiederaufnahme
    asyncio.run(scenario())


def test_new_empty_room_and_group_controller(tmp_path, monkeypatch):
    async def scenario():
        app = setup(tmp_path, monkeypatch, {"fixed_rooms": []})
        await app.build(False)
        assert not await app.apply_settings({"fixed_rooms": [{"name": "Bad"}]})
        room, = deepcopy(app.cfg.fixed_rooms)
        key = room["key"]
        assert app.eng.room_reading(app.eng.found.rooms[0]) is None
        room["devices"] = [{"climate": OLD}, {"climate": "climate.extra", "controller": True}]
        assert not await app.apply_settings({"fixed_rooms": [room]})
        r, = app.eng.found.rooms
        assert r.climate == key and r.write_targets == ["climate.extra"]
        assert app.eng.room_reading(r)[1:3] == (23, 21)
        room["devices"][1]["controller"] = False
        assert not await app.apply_settings({"fixed_rooms": [room]})
        assert app.eng.room_reading(app.eng.found.rooms[0])[1] == 21
        await app.control.apply(key, 22, "Test")
        assert [p["target"]["entity_id"] for p in app.ha.calls if p["service"] == "set_temperature"] == [OLD, "climate.extra"]
    asyncio.run(scenario())


@pytest.mark.parametrize("rooms", [
    [{}], [{"name": "Bad", "devices": [{"climate": "sensor.x"}]}],
    [{"name": "Bad", "sensors": [{"kind": "window", "entity": "sensor.x"}]}],
    [{"name": "Bad", "sensors": [{"kind": "co2", "entity": "number.y"}]}],
    [{"name": "Bad", "devices": [{"climate": NEW, "lead": "ventil"}]}],
    [{"name": "Bad", "devices": [{"climate": OLD}]}, {"name": "Flur", "devices": [{"climate": OLD}]}],
    [{"name": "Bad", "id": "r1"}, {"name": "Flur", "id": "r1"}],
])
def test_invalid_assignments(rooms):
    assert config.validate({"fixed_rooms": rooms})[1]


def test_offline_tado_and_direct_swap_clears_only_actuator_state(tmp_path, monkeypatch):
    from heatpilot import control, controlloop, room_modes

    async def scenario():
        app = setup(tmp_path, monkeypatch)
        app.ha.states = [s for s in app.ha.states if s["entity_id"] != OLD]
        await app.build(False)
        room, = fixed_rooms.layout(app.cfg, app.eng.found)
        assert room["devices"][0]["climate"] == OLD
        room_modes.take(app, "temp", {"room": OLD, "temp": 22.5})
        loop = app.eng.control_loop
        loop.state[OLD].update(fails=5, tried=17, last_written=17)
        app.store.put(controlloop.KV_STATE, loop.state)
        app.eng.valve_pid.state["rooms"] = {OLD: {"hold_until": time.time() + 1800}}
        app.store.put(control.KV, {OLD: {"targets": [OLD], "local": True, "end": time.time() + 300}})
        room["devices"] = [{"climate": NEW, "valve_pos": POS}]
        assert await app.apply_settings({"fixed_rooms": [room]}) == []
        assert not app.control.boosts and OLD not in app.eng.valve_pid.state["rooms"]
        assert app.eng.control_loop.state[OLD]["own"]["sp"] == 22.5
        assert "tried" not in app.eng.control_loop.state[OLD] and not app.ha.calls
        r, = app.eng.found.rooms
        assert r.thermostat == NEW and r.climate == OLD and r.lead == "ventil"
        # Neue Anzeigesensoren oder eine Umbenennung setzen den Lernstand nicht nochmals zurück.
        app.eng.valves[OLD].valve_n = 101
        saved, = deepcopy(app.cfg.fixed_rooms)
        saved.update(name="Wohnen", sensors=SENSORS[2:])
        assert not await app.apply_settings({"fixed_rooms": [saved]})
        assert app.eng.valves[OLD].valve_n == 101 and app.eng.found.rooms[0].since == r.since
    asyncio.run(scenario())


def test_independent_sensor_measurements_and_unit_guard(tmp_path, monkeypatch):
    async def scenario():
        app = setup(tmp_path, monkeypatch, {"fixed_rooms": []})
        app.ha.states.append(state("sensor.second", 19.5, unit_of_measurement="°C"))
        await app.build(False)
        room = {"name": "Küche", "sensors": SENSORS + [{"kind": "temperature", "entity": "sensor.second"}]}
        assert not await app.apply_settings({"fixed_rooms": [room]})
        r, = app.eng.found.rooms
        assert app.eng.room_reading(r) == (r.climate, 20, None, None, 44)
        app.eng.on_state("sensor.second", state("sensor.second", 31, unit_of_measurement="°F"))
        app.eng.on_state("binary_sensor.window", None)
        assert app.eng.room_reading(r)[1] == 20.5
        assert app.eng.room_sensors(r)[2]["value"] is None
        for eid in ("sensor.second", "sensor.rh", "sensor.co2", "sensor.heatpilot_raum_kueche"):
            room["sensors"] = [{"kind": "temperature", "entity": eid}]
            assert await app.apply_settings({"fixed_rooms": [room]})
        assert app.eng.found.rooms == [r] and not app.ha.calls
    asyncio.run(scenario())


def test_invalid_valve_or_room_controllers_leave_saved_room_intact(tmp_path, monkeypatch):
    async def scenario():
        app = setup(tmp_path, monkeypatch)
        app.ha.states.extend([state("number.other", 24, unit_of_measurement="%"),
                              state("climate.air", "heat", hvac_modes=["cool", "heat"])])
        await app.build(False)
        room, = fixed_rooms.layout(app.cfg, app.eng.found)
        for devices in ([{"climate": NEW}], [{"climate": NEW, "valve_pos": "number.other"}],
                        [{"climate": "climate.air"}], [{"climate": OLD}, {"climate": NEW, "valve_pos": POS}]):
            assert await app.apply_settings({"fixed_rooms": [{**room, "devices": devices}]})
            assert app.control.rooms == {OLD} and not app.ha.calls
        assert config.Config.load().fixed_rooms is None
    asyncio.run(scenario())


def picker() -> str:
    """Gerätesuche der Raumseite (0.84.6)."""
    return (web.STATIC / "geraetewahl.js").read_text(encoding="utf-8")


def test_editor_keeps_room_and_independent_sensors_on_swap(tmp_path):
    from test_ui_v361 import script, source
    from test_ui_v43 import run_js

    js = script()
    names = ("ROOM_SEL", "sibling", "climateEntities", "isTemp", "addDevice", "removeDevice",
             "roomModel", "STAGE_NAME", "fixedTiles", "collect")
    result = run_js(tmp_path, """
const SET = {layout: [{id:"r1", key:"climate.tado", name:"Wohnzimmer", comfort:22, managed:true,
  devices:[{climate:"climate.tado", temperature:"sensor.air", humidity:"sensor.trv"}],
  sensors:[{kind:"window", entity:"binary_sensor.window"}]}]};
const ENT = [{id:"climate.tado", device_id:"t", name:"Tado"}, {id:"climate.shelly", name:"Shelly", platform:"shelly"},
  {id:"sensor.trv", device_id:"t"}, {id:"sensor.air", device_id:"separat"},
  {id:"sensor.co2", name:"CO₂", sensor_kinds:["co2"]}, {id:"climate.anlage", name:"Anlage", ems:true}];
const roomChanged = () => fixedTiles();
ROOM_SEL = "0";
removeDevice("devices", 0);
const empty = $("room-tiles").innerHTML;
const ids = (kind) => pickDevices(kind).map((e) => e.id).join(" ");
const options = ids("climate"), co2 = ids("co2");
addDevice("climate", "climate.shelly"); addDevice("co2", "sensor.co2");
const emCollect = (o) => o;
Object.setPrototypeOf(ELS, new Proxy({}, {get: (_, k) => k.startsWith("f-") ? {value:""} : undefined}));
out({empty, options, co2, assigned:ids("climate"), layout:collect().fixed_rooms});
""", extra=picker() + "\n".join(source(js, name) for name in names) + "\n")
    assert "ohne Thermostat" in result["empty"] and "Wohnzimmer" in result["empty"]
    assert "climate.shelly" in result["options"] and "climate.anlage" not in result["options"]
    assert "sensor.co2" in result["co2"] and "climate.shelly" not in result["assigned"]
    room, = result["layout"]
    assert (room["id"], room["comfort"], room["devices"][0]["climate"]) == ("r1", 22, NEW)
    assert [s["entity"] for s in room["sensors"]] == ["binary_sensor.window", "sensor.air", "sensor.co2"]


def test_migrate_group_preserves_controller_history_and_strictest_floor_limit(tmp_path, monkeypatch):
    legacy = {"rooms": [
        {"climate": OLD, "group": "Wohnzimmer", "floor_type": "rtl", "floor_max_flow": 38, "managed": True},
        {"climate": "climate.extra", "group": "Wohnzimmer", "comfort": 21.5, "controller": True,
         "floor_type": "direkt", "floor_max_flow": 45}], "backfill_days": 0}

    async def scenario():
        app = setup(tmp_path, monkeypatch, legacy)
        await app.build(False)
        room, = fixed_rooms.layout(app.cfg, app.eng.found)
        app.eng.valves["climate.extra"].valve_n = 89
        assert room["key"] == "climate.extra" and room["comfort"] == 21.5 and room["managed"]
        assert room["floor_max_flow"] == 38
        assert await app.apply_settings({"fixed_rooms": [room]}) == []
        new, = app.eng.found.rooms
        assert new.write_targets == ["climate.extra"]
        assert not new.since and app.eng.valves[new.climate].valve_n == 89
        assert floor_limit.flow_cap(floor_limit.floor_rooms(app.cfg, [new]), {})[0] == 38
        room["devices"] = [d for d in room["devices"] if d["climate"] == OLD]
        assert not await app.apply_settings({"fixed_rooms": [room]})
        after, = app.eng.found.rooms
        assert after.climate == new.climate and after.thermostat == OLD
        assert after.room_id == new.room_id and after.comfort == 21.5 and after.managed
        assert app.eng.valves[after.climate].valve_n == 0
    asyncio.run(scenario())
