"""Einen Heizkörper hinzufügen, ohne die laufende Regelung anderer Räume auszusetzen."""

import asyncio
from copy import deepcopy
import time

import pytest
from aiohttp.test_utils import TestClient, TestServer

from heatpilot import boiler_flow, card_bridge, controlloop, main, room_contacts, room_modes
from heatpilot.web import make_app
from test_fixed_rooms78 import OLD, get, save, setup, state
from test_room_sources782 import DOOR
from test_valve_device781 import COUCH, FENSTER, VALVE1, VALVE2, ZigbeeHome

THIRD = "climate.shelly_trv_kueche"
VALVE3 = "number.shelly_trv_kueche_valve_position"


class ThreeValves(ZigbeeHome):
    """Alle drei lokalen Shelly-Climate stehen auf Aus / 4 °C. Nur die Öffnung wird geschrieben."""

    def __init__(self):
        super().__init__()
        device = THIRD.split(".")[1]
        for s in (state(THIRD, "off", temperature=4, current_temperature=19, hvac_modes=["off", "heat"]),
                  state(VALVE3, 0, min=0, max=100, step=1, unit_of_measurement="%", friendly_name="Valve position")):
            self.registry.append({"entity_id": s["entity_id"], "platform": "mqtt", "device_id": device,
                                  "original_name": "Valve position" if s["entity_id"] == VALVE3 else None})
            self.states.append(s)
        self.states.append(state(DOOR, "off", device_class="door"))

    async def device_registry(self):
        return await super().device_registry() + [{"id": THIRD.split(".")[1], "manufacturer": "Shelly",
                                                   "model": "Thermostatic radiator valve", "model_id": "SBTR-001AEU"}]


def radiator(name, entity, valve):
    return {"name": name, "managed": True, "comfort": 22,
            "devices": [{"climate": entity, "lead": "ventil", "valve_pos": valve}]}


async def running(tmp_path, monkeypatch):
    hall = radiator("Flur", FENSTER, VALVE2)
    hall.update(sensors=[{"entity": DOOR, "kind": "door"}], pause_on_open=True)
    layout = [radiator("Wohnzimmer", COUCH, VALVE1), hall]
    app = setup(tmp_path, monkeypatch, {"fixed_rooms": layout, "backfill_days": 0, "control_mode": "heatpilot"})
    app.ha = ThreeValves()
    await app.build(False)
    monkeypatch.setattr(type(app.cfg), "is_night_at", lambda *_: False)
    app.eng.control_now()
    return app, app.eng.found.rooms[1].climate


async def add(client, same_room=False, comfort=None):
    rooms = (await get(client, "settings"))["room_layout"]
    new = radiator("Küche", THIRD, VALVE3)
    if same_room:
        rooms[0]["devices"].extend(new["devices"])
    else:
        rooms.append(new)
    if comfort is not None:
        rooms[1]["comfort"] = comfort
    await save(client, *rooms)


@pytest.mark.parametrize("same_room", [True, False])
def test_add_valve_no_frost_gap_web_card_boiler_and_next_live_step(tmp_path, monkeypatch, same_room):
    async def scenario():
        app, hall = await running(tmp_path, monkeypatch)
        ts = int(time.time())
        old = app.eng
        old.valve_pid.plan(ts)
        pid = deepcopy(old.valve_pid.state["rooms"][hall]["pid"])
        assert old.control_loop.rooms[hall]["desired"] == 22
        async with TestClient(TestServer(make_app(app))) as client:
            await add(client, same_room)
            eng = app.eng
            assert not app.ha.calls and old.control_loop.stopped and old.valve_pid.stopped
            assert not eng.control_loop.pending and not eng.valve_pid.pending
            assert eng.valve_pid.state["rooms"][hall]["pid"] == pid
            live = (await get(client, "heat"))["rooms"]
            assert len(live) == (2 if same_room else 3)
            assert all(r["target"] == 22 and r["control"]["phase"] == "komfort" for r in live)
            assert all(d["mode"] == "off" and d["target"] == 4 for r in live for d in r["devices"])
            assert all(a["target"] == a["desired"] == 22 for _, _, a in card_bridge.rooms(eng, app.control))
            assert all(row[2] == 22 for row in boiler_flow._readings(eng).values())
        # Der nächste 30-s-Schritt muss die echte Öffnung stellen, obwohl noch kein Messtakt lief.
        assert await main.valve_pid_step(app, ts + 30) == 3
        assert {p["target"]["entity_id"] for p in app.ha.calls} == {VALVE1, VALVE2, VALVE3}
        assert all(p["domain"] == "number" and p["service_data"]["value"] > 0 for p in app.ha.calls)
        assert eng.valve_pid.calculations[hall]["setpoint"] == 22
        assert eng.valve_pid.state["rooms"][hall]["pid"]["ts"] == ts + 30
    asyncio.run(scenario())


@pytest.mark.parametrize("mode,sp", [("temp", 23), ("boost", 24), ("off", 7)])
def test_own_mode_survives_addition(tmp_path, monkeypatch, mode, sp):
    async def scenario():
        app, hall = await running(tmp_path, monkeypatch)
        now = int(time.time())
        room_modes.take(app, "mode" if mode == "off" else mode,
                        {"room": hall, "mode": "off", "temp": sp, "minutes": 30}, now)
        old = deepcopy(app.eng.control_loop.state[hall]["own"])
        async with TestClient(TestServer(make_app(app))) as client:
            await add(client)
        current = app.eng.control_loop.rooms[hall]
        assert current["desired"] == sp and current["own"] == old
        assert not app.ha.calls
        await main.valve_pid_step(app, now + 30)
        assert app.eng.valve_pid.calculations[hall]["setpoint"] == sp
    asyncio.run(scenario())


def test_airing_and_global_pause_survive_addition(tmp_path, monkeypatch):
    async def scenario():
        app, hall = await running(tmp_path, monkeypatch)
        ts = int(time.time())
        room_modes.take(app, "temp", {"room": hall, "temp": 23}, ts)
        app.eng.states[DOOR]["state"] = "on"
        await room_contacts.step(app, ts)
        app.eng.control_loop.pause(1)
        async with TestClient(TestServer(make_app(app))) as client:
            await add(client)
        loop = app.eng.control_loop
        assert loop.rooms[hall]["desired"] == 7 and loop.rooms[hall]["normal_desired"] == 23
        assert loop.rooms[hall]["paused"] and not await main.valve_pid_step(app, ts + 30)
        assert not app.ha.calls
        loop.pause(0)
        app.eng.states[DOOR]["state"] = "off"
        await room_contacts.step(app, ts + 60)
        await main.valve_pid_step(app, ts + 60)
        assert app.eng.valve_pid.calculations[hall]["setpoint"] == 23
    asyncio.run(scenario())


def test_repeated_save_keeps_pending_confirmation_and_writes_only_new_valve(tmp_path, monkeypatch):
    async def scenario():
        app, hall = await running(tmp_path, monkeypatch)
        ts = int(time.time())
        assert await main.valve_pid_step(app, ts) == 2
        before = deepcopy(app.eng.valve_pid.state["rooms"][hall])
        assert before["check"]["value"] > 0
        async with TestClient(TestServer(make_app(app))) as client:
            await add(client)
            await save(client, *(await get(client, "settings"))["room_layout"])
        assert len(app.ha.calls) == 2 and app.eng.valve_pid.state["rooms"][hall] == before
        assert await main.valve_pid_step(app, ts + 30) == 1
        assert app.ha.calls[-1]["target"]["entity_id"] == VALVE3
        app.eng.states[VALVE2]["state"] = str(before["check"]["value"])
        await main.valve_pid_step(app, ts + 90)
        assert "check" not in app.eng.valve_pid.state["rooms"][hall]
        again = [c["target"]["entity_id"] for c in app.ha.calls[3:]]  # 0.80: nur Unbestätigtes noch einmal
        assert len(again) == 2 and VALVE3 in again and VALVE2 not in again
    asyncio.run(scenario())


def test_config_changes_and_expired_boost_do_not_reuse_previous_target(tmp_path, monkeypatch):
    async def scenario():
        app, hall = await running(tmp_path, monkeypatch)
        room_modes.take(app, "boost", {"room": hall, "temp": 25, "minutes": 5}, int(time.time()) - 420)
        assert app.eng.control_loop.rooms[hall]["desired"] == 25
        async with TestClient(TestServer(make_app(app))) as client:
            await add(client, comfort=20.5)
            after = (await get(client, "heat"))["rooms"][1]
        assert not after["control"]["own"] and after["target"] == 20.5
        assert not app.ha.calls
    asyncio.run(scenario())


def test_no_extra_measurement_or_dropped_thermostat_status_in_mixed_house(tmp_path, monkeypatch):
    async def scenario():
        app, hall = await running(tmp_path, monkeypatch)
        layout = deepcopy(app.cfg.fixed_rooms)
        layout.append({"name": "Bad", "managed": True, "devices": [{"climate": OLD}]})
        assert not await app.apply_settings({"fixed_rooms": layout})
        eng = app.eng
        eng.control_now()
        loop = eng.control_loop
        bath = eng.found.rooms[-1].climate
        loop.rooms[bath].update(manual=True, errors=1, last_written=19)
        loop.state[bath].update(grace=2, fails=1, last_written=19)
        loop.state[hall].update(rh=[50.0, int(time.time()) - 90, False], tune={"margin": .5})
        loop.store.put(controlloop.KV_STATE, loop.state)
        before = deepcopy(loop.state)
        async with TestClient(TestServer(make_app(app))) as client:
            await add(client)
        current = app.eng.control_loop
        assert current.rooms[bath]["manual"] and current.rooms[bath]["last_written"] == 19
        assert current.rooms[bath]["errors"] == 1 and current.state[bath]["grace"] == 2
        assert current.state[hall] == before[hall]
        assert not app.ha.calls and not current.pending and not current.restores
    asyncio.run(scenario())


def test_disabling_control_does_not_reactivate_previous_valves(tmp_path, monkeypatch):
    async def scenario():
        app, hall = await running(tmp_path, monkeypatch)
        rooms = deepcopy(app.cfg.fixed_rooms)
        rooms.append(radiator("Küche", THIRD, VALVE3))
        assert not await app.apply_settings({"fixed_rooms": rooms, "control_mode": "beobachten"})
        assert not app.eng.control_loop.rooms.get(hall, {}).get("desired")
        assert not await main.valve_pid_step(app) and not app.ha.calls
    asyncio.run(scenario())


def test_wind_correction_survives_addition_before_next_sample(tmp_path, monkeypatch):
    from test_room_learning790 import mature

    async def scenario():
        app, hall = await running(tmp_path, monkeypatch)
        weather = state("weather.home", "cloudy", temperature=5, wind_speed=18, wind_speed_unit="km/h")
        app.ha.states.append(weather)
        app.eng.found.weather = weather["entity_id"]
        app.eng.on_state(weather["entity_id"], weather)
        model = app.eng.rooms[hall] = mature()
        for r in model.rlss:
            r.theta[-1] = 0.0005
        app.eng.tick()
        assert model.wind_now == 5
        before = model.b
        async with TestClient(TestServer(make_app(app))) as client:
            await add(client)
        assert app.eng.rooms[hall].wind_now == 5 and app.eng.rooms[hall].b == before
        assert not app.ha.calls
    asyncio.run(scenario())
