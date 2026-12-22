"""Veraltete Fühler erkennen und im selben Raum ersetzen, ohne die Zuordnung umzuschreiben."""

import asyncio
import time
from datetime import datetime, timezone

import pytest
from aiohttp.test_utils import TestClient, TestServer

from heatpilot import card_bridge, diagnostics, main, notify, room_measurements as sensors, valve_pid
from heatpilot.discovery import Room
from heatpilot.web import make_app
from test_fixed_rooms78 import OLD, get, state
from test_valve_device781 import COUCH, FENSTER, T1, T2, T3, TEMPS, connect, start


def stamp(ts):
    return datetime.fromtimestamp(ts, timezone.utc).isoformat()


def aged(st, age=7 * 3600):
    return {**st, "last_updated": stamp(time.time() - age)}


def test_timestamp_boundary_unchanged_value_and_old_tado_after_restart():
    now = 1800000000
    st = state(T1, 21, device_class="temperature")
    assert not sensors.stale(st, now)  # z. B. historischer Messpunkt ohne HA-Meldezeit
    st.update(last_changed=stamp(now - 9 * 3600), last_updated=stamp(now - 6 * 3600), last_reported="unlesbar")
    assert not sensors.stale(st, now - 1) and sensors.stale(st, now)
    st["last_reported"] = stamp(now - 2)
    assert not sensors.stale(st, now)
    st["attributes"]["time"] = stamp(now - 18 * 3600)
    assert sensors.stale(st, now)
    st["attributes"]["time"] = "unlesbar"
    assert not sensors.stale(st, now)


def test_kitchen_auto_shelly_not_old_tado():
    now = datetime.fromisoformat("2026-12-22T05:33:57+01:00").timestamp()
    trv, air, rh = "climate.trv", "sensor.air", "sensor.rh"
    room = Room("Küche", "climate.old", fixed=True, primary=trv, sensors=[
        {"entity": air, "kind": "temperature"}, {"entity": rh, "kind": "humidity"}])
    states = {trv: {**state(trv, "off", current_temperature=19.7), "last_updated": "2026-12-22T04:26:26Z"},
              "climate.old": state("climate.old", "heat", current_temperature=24)}
    for eid, value, cls in [(air, 20.1, "temperature"), (rh, 47.2, "humidity")]:
        states[eid] = {**state(eid, value, device_class=cls, time="2026-12-21T10:17:37.680Z"),
                       "last_updated": "2026-12-21T10:17:40.525694Z"}
    data = sensors.read(states, room, now)
    assert data.stale == {air, rh} and data.fallback and data.temperatures == {trv: 19.7}
    assert not data.humidity and not data.humidity_fallback
    states[trv]["attributes"]["current_humidity"] = 51
    data = sensors.read(states, room, now)
    assert data.humidity == {trv: 51} and data.humidity_fallback
    data = sensors.read(states, room, now + 6 * 3600)
    assert not data.temperatures and not data.humidity and not data.fallback
    assert "Keine aktuelle Raumtemperatur" in sensors.message(room, data)


@pytest.mark.parametrize("mode,backup", [("avg", 20.5), ("min", 18), ("max", 23)])
def test_partial_then_full_failure_then_return(tmp_path, monkeypatch, mode, backup):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        room = await connect(app, sensors=TEMPS, temperature_mode=mode, temperature_sources=[T2, COUCH])
        eng = app.eng
        original = eng.states[T2]
        eng.on_state(T2, aged(original))
        reading, info = eng.room_details(room)
        assert info["temperature_used"] == [COUCH] and not info["temperature_fallback"]
        assert reading[1] == 19.9
        eng.on_state(COUCH, aged(eng.states[COUCH]))
        reading, info = eng.room_details(room)
        assert reading[1] == backup and info["temperature_fallback"] and info["temperature_used"] == [T1, T3]
        eng.on_state(T1, state(T1, 37, unit_of_measurement="°F"))
        eng.on_state(T3, state(T3, 99))
        reading, info = eng.room_details(room)
        assert reading[1] == 20.1 and info["temperature_used"] == [FENSTER]
        assert info["missing_sensors"] == [T1, T3]
        eng.on_state(T2, original)
        assert eng.room_reading(room)[1] == 19 and room.temperature_sources == [T2, COUCH]
    asyncio.run(scenario())


def test_fixed_sensor_alarm_ui_pid_diagnosis_and_recovery(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        room = await connect(app, sensors=TEMPS[:1], temperature_mode="sensor", temperature_sensor=T1)
        eng = app.eng
        eng.notifier = notify.Notifier(eng.store, targets=["notify.mobile_app_fake"])
        eng.on_state(T1, aged(eng.states[T1]))
        sensors.check(eng)
        sensors.check(eng)
        assert len(eng.notifier.queue) == 1
        reason, = eng.notifier.problem_state()["reasons"]
        assert room.name in reason and T1 in reason and COUCH in reason and FENSTER in reason
        assert eng.snapshot()[1][0][1] == 20
        seen = []
        monkeypatch.setattr(valve_pid, "step", lambda st, sp, temp, *args, **kw: seen.append(temp) or 40)
        eng.control_now()
        eng.control_loop.rooms[OLD].update(desired=22.5)
        assert await main.valve_pid_step(app) == 2 and seen == [20]
        (_, temp, attrs), = card_bridge.rooms(eng, app.control)
        assert temp == 20 and attrs["temperature_sensor"] == T1
        assert attrs["temperature_used"] == [COUCH, FENSTER] and attrs["temperature_fallback"]
        assert attrs["sensors"][0]["stale"] and attrs["sensors"][0]["value"] is None
        async with TestClient(TestServer(make_app(app))) as client:
            live, = (await get(client, "heat"))["rooms"]
            entities = await get(client, "entities")
            assert next(e for e in entities if e["id"] == T1)["stale"]
            assert live["temp"] == 20 and live["stale_sensors"] == [T1]
        diag = diagnostics.bundle(app)
        assert diag["room_measurements"][OLD]["temperature_used"] == [COUCH, FENSTER]
        assert any(c["message"] == reason for c in diag["self_check"])
        eng.on_state(T1, {**eng.states[T1], "last_reported": stamp(time.time())})
        sensors.check(eng)
        assert not eng.notifier.queue and not eng.notifier.problem_state()["on"]
        reading, info = eng.room_details(room)
        assert reading[1] == 18 and not info["temperature_fallback"] and info["temperature_used"] == [T1]
    asyncio.run(scenario())


def test_static_contacts_co2_and_air_quality(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        extra = [("binary_sensor.door", "door", "on"), ("binary_sensor.window", "window", "off"),
                 ("sensor.co2", "co2", 700), ("sensor.air", "air_quality", 12)]
        app.ha.states.extend(aged(state(eid, value), 7 * 86400) for eid, _, value in extra)
        await app.build(False)
        room = await connect(app, sensors=[{"entity": eid, "kind": kind} for eid, kind, _ in extra])
        eng = app.eng
        assert [s["value"] for s in eng.room_sensors(room)] == ["on", "off", None, None]
        assert sensors.read(eng.states, room).stale == {"sensor.co2", "sensor.air"}
        table = {row["source"]: row["status"] for row in diagnostics.sensor_table(eng)}
        assert table["binary_sensor.door"] == table["binary_sensor.window"] == "ok"
        assert table["sensor.co2"] == table["sensor.air"] == "veraltet"
    asyncio.run(scenario())


def test_refresh_unchanged_reports_and_never_overwrite_an_event(tmp_path, monkeypatch):
    async def scenario():
        app = await start(tmp_path, monkeypatch)
        room = await connect(app, sensors=TEMPS)
        eng = app.eng
        now = time.time()
        for eid in (T1, T2, T3):
            eng.on_state(eid, aged(eng.states[eid]))
        reads = []

        async def refresh():
            reads.append(True)
            snapshot = [{**eng.states[eid], "last_reported": stamp(now)} for eid in (T1, T2)]
            eng.on_state(T2, state(T2, 22, device_class="temperature"))
            return snapshot + [aged(eng.states[T3], 12 * 3600)]

        monkeypatch.setattr(app.ha, "get_states", refresh)
        app.ha.connected.set()
        old = eng.states[T3]
        await sensors.step(app, now)
        await sensors.step(app, now + 30)
        assert len(reads) == 1 and eng.states[T3] is old
        assert eng.room_reading(room)[1] == 20 and eng.states[T2]["state"] == "22"
        assert sensors.read(eng.states, room).stale == {T3}
    asyncio.run(scenario())


def test_controller_backup_and_device_humidity_are_independent():
    rh = "sensor.wall_humidity"
    room = Room("Wohnzimmer", COUCH, controller=True, humidity=rh, members=[{"climate": FENSTER}])
    states = {COUCH: state(COUCH, "heat", current_temperature=21.5, current_humidity=50),
              FENSTER: state(FENSTER, "heat", current_temperature=18, current_humidity=40),
              rh: aged(state(rh, 65, device_class="humidity"))}
    result = sensors.read(states, room)
    assert result.temperatures == {COUCH: 21.5} and not result.fallback
    assert result.humidity == {COUCH: 50} and result.humidity_fallback
    states[COUCH] = aged(states[COUCH])
    states[rh] = state(rh, 55, device_class="humidity")
    result = sensors.read(states, room)
    assert result.temperatures == {FENSTER: 18} and result.fallback
    assert result.humidity == {rh: 55} and not result.humidity_fallback
    assert room.write_targets == [COUCH]


def test_room_dialog_escapes_actual_source_and_marks_stale_reading(tmp_path):
    from test_ui_v361 import script, source
    from test_ui_v43 import run_js

    names = ("measurementInfo", "sensorList", "sensorValue", "SENSOR_LABELS", "temperatureHint")
    result = run_js(tmp_path, """
const r = {name:"Küche", thermostat:null, temperature_mode:"sensor", temperature_sensor:"sensor.alt",
  temperature_used:["climate.a"], temperature_fallback:true, stale_sensors:["sensor.alt"],
  devices:[{climate:"climate.a",name:"Shelly <TRV>"}],temp:19.7,
  sensors:[{kind:"temperature",entity:"sensor.alt",value:"20.1",stale:true}]};
out({html:roomDlg(r),hint:temperatureHint(r)});
""", extra="\n".join(source(script(), n) for n in names) + "\n")
    assert "Ersatzfühler aktiv" in result["html"] and "Shelly &lt;TRV" in result["html"] and "<TRV>" not in result["html"]
    assert "veraltet" in result["html"] and "20.1" not in result["html"]
    assert "6 h" in result["hint"] and "automatisch zurück" in result["hint"]
