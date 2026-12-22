"""0.78.1 – zwei Shelly SBTR-001AEU über Zigbee2MQTT ohne Wandregler und die Messwerte eines Raums."""

import asyncio
from copy import deepcopy

import pytest
from aiohttp.test_utils import TestClient, TestServer

from heatpilot import backfill, config, main, room_alias, room_modes, valve_device
from heatpilot.discovery import Registry
from heatpilot.valve_pid_control import HAND_HOLD_S
from heatpilot.web import make_app
from test_fixed_rooms78 import Home, OLD, get, save, setup, state

COUCH = "climate.shelly_trv_wohnzimmer_couch"
FENSTER = "climate.shelly_trv_wohnzimmer_fenster"
VALVE1 = "number.shelly_trv_wohnzimmer_couch_valve_position"
VALVE2 = "number.manuell_umbenannt"
T1, T2, T3 = "sensor.sofa", "sensor.tisch", "sensor.tuer"
TEMPS = [{"kind": "temperature", "entity": t} for t in (T1, T2, T3)]


class ZigbeeHome(Home):
    def __init__(self):
        super().__init__()
        self.states = [state(OLD, "auto", temperature=20, current_temperature=19)]
        self.registry = [{"entity_id": OLD, "platform": "tado", "device_id": "alt"}]
        for c, pos, temp in [(COUCH, VALVE1, 19.9), (FENSTER, VALVE2, 20.1)]:
            name = c.split(".")[1]
            for s in (state(c, "off", temperature=4, current_temperature=temp, hvac_modes=["off", "heat"]),
                      state(pos, 0, min=0, max=100, step=1, unit_of_measurement="%",
                            friendly_name="Valve position" if c == COUCH else "Stellantrieb"),
                      state("number." + name + "_max_heat_setpoint_limit", 30, unit_of_measurement="°C"),
                      state("number." + name + "_min_heat_setpoint_limit", 4, unit_of_measurement="°C"),
                      state("number." + name + "_temperature", 20, unit_of_measurement="°C"),
                      state("switch." + name + "_manual_mode", "on"),
                      state("sensor." + name + "_battery", 99, device_class="battery", unit_of_measurement="%")):
                self.states.append(s)
                self.registry.append({"entity_id": s["entity_id"], "platform": "mqtt", "device_id": name,
                                      "original_name": "Valve position" if s["entity_id"] == pos else None})
        self.states.extend(state(t, v, device_class="temperature", unit_of_measurement="°C")
                           for t, v in zip((T1, T2, T3), [18, 19, 23]))

    async def entity_registry(self):
        return self.registry

    async def device_registry(self):
        return [{"id": c.split(".")[1], "manufacturer": "Shelly", "model": "Thermostatic radiator valve",
                 "model_id": "SBTR-001AEU"} for c in (COUCH, FENSTER)]


async def start(tmp_path, monkeypatch):
    app = setup(tmp_path, monkeypatch)
    app.ha = ZigbeeHome()
    await app.build(False)
    return app


async def connect(app, **fields):
    async with TestClient(TestServer(make_app(app))) as client:
        room, = (await get(client, "settings"))["room_layout"]
        room.update(devices=[{"climate": COUCH, "lead": "ventil", "valve_pos": ""},
                             {"climate": FENSTER}], **fields)
        await save(client, room)
    return app.eng.found.rooms[0]


def test_zigbee_pair_device_lookup_save_reboot_and_pid(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        async with TestClient(TestServer(make_app(app))) as client:
            entities = {e["id"]: e for e in await get(client, "entities")}
            for c, pos in ((COUCH, VALVE1), (FENSTER, VALVE2)):
                assert entities[c]["platform"] == "mqtt" and entities[c]["valve_only"]
                assert entities[c]["valve_suggestion"] == pos
        room = await connect(app)
        assert not room.controller and room.climate == OLD
        assert room.managed and app.control.valves == {VALVE1: "Wohnzimmer", VALVE2: "Wohnzimmer"}
        assert not app.ha.calls
        await app.build(False)
        r, = app.eng.found.rooms
        assert app.eng.room_reading(r)[1] == pytest.approx(20)
        assert [d["valve_pos"] for d in r.devices] == [VALVE1, VALVE2]
        app.eng.control_now()
        app.eng.control_loop.rooms[OLD].update(desired=23, phase="Komfort")
        assert await main.valve_pid_step(app) == 2
        assert [p["target"]["entity_id"] for p in app.ha.calls] == [VALVE1, VALVE2]
        assert all(p["service"] == "set_value" and p["domain"] == "number" for p in app.ha.calls)
        values = [p["service_data"]["value"] for p in app.ha.calls]
        assert 0 < values[0] == values[1] <= 100
        assert await main.valve_pid_step(app) == 0  # warte auf beide Bestätigungen
        assert len(app.eng.valve_pid.as_dict()["rooms"][OLD]["valves"]) == 2
        async with TestClient(TestServer(make_app(app))) as client:
            live, = (await get(client, "heat"))["rooms"]
            assert [d["valve_pos"] for d in live["devices"]] == [VALVE1, VALVE2]
        with pytest.raises(PermissionError):
            await app.control.apply(OLD, 21, "Test")
    asyncio.run(scenario())


def test_each_valve_checks_and_holds_independently(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        await connect(app)
        loop, vp = app.eng.control_loop, app.eng.valve_pid
        loop.rooms[OLD] = {"desired": 23, "phase": "Komfort"}
        t = 1796000000
        assert await main.valve_pid_step(app, t) == 2
        want = app.ha.calls[0]["service_data"]["value"]
        app.eng.states[VALVE1]["state"] = str(want)
        await main.valve_pid_step(app, t + 70)
        valves = vp.state["rooms"][OLD]["valves"]
        assert not valves[VALVE1].get("check") and valves[VALVE2]["check"]
        app.eng.states[VALVE2]["state"] = str(want)
        await main.valve_pid_step(app, t + 110)
        app.eng.states[VALVE1]["state"] = str(want - 20)
        loop.rooms[OLD]["desired"] = 10
        assert await main.valve_pid_step(app, t + 400) == 1
        assert valves[VALVE1]["hold_until"] == t + 400 + HAND_HOLD_S
        assert app.ha.calls[-1]["target"]["entity_id"] == VALVE2
        assert app.ha.calls[-1]["service_data"]["value"] == 0
        room_modes.take(app, "schedule", {"room": OLD})
        assert "hold_until" not in valves[VALVE1]
    asyncio.run(scenario())


def test_offline_primary_other_valve_still_runs_then_removed(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        r = await connect(app)
        app.eng.on_state(COUCH, None)
        app.eng.on_state(VALVE1, None)
        assert app.eng.room_reading(r)[1] == 20.1
        app.eng.control_loop.rooms[OLD] = {"desired": 23}
        assert await main.valve_pid_step(app) == 1
        assert app.ha.calls[0]["target"]["entity_id"] == VALVE2
        old = app.eng.valve_pid
        room, = deepcopy(app.cfg.fixed_rooms)
        room["devices"] = room["devices"][:1]
        assert not await app.apply_settings({"fixed_rooms": [room]})
        assert old.stopped and list(app.control.valves) == [VALVE1]
        with pytest.raises(PermissionError):
            await app.control.set_valve(VALVE2, 42, "Test")
    asyncio.run(scenario())


def test_explicit_wall_controller_only_and_ambiguous_or_mismatched_valve(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        await connect(app)
        room, = deepcopy(app.cfg.fixed_rooms)
        room["devices"][1]["controller"] = True
        assert not await app.apply_settings({"fixed_rooms": [room]})
        assert list(app.control.valves) == [VALVE2]
        room["devices"][1]["valve_pos"] = "number.shelly_trv_wohnzimmer_fenster_temperature"
        assert await app.apply_settings({"fixed_rooms": [room]})
        room["devices"][1]["valve_pos"] = VALVE1
        assert await app.apply_settings({"fixed_rooms": [room]})
        room["devices"][0]["valve_pos"] = VALVE2
        assert "anderen Gerät" in str(await app.apply_settings({"fixed_rooms": [room]}))
        assert not app.ha.calls
    asyncio.run(scenario())


def test_only_one_clear_valve_position_on_same_device_is_suggested():
    extra = "number.couch_ventilstellung"
    reg = [{"entity_id": COUCH, "device_id": "a", "platform": "mqtt"},
           {"entity_id": VALVE1, "device_id": "a"}, {"entity_id": extra, "device_id": "a"},
           {"entity_id": VALVE2, "device_id": "b", "original_name": "Valve position"}]
    idx = Registry.of(reg).lookup()
    states = {c: state(c, 0, unit_of_measurement="%") for c in (VALVE1, VALVE2, extra)}
    assert valve_device.info(COUCH, idx, states)["valve_ambiguous"]
    with pytest.raises(ValueError, match="mehrere"):
        valve_device.resolve({"climate": COUCH, "lead": "ventil"}, idx, states)
    assert valve_device.resolve({"climate": COUCH, "lead": "ventil", "valve_pos": extra}, idx, states)["valve_pos"] == extra
    idx.entity[extra]["disabled_by"] = "user"
    assert valve_device.info(COUCH, idx, states)["valve_suggestion"] == VALVE1
    for attrs in [{"unit_of_measurement": "°C"}, {"unit_of_measurement": "%", "min": 5}, {}]:
        states[VALVE1] = state(VALVE1, 0, **attrs)
        assert not valve_device.info(COUCH, idx, states)["valve_suggestion"]


@pytest.mark.parametrize("mode,selected,expected", [("avg", None, 20), ("max", None, 23), ("min", None, 18),
                                                   ("sensor", T2, 19), ("sensor", COUCH, 19.9)])
def test_room_temperature_selection_in_live_pid_and_history(tmp_path, monkeypatch, mode, selected, expected):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        room = await connect(app, sensors=TEMPS, temperature_mode=mode, temperature_sensor=selected)
        await app.build(False)
        eng = app.eng
        r, = eng.found.rooms
        assert r.room_id == room.room_id and r.temperature_mode == mode and r.temperature_sensor == selected
        assert eng.room_reading(r)[1] == pytest.approx(expected)
        assert eng.snapshot()[1][0][1] == pytest.approx(expected)
        reader = backfill._RoomReader()
        reader.states = eng.states
        assert reader.room_reading(r)[1] == pytest.approx(expected)
        used = []
        monkeypatch.setattr("heatpilot.valve_pid.step", lambda st, sp, temp, *args, **kw: used.append(temp) or 40)
        eng.control_loop.rooms[OLD] = {"desired": 22.5}
        assert await main.valve_pid_step(app) == 2 and used == [expected]
        assert not eng.valve_pid.state["rooms"][OLD].get("hold_until")
        if selected:
            eng.on_state(selected, None)
            assert eng.room_reading(r)[1] == (20.5 if selected == T2 else 20.0)
            assert r.temperature_sensor == selected
        else:
            eng.on_state(T1, state(T1, "unavailable"))
            assert eng.room_reading(r)[1] == {"min": 19, "avg": 21, "max": 23}[mode]
        if selected != COUCH:
            stats = {t: [{"start": r.since + 3600, "mean": v}] for t, v in zip((T1, T2, T3), [18, 19, 23])}
            src = room_alias.sources(eng.store, eng.found)
            (_, sensor, _), = backfill._combine_temperatures(stats, [r], src)
            assert stats[sensor][0]["mean"] == expected
    asyncio.run(scenario())


def test_no_foreign_sensor_or_invalid_temperature_mode():
    for field in ({"temperature_mode": "other"}, {"temperature_mode": "sensor", "temperature_sensor": T1}):
        assert config.validate({"fixed_rooms": [{"name": "Bad", **field}]})[1]


def test_temperature_change_preserves_valve_state_and_uses_valid_thermostats(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        await connect(app, sensors=TEMPS)
        eng = app.eng
        eng.control_loop.rooms[OLD] = {"desired": 23}
        assert await main.valve_pid_step(app) == 2
        before = deepcopy(eng.valve_pid.state["rooms"][OLD])
        cfg, = deepcopy(app.cfg.fixed_rooms)
        for mode, value in [("min", 19.9), ("max", 20.1), ("avg", 20)]:
            cfg["temperature_mode"] = mode
            assert not await app.apply_settings({"fixed_rooms": [cfg]})
            assert app.cfg.fixed_rooms[0]["valve_since"] == cfg["valve_since"]
            assert app.eng.valve_pid.state["rooms"][OLD] == before
            r, = app.eng.found.rooms
            for t in (T1, T2, T3):
                app.eng.on_state(t, state(t, "unknown"))
            assert app.eng.room_reading(r)[1] == pytest.approx(value)
        assert len(app.ha.calls) == 2
    asyncio.run(scenario())


def test_existing_thermostat_needs_opt_in_and_fixed_source_uses_backup(tmp_path, monkeypatch):
    from heatpilot import card_bridge

    async def scenario():
        app = setup(tmp_path, monkeypatch, {"fixed_rooms": [{"name": "Wohnzimmer", "managed": True,
                    "devices": [{"climate": COUCH}], "sensors": TEMPS}]})
        app.ha = ZigbeeHome()
        await app.build(False)
        cfg, = deepcopy(app.cfg.fixed_rooms)
        cfg.update(comfort=21, temperature_mode="sensor", temperature_sensor=T2)
        assert not await app.apply_settings({"fixed_rooms": [cfg]})
        assert not app.control.valves and not app.ha.calls
        app.eng.on_state(T2, None)
        app.eng.on_state(COUCH, state(COUCH, "unavailable", current_temperature=23))
        (_, value, attrs), = card_bridge.rooms(app.eng, app.control)
        assert value == 20.5 and attrs["temperature_sensor"] == T2 and attrs["temperature_fallback"]
        app.eng.on_state(T1, None)
        app.eng.on_state(T3, None)
        (_, value, attrs), = card_bridge.rooms(app.eng, app.control)
        assert value == "unknown" and attrs["temperature_sensor"] == T2
        async with TestClient(TestServer(make_app(app))) as client:
            info, = (await get(client, "heat"))["rooms"]
            assert info["temp"] is None
        cfg["devices"][0]["lead"] = "ventil"
        assert not await app.apply_settings({"fixed_rooms": [cfg]})
        assert list(app.control.valves) == [VALVE1]
    asyncio.run(scenario())


def test_editor_offers_temperature_options_and_fills_each_position(tmp_path):
    from test_ui_v361 import script, source
    from test_ui_v43 import run_js

    js = script()
    names = ("ROOM_SEL", "sibling", "addDevice", "fixedInput", "temperatureHint", "temperatureField", "adoptValve")
    result = run_js(tmp_path, """
const r = {devices: [], sensors: [{kind:"temperature", entity:"sensor.tisch"}, {kind:"co2", entity:"sensor.luft"}]};
const SET = {layout: [r]}, roomChanged = () => {}, ENT = ["a","b"].map((id) =>
  ({id: "climate." + id, platform:"mqtt", valve_only:true, valve_suggestion:"number." + id + "_valve_position"}));
ROOM_SEL = "0";
for (const e of ENT) { $("fr-climate").value = e.id; addDevice("climate"); }
delete r.devices[1].valve_pos; adoptValve(1);
const choose = (value) => fixedInput({id:"fr-temperature", value, dataset:{}, matches:()=>false});
choose("sensor.tisch");
const single = temperatureField(r);
choose("min");
out({r, single, min:temperatureField(r)});
""", extra="\n".join(source(js, name) for name in names) + "\n")
    for option in ("avg", "min", "max", "sensor.tisch", "climate.a", "climate.b"):
        assert f'value="{option}"' in result["single"]
    assert 'value="sensor.tisch" selected' in result["single"] and "sensor.luft" not in result["single"]
    assert 'value="min" selected' in result["min"] and "temperature_sensor" not in result["r"]
    assert [d["valve_pos"] for d in result["r"]["devices"]] == ["number.a_valve_position", "number.b_valve_position"]
    assert all(not d["controller"] and d["lead"] == "ventil" for d in result["r"]["devices"])
