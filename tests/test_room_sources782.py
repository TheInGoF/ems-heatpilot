"""0.78.2 – Raumtemperatur aus ausgewählten Fühlern, Türkontakte und Schließen über Soll."""

import asyncio
from copy import deepcopy

import pytest
from aiohttp.test_utils import TestClient, TestServer

from heatpilot import backfill, boiler_flow, card_bridge, config, fixed_rooms, main, room_alias, valve_pid
from heatpilot.web import make_app
from test_fixed_rooms78 import OLD, get, state
from test_valve_device781 import COUCH, FENSTER, T1, T2, T3, TEMPS, VALVE1, VALVE2, connect, start

NOW = 1796000000
DOOR, WINDOW = "binary_sensor.balkontuer", "binary_sensor.fenster"
CONTACTS = [{"kind": "door", "entity": DOOR}, {"kind": "window", "entity": WINDOW}]


@pytest.mark.parametrize("mode,expected", [("avg", 59 / 3), ("min", 19), ("max", 20.1)])
def test_mixed_selection_live_replay_pid_restart_and_room_fallback(tmp_path, monkeypatch, mode, expected):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        selected = [T2, COUCH, FENSTER]
        await connect(app, sensors=TEMPS, temperature_mode=mode, temperature_sources=selected)
        await app.build(False)
        eng = app.eng
        room, = eng.found.rooms
        assert room.temperature_sources == selected
        assert eng.room_reading(room)[1] == pytest.approx(expected)
        assert eng.snapshot()[1][0][1] == pytest.approx(expected)
        reader = backfill._RoomReader()
        reader.states = eng.states
        assert reader.room_reading(room)[1] == pytest.approx(expected)
        assert room_alias.temperature_stats(room) == [T2]  # keine erfundenen Statistikwerte der TRV
        seen = []
        monkeypatch.setattr(valve_pid, "step", lambda st, sp, temp, *args, **kw: seen.append(temp) or 40)
        eng.control_loop.rooms[OLD] = {"desired": 22.5}
        assert await main.valve_pid_step(app, NOW) == 2 and seen == [pytest.approx(expected)]
        eng.on_state(COUCH, state(COUCH, "unavailable", current_temperature=33))
        eng.on_state(FENSTER, state(FENSTER, "heat", current_temperature=88))
        assert eng.room_reading(room)[1] == 19
        eng.on_state(T2, None)
        # Ab 0.78.6 erst bei Ausfall der gesamten Auswahl die übrigen Raumfühler verwenden.
        backup = {"avg": 20.5, "min": 18, "max": 23}[mode]
        assert eng.room_reading(room)[1] == backup
        (_, value, attrs), = card_bridge.rooms(eng, app.control)
        assert value == backup and attrs["temperature_sources"] == selected
        assert attrs["temperature_fallback"] and attrs["temperature_used"] == [T1, T3]
        eng.on_state(T1, None)
        eng.on_state(T3, None)
        assert eng.room_reading(room)[1] is None
        (_, value, attrs), = card_bridge.rooms(eng, app.control)
        assert value == "unknown" and attrs["temperature_sources"] == selected
        assert await main.valve_pid_step(app, NOW + 30) == 0 and len(seen) == 1
    asyncio.run(scenario())


def test_independent_rooms_and_switch_to_auto_without_resetting_valve(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        await connect(app, sensors=TEMPS, temperature_sources=[COUCH, FENSTER])
        living, = deepcopy(app.cfg.fixed_rooms)
        hall = {"name": "Flur", "sensors": TEMPS, "temperature_sources": [T1, T2], "temperature_mode": "max"}
        assert not await app.apply_settings({"fixed_rooms": [living, hall]})
        assert [app.eng.room_reading(r)[1] for r in app.eng.found.rooms] == [20, 19]
        living, hall = deepcopy(app.cfg.fixed_rooms)
        living["temperature_sources"] = [T1, COUCH]
        assert not await app.apply_settings({"fixed_rooms": [living, hall]})
        assert [app.eng.room_reading(r)[1] for r in app.eng.found.rooms] == [18.95, 19]
        del living["temperature_sources"]
        assert not await app.apply_settings({"fixed_rooms": [living, hall]})
        assert app.cfg.fixed_rooms[0]["valve_since"] == living["valve_since"]
        assert [app.eng.room_reading(r)[1] for r in app.eng.found.rooms] == [20, 19]
        assert not app.ha.calls
    asyncio.run(scenario())


@pytest.mark.parametrize("sources", [[], T2, [T2, T2], [DOOR], ["sensor.fremd"], ["climate.fremd"], [None]])
def test_invalid_sources(sources):
    room = {"name": "Bad", "sensors": TEMPS + CONTACTS, "temperature_sources": sources}
    assert config.validate({"fixed_rooms": [room]})[1]


def test_door_window_and_missing_contact_in_room_entities_and_card(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        app.ha.states.extend([state(DOOR, "on", device_class="door"), state(WINDOW, "off", device_class="opening")])
        await app.build(False)
        room = await connect(app, sensors=CONTACTS)
        async with TestClient(TestServer(make_app(app))) as client:
            entities = {e["id"]: e for e in await get(client, "entities")}
            assert "door" in entities[DOOR]["sensor_kinds"] and "window" in entities[WINDOW]["sensor_kinds"]
            await get(client, "entity_map")
            live, = (await get(client, "heat"))["rooms"]
            assert [(s["kind"], s["value"]) for s in live["sensors"]] == [("door", "on"), ("window", "off")]
        app.eng.on_state(DOOR, state(DOOR, "unavailable"))
        app.eng.on_state(WINDOW, state(WINDOW, "on"))
        (_, _, card), = card_bridge.rooms(app.eng, app.control)
        assert card["sensors"] == app.eng.room_sensors(room)
        assert [s["value"] for s in card["sensors"]] == [None, "on"]
        assert not app.ha.calls and app.eng.room_reading(room)[1] == 20
        assert not fixed_rooms.sensor_kinds(DOOR, {"device_class": "motion"})
    asyncio.run(scenario())


def test_controller_setpoint_matches_summary_heat_card_boiler_and_valve_targets(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        room = await connect(app, sensors=TEMPS, temperature_sources=[T2])
        eng = app.eng
        eng.states[T2]["state"] = "21.8"
        eng.states[VALVE1]["state"], eng.states[VALVE2]["state"] = "60", "62"
        eng.on_state(COUCH, state(COUCH, "heat", current_temperature=19.9, temperature=21))
        eng.control_now()
        eng.control_loop.rooms[OLD].update(desired=22.5, phase="komfort")
        assert eng.room_reading(room)[1:4] == (21.8, 22.5, 61)
        assert eng.summary()["rooms"][0]["target"] == 22.5
        (_, _, attrs), = card_bridge.rooms(eng, app.control)
        assert attrs["target"] == 22.5
        async with TestClient(TestServer(make_app(app))) as client:
            live, = (await get(client, "heat"))["rooms"]
            assert live["target"] == 22.5 and live["devices"][0]["target"] == 21
            eng.on_state(COUCH, state(COUCH, "off", temperature=4))
            assert eng.setpoint_demand() is True
            eng.control_loop.rooms[OLD]["desired"] = 21
            assert eng.setpoint_demand() is False
            assert boiler_flow._open(eng, boiler_flow._readings(eng)) == []
            assert await main.valve_pid_step(app, NOW) == 2
            summary = await get(client, "summary")
            assert summary["rooms"][0]["target"] == 21 and summary["rooms"][0]["valve"] == 61
            pid = summary["valve_pid"][OLD]
            assert pid["want"] == 0 and pid["current"] == 61
            assert all(v["pending"] == 0 for v in pid["valves"].values())
    asyncio.run(scenario())


@pytest.mark.parametrize("before", [0, 8, 61])
def test_over_target_cancels_pending_opening_once_even_with_lag(tmp_path, monkeypatch, before):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        await connect(app, sensors=TEMPS, temperature_sources=[T1])
        eng = app.eng
        for eid in (VALVE1, VALVE2):
            eng.states[eid]["state"] = str(before)
        eng.control_loop.rooms[OLD] = {"desired": 22.5}
        assert await main.valve_pid_step(app, NOW) == 2
        eng.states[T1]["state"] = "21.8"
        eng.control_loop.rooms[OLD]["desired"] = 21
        assert await main.valve_pid_step(app, NOW + 30) == 2
        assert [(p["target"]["entity_id"], p["service_data"]["value"]) for p in app.ha.calls[2:]] == [
            (VALVE1, 0), (VALVE2, 0)]
        assert await main.valve_pid_step(app, NOW + 60) == 0
        for eid in (VALVE1, VALVE2):
            eng.states[eid]["state"] = "0"
        assert await main.valve_pid_step(app, NOW + 100) == 0
        assert all(v["pending"] is None for v in eng.valve_pid.as_dict()["rooms"][OLD]["valves"].values())
    asyncio.run(scenario())


def test_close_threshold_small_openings_and_hand_hold():
    assert valve_pid.step({"v": 2, "i": 40}, 21, 21.2, None, None, None, NOW) == 0
    assert valve_pid.decide(0, 8, NOW, NOW - 30).write
    assert not valve_pid.decide(0, 8, NOW, NOW - 30, hold_until=NOW + 60).write
    assert not valve_pid.decide(0, 2, NOW, NOW - 30, last_value=0).write


def test_room_editor_checks_sources_and_offers_separate_contact_fields(tmp_path):
    from test_ui_v361 import script, source
    from test_ui_v43 import run_js

    js = script()
    names = ("ROOM_SEL", "temperatureHint", "temperatureSources", "fixedInput", "contactFields",
             "SENSOR_LABELS", "sensorValue", "sensorList", "isTemp", "deviceOptions", "addDevice", "removeDevice")
    result = run_js(tmp_path, """
const r = {devices: [{climate:"climate.trv"}], sensors:[{kind:"temperature", entity:"sensor.tisch"}]};
const SET = {layout:[r]}, ENT = [
  {id:"climate.trv", name:"Shelly", state:"off", current_temperature:19.9},
  {id:"sensor.tisch", name:"Tisch", state:"22", sensor_kinds:["temperature"]},
  {id:"binary_sensor.f", name:"Fenster", device_class:"window", sensor_kinds:["window","door"]},
  {id:"binary_sensor.t", name:"Tür", device_class:"door", sensor_kinds:["window","door"]}];
const roomChanged = () => {};
ROOM_SEL = "0";
const auto = temperatureSources(r), fields = contactFields();
$("fr-sources").querySelectorAll = () => [{dataset:{source:"climate.trv"}}];
fixedInput({dataset:{source:"climate.trv"},matches:()=>false});
const picked = temperatureSources(r);
$("fr-door").value = "binary_sensor.t"; addDevice("door");
$("fr-window").value = "binary_sensor.f"; addDevice("window");
const values = sensorList({sensors:[{kind:"door",value:"on"},{kind:"window",value:"off"}]});
removeDevice("sensors", 0);
out({auto,picked,fields,values,r});
""", extra="\n".join(source(js, name) for name in names) + "\n")
    assert 'data-source="sensor.tisch" checked' in result["auto"]
    assert 'data-source="climate.trv" checked' in result["picked"]
    assert 'data-source="sensor.tisch" checked' not in result["picked"]
    assert "19,9 °C" in result["picked"] and result["r"]["temperature_sources"] == ["climate.trv"]
    assert 'id="fr-door"' in result["fields"] and 'id="fr-window"' in result["fields"]
    assert [s["kind"] for s in result["r"]["sensors"]] == ["door", "window"]
    assert "Türkontakt · offen" in result["values"] and "Fensterkontakt · geschlossen" in result["values"]
