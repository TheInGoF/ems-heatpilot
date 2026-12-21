"""Lüftungspause und Batterien mit simulierten Zuständen und Diensten von Home Assistant."""

import asyncio
from copy import deepcopy

import pytest
from aiohttp.test_utils import TestClient, TestServer

from heatpilot import backfill, batteries, boiler_flow, card_bridge, fixed_rooms, main, room_contacts, room_modes
from heatpilot.web import make_app
from test_fixed_rooms78 import OLD, get, save, state
from test_room_sources782 import CONTACTS, DOOR, NOW, WINDOW
from test_valve_device781 import COUCH, FENSTER, VALVE1, VALVE2, connect, start

BAT = COUCH.replace("climate.", "sensor.") + "_battery"
WARN = "binary_sensor.tuer_batterie"
LEVEL = "sensor.frei_umbenannt"


async def home(tmp_path, monkeypatch):
    app = await start(tmp_path, monkeypatch)
    app.ha.states.extend([state(DOOR, "off", device_class="door", friendly_name="Balkontür"),
                          state(WINDOW, "off", device_class="window")])
    await app.build(False)
    return app


async def tick(app, offset):
    await room_contacts.step(app, NOW + offset)
    return await main.valve_pid_step(app, NOW + offset)


def temperatures(app):
    return [(p["target"]["entity_id"], p["service_data"]["temperature"])
            for p in app.ha.calls if p["service"] == "set_temperature"]


def test_two_valves_stop_together_wait_for_both_contacts_and_resume(tmp_path, monkeypatch):
    async def scenario():
        app = await home(tmp_path, monkeypatch)
        room = await connect(app, sensors=CONTACTS, pause_on_open=True)
        assert room.pause_on_open
        eng, loop = app.eng, app.eng.control_loop
        eng.control_now(NOW)
        room_modes.take(app, "temp", {"room": OLD, "temp": 23}, NOW)
        assert await tick(app, 0) == 2
        eng.states[DOOR]["state"] = "on"
        assert await tick(app, 30) == 2  # Öffnungsbefehle noch nicht bestätigt
        closes = app.ha.calls[-2:]
        assert {p["target"]["entity_id"] for p in closes} == {VALVE1, VALVE2}
        assert all(p["service_data"]["value"] == 0 for p in closes)
        assert eng.room_reading(room)[2] == 7
        assert eng.setpoint_demand() is False
        assert not boiler_flow._open(eng, {OLD: (OLD, 20, 7, 61, None)})
        history = backfill._RoomReader()
        history.states = eng.states
        assert history.room_reading(room)[1:3] == (20, None)
        assert loop.rooms[OLD]["desired"] == 7 and loop.rooms[OLD]["normal_desired"] == 23
        assert loop.state[OLD]["own"]["sp"] == 23
        eng.states[WINDOW]["state"] = "on"
        assert not await tick(app, 60)
        eng.states[DOOR]["state"] = "off"
        assert not await tick(app, 90)
        eng.on_state(WINDOW, None)
        assert not await tick(app, 120)
        assert room_contacts.paused(eng, room)
        async with TestClient(TestServer(make_app(app))) as client:
            live, = (await get(client, "heat"))["rooms"]
            assert live["contact_paused"] and live["target"] == 7
            assert len(live["batteries"]) == 2
        (_, _, attrs), = card_bridge.rooms(eng, app.control)
        assert attrs["contact_paused"] and attrs["paused"]
        eng.on_state(WINDOW, state(WINDOW, "off", device_class="window"))
        assert await tick(app, 150) == 2
        assert loop.rooms[OLD]["desired"] == 23
        assert all(p["service_data"]["value"] > 0 for p in app.ha.calls[-2:])
        assert len(app.ha.calls) == 6 and all(p["domain"] == "number" for p in app.ha.calls)
    asyncio.run(scenario())


def test_fast_close_with_delayed_valve_and_boost_ending_while_open(tmp_path, monkeypatch):
    async def scenario():
        app = await home(tmp_path, monkeypatch)
        await connect(app, sensors=CONTACTS, pause_on_open=True)
        eng = app.eng
        eng.control_now(NOW)
        room_modes.take(app, "boost", {"room": OLD, "temp": 24, "minutes": 5}, NOW)
        for pos in (VALVE1, VALVE2):
            eng.states[pos]["state"] = "50"
        eng.states[DOOR]["state"] = "on"
        assert await tick(app, 0) == 2
        eng.states[DOOR]["state"] = "off"
        assert await tick(app, 30) == 2  # trotz ausstehender Schließbestätigung
        assert all(p["service_data"]["value"] > 0 for p in app.ha.calls[-2:])
        assert eng.control_loop.rooms[OLD]["desired"] == 24
        eng.states[DOOR]["state"] = "on"
        assert await tick(app, 60) == 2
        eng.states[DOOR]["state"] = "off"
        await tick(app, 360)
        info = eng.control_loop.rooms[OLD]
        assert not info["own"] and info["desired"] == eng.control_loop.state[OLD]["plan_sp"]
    asyncio.run(scenario())


def test_open_no_temperature_no_blind_opening_frost_and_global_pause(tmp_path, monkeypatch):
    async def scenario():
        app = await home(tmp_path, monkeypatch)
        room = await connect(app, sensors=CONTACTS, pause_on_open=True)
        eng, loop = app.eng, app.eng.control_loop
        eng.on_state(COUCH, None)
        eng.on_state(FENSTER, None)
        eng.states[DOOR]["state"] = "on"
        for pos in (VALVE1, VALVE2):
            eng.states[pos]["state"] = "55"
        loop.pause_until = 9999999999
        assert not await tick(app, 0) and not app.ha.calls
        assert not boiler_flow._open(eng, {OLD: (OLD, None, 7, 55, None)})
        loop.pause_until = None
        assert await tick(app, 30) == 2
        for pos in (VALVE1, VALVE2):
            eng.states[pos]["state"] = "0"
        assert not await tick(app, 120)
        assert not await tick(app, 4000)
        assert all(p["service_data"]["value"] == 0 for p in app.ha.calls)
        eng.on_state(COUCH, state(COUCH, "off", current_temperature=5))
        assert await tick(app, 4030) == 2
        assert eng.room_reading(room)[2] == 7
        assert all(p["service_data"]["value"] > 0 for p in app.ha.calls[-2:])
    asyncio.run(scenario())


def test_per_room_temperature_control_restart_unknown_and_disable(tmp_path, monkeypatch):
    async def scenario():
        app = await home(tmp_path, monkeypatch)
        app.ha.states.append(state("climate.office", "heat", current_temperature=19, temperature=21))
        await app.build(False)
        async with TestClient(TestServer(make_app(app))) as client:
            living, = (await get(client, "settings"))["room_layout"]
            living.update(pause_on_open=True, sensors=CONTACTS)
            await save(client, living, {"name": "Büro", "devices": [{"climate": "climate.office"}],
                                        "managed": True, "sensors": CONTACTS})
        eng = app.eng
        eng.control_now(NOW)
        await eng.control_loop.apply()
        app.ha.calls.clear()
        room_modes.take(app, "temp", {"room": OLD, "temp": 23}, NOW)
        eng.states[WINDOW]["state"] = "on"
        await room_contacts.step(app, NOW + 30)
        assert temperatures(app) == [(OLD, 7)]
        await room_contacts.step(app, NOW + 60)
        assert temperatures(app) == [(OLD, 7)]
        eng.states[WINDOW]["state"] = "unavailable"
        await app.build(False)
        await room_contacts.step(app, NOW + 90)
        assert room_contacts.paused(app.eng, app.eng.found.room_of(OLD))
        app.eng.states[WINDOW]["state"] = "off"
        await room_contacts.step(app, NOW + 120)
        assert temperatures(app)[-1] == (OLD, 23)
        app.eng.states[DOOR]["state"] = "on"
        await room_contacts.step(app, NOW + 150)
        assert temperatures(app)[-1] == (OLD, 7)
        rooms = deepcopy(app.cfg.fixed_rooms)
        rooms[0]["pause_on_open"] = False
        assert not await app.apply_settings({"fixed_rooms": rooms})
        await room_contacts.step(app, NOW + 180)
        assert temperatures(app)[-1] == (OLD, 23)
        assert all(p["target"]["entity_id"] == OLD for p in app.ha.calls)
    asyncio.run(scenario())


def test_contact_defaults_and_validation(tmp_path, monkeypatch):
    with pytest.raises(ValueError, match="Lüftungspause"):
        fixed_rooms.clean([{"name": "Bad", "pause_on_open": "true"}])

    async def scenario():
        app = await home(tmp_path, monkeypatch)
        room = await connect(app, sensors=CONTACTS)
        app.eng.states[DOOR]["state"] = "on"
        assert not room_contacts.paused(app.eng, room)
        room.pause_on_open, room.managed = True, False
        assert not room_contacts.paused(app.eng, room)
        room.managed = True
        app.eng.cfg.control_mode = "observe"
        assert not room_contacts.paused(app.eng, room)
    asyncio.run(scenario())


def test_device_batteries_warning_recovery_persistence_and_removal(tmp_path, monkeypatch):
    async def scenario():
        app = await home(tmp_path, monkeypatch)
        for eid, did in [(WARN, "door"), (DOOR, "door"), (LEVEL, "door"), ("sensor.unrelated", "other")]:
            app.ha.registry.append({"entity_id": eid, "platform": "mqtt", "device_id": did})
        app.ha.states.extend([state(WARN, "off", device_class="battery"),
                              state(LEVEL, "73", unit_of_measurement="%", device_class="battery"),
                              state("sensor.unrelated", "1", device_class="battery")])
        await app.build(False)
        await connect(app, sensors=CONTACTS)
        assert not await app.apply_settings({"notify_targets": ["notify.mobile_app_fake"]})
        eng, n = app.eng, app.eng.notifier
        assert len(eng.batteries) == 3 and not n.queue
        eng.states[WARN]["state"] = "on"
        eng.states[LEVEL]["state"] = "17"
        eng.states[BAT]["state"] = "20"
        await batteries.step(app, NOW)
        await batteries.step(app, NOW + 30)
        assert len(n.queue) == 2 and len(n.open_keys(batteries.PREFIX)) == 2
        assert any("Balkontür" in text and "17 %" in text and "Wohnzimmer" in text for _, text in n.queue)
        assert any("20 %" in text and "wechseln" in text for _, text in n.queue)
        n.quiet = lambda: False
        assert await n.flush() == 2
        assert all(p["domain"] == "notify" and p["service"] == "mobile_app_fake" for p in app.ha.calls)
        eng.states[BAT]["state"] = "unavailable"
        eng.states[LEVEL]["state"] = "24"
        eng.states[WARN]["state"] = "off"
        await app.build(False)
        eng, n = app.eng, app.eng.notifier
        assert len(n.open_keys(batteries.PREFIX)) == 2 and not n.queue
        assert sum(b["low"] for b in eng.batteries) == 2
        eng.states[LEVEL]["state"] = "26"
        eng.states[BAT]["state"] = "98"
        await batteries.step(app, NOW + 120)
        assert not n.open_keys(batteries.PREFIX) and len(n.queue) == 2
        assert all("wieder in Ordnung" in text for _, text in n.queue)
        await batteries.step(app, NOW + 150)
        assert len(n.queue) == 2
        eng.states[WARN]["state"] = "on"
        await batteries.step(app, NOW + 180)
        assert len(n.open_keys(batteries.PREFIX)) == 1
        async with TestClient(TestServer(make_app(app))) as client:
            rows = (await get(client, "settings"))["batteries"]
            assert rows[0]["name"] == "Balkontür" and rows[0]["low"]
        living, = deepcopy(app.cfg.fixed_rooms)
        living["sensors"] = []
        assert not await app.apply_settings({"fixed_rooms": [living]})
        assert not app.eng.notifier.open_keys(batteries.PREFIX)
    asyncio.run(scenario())


def test_no_false_battery_warnings_for_voltage_valve_charging_or_unknown():
    states = [state("sensor.battery", 3, device_class="battery", unit_of_measurement="V"),
              state(VALVE1, 0, unit_of_measurement="%"), state("sensor.humidity", 15, unit_of_measurement="%"),
              state("binary_sensor.charging", "on", device_class="battery_charging"),
              state(BAT, "unknown", device_class="battery"), state("sensor.broken", 999, device_class="battery"),
              state(WINDOW, "unavailable", battery_level=0), state(OLD, "heat", battery=True)]
    data = {s["entity_id"]: s for s in states}
    assert batteries._read(data, data) == (True, None, None)
    data[WINDOW] = state(WINDOW, "off", battery_level=15, battery_low=True)
    assert batteries._read(data, data) == (True, 15, True)


def test_scheduled_temperature_write_superseded_by_open_contact_and_retry(tmp_path, monkeypatch):
    async def scenario():
        app = await home(tmp_path, monkeypatch)
        async with TestClient(TestServer(make_app(app))) as client:
            living, = (await get(client, "settings"))["room_layout"]
            living.update(pause_on_open=True, sensors=CONTACTS)
            await save(client, living)
        eng, loop = app.eng, app.eng.control_loop
        eng.control_now(NOW)
        assert loop.pending
        eng.states[WINDOW]["state"] = "on"
        await loop.apply()  # neuer Zustand zwischen Planung und tatsächlichem Schreiben
        assert not app.ha.calls
        write = app.control.apply

        async def offline(*args):
            raise RuntimeError("Gerät nicht erreichbar")

        monkeypatch.setattr(app.control, "apply", offline)
        await room_contacts.step(app, NOW + 30)
        st = loop.state[OLD]
        assert st["contact_write"] and st["retry_at"] > NOW + 30
        monkeypatch.setattr(app.control, "apply", write)
        await room_contacts.step(app, NOW + 60)
        assert not app.ha.calls
        await room_contacts.step(app, st["retry_at"])
        assert temperatures(app) == [(OLD, 7)]
        eng.states[OLD]["attributes"]["temperature"] = 7
        room_modes.take(app, "temp", {"room": OLD, "temp": 21}, NOW + 600)
        eng.control_now(NOW + 600)
        await loop.apply()
        assert temperatures(app) == [(OLD, 7)]
        assert loop.rooms[OLD]["normal_desired"] == 21
        eng.states[WINDOW]["state"] = "off"
        await room_contacts.step(app, NOW + 630)
        assert temperatures(app) == [(OLD, 7), (OLD, 21)]
    asyncio.run(scenario())


def test_sensor_only_room_critical_before_phone_selected_removed_overnight(tmp_path, monkeypatch):
    async def scenario():
        app = await home(tmp_path, monkeypatch)
        app.eng.states[WINDOW]["attributes"]["battery_low"] = True
        async with TestClient(TestServer(make_app(app))) as client:
            living, = (await get(client, "settings"))["room_layout"]
            await save(client, living, {"name": "Flur", "sensors": CONTACTS})
        eng = app.eng
        assert not eng.notifier.queue and len(eng.notifier.open_keys(batteries.PREFIX)) == 1
        assert eng.batteries[0]["room_names"] == ["Flur"]
        assert not await app.apply_settings({"notify_targets": ["notify.mobile_app_fake"]})
        n = app.eng.notifier
        assert len(n.queue) == 1 and "Flur" in n.queue[0][1]
        n.quiet = lambda: True
        assert await n.flush() == 0
        assert not await app.apply_settings({"fixed_rooms": [living]})
        assert not app.eng.notifier.queue and not app.eng.notifier.open_keys(batteries.PREFIX)
        assert not app.ha.calls
    asyncio.run(scenario())
