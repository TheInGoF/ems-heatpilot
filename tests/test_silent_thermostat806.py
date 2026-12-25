"""0.80.6: Ein Thermostat, das nur nichts Neues zu melden hat, ist nicht ausgefallen.

Am 24.12.2026 blieb das Arbeitszimmer im leeren Haus sechs Stunden bei 18,6 °C (Soll 16 °C). Home Assistant zeigt über MQTT
nur Änderungen – HeatPilot hielt das Thermostat für stumm, öffnete das Ventil auf 40 %, und der Kessel lief an."""

from types import SimpleNamespace

import pytest

from heatpilot import boiler_flow, room_measurements as sensors, valve_pid
from heatpilot.discovery import Room
from heatpilot.notify import Notifier
from test_room_measurements786 import stamp
from test_valve_pid51 import ENT, T0, vhouse, vroom, vstep, writes

TRV, FINE = "climate.wz", "sensor.wz_local_temperature"


def device(shown, value, shown_age, value_age, now=T0):
    return {TRV: {"entity_id": TRV, "state": "off", "last_reported": stamp(now - shown_age),
                  "attributes": {"current_temperature": shown}},
            FINE: {"entity_id": FINE, "state": str(value), "last_reported": stamp(now - value_age),
                   "attributes": {"device_class": "temperature", "unit_of_measurement": "°C"}}}


def test_finer_sensor_of_the_same_device_confirms_the_room_temperature():
    dev, h = {"climate": TRV, "temp_sensor": FINE}, 3600
    assert not sensors.silent(device(18.6, 18.56, 9 * h, h), dev, T0)       # still, aber der Sensor meldet weiter
    assert sensors.silent(device(18.6, 18.56, 6 * h, 6 * h), dev, T0)       # beide still: ausgefallen
    assert sensors.silent(device(18.6, 17.9, 9 * h, h), dev, T0)            # anderer Wert: kein Beleg
    assert sensors.silent(device(18.6, "unavailable", 9 * h, h), dev, T0)
    assert sensors.silent(device(None, 18.56, 9 * h, h), dev, T0)
    assert sensors.silent(device(18.6, 18.56, 9 * h, h), {"climate": TRV}, T0)  # kein Sensor eingetragen
    assert not sensors.silent(device(18.6, 0, h, 9 * h), dev, T0)           # Thermostat selbst frisch
    room = Room("Wz", TRV, fixed=True, primary=TRV, temp_sensor=FINE)
    assert sensors.read(device(18.6, 18.56, 9 * h, h), room, T0).temperatures == {TRV: 18.6}
    assert sensors.read(device(18.6, 18.56, 9 * h, 7 * h), room, T0).stale == {TRV}


def test_safe_value_is_closed_while_the_room_is_surely_warm():
    def value(temp, hours, sp=16.0):
        return valve_pid.without_reading(sp, {"t": temp, "ts": T0}, T0 + int(hours * 3600))[0]

    assert value(18.6, 0.5) == 0            # 24.12.2026: 6,5 h ohne Meldung, höchstens 2 K kälter
    assert value(18.6, 3) == 40             # könnte jetzt unter 16 °C liegen
    assert value(16.4, 0.5) == value(20.0, 0.5, 20.0) == 40
    assert valve_pid.without_reading(16.0, None, T0)[0] == 40  # nie eine Temperatur gesehen


@pytest.fixture
def silent_house(tmp_path, monkeypatch):
    """Raum mit 23,6 °C bei Soll 21 °C, Ventil zu; ``at(h)`` stellt die Uhr und schaltet einen Schritt weiter."""
    eng, ha, loop, vp = vhouse(tmp_path, temp=23.6, rooms=[vroom(temp_sensor=FINE)])
    eng.notifier = Notifier(eng.store, None, ["notify.mobile_app_test"])
    clock = [T0]
    monkeypatch.setattr(sensors, "time", SimpleNamespace(time=lambda: clock[0]))
    eng.states[ENT]["state"] = "0"
    eng.states.update(device(23.6, 23.62, 0, 0))

    def at(hours, fine=None):
        clock[0] = T0 + int(hours * 3600)
        if fine is not None:
            eng.states[FINE] = device(23.6, fine, 0, 0, clock[0])[FINE]
        vstep(eng, loop, vp, clock[0])
        sensors.check(eng, clock[0])
        return vp.state["rooms"][TRV]["why"]

    return SimpleNamespace(eng=eng, ha=ha, vp=vp, at=at)


def test_quiet_room_stays_closed_without_message_all_day(silent_house):
    h = silent_house
    for i in range(24 * 6):
        why = h.at(i / 6, fine=23.62 - i / 6 * 0.004 if i % 6 == 0 else None)
        assert "keine Raumtemperatur" not in why
    assert writes(h.ha) == [] and h.eng.room_reading(h.eng.found.rooms[0])[1] == 23.6
    assert not h.eng.notifier.open_keys(sensors.PREFIX) and not h.eng.notifier.queue


def test_dead_thermostat_keeps_the_valve_closed_until_the_room_could_be_cold(silent_house):
    h = silent_house
    h.at(0)
    h.at(5.9)
    assert "keine Raumtemperatur" in h.at(6.0)
    assert "23.6 °C, sicher noch über 21 °C: Ventil zu" in h.at(6.6)
    assert not boiler_flow._open(h.eng, {TRV: (TRV, None, 21, 0, None)})
    assert h.eng.notifier.open_keys(sensors.PREFIX)  # wirklich ausgefallen: Meldung
    for i in range(7 * 6, 9 * 6):           # vor der Nacht: Soll bleibt 21 °C
        h.at(i / 6)
        h.eng.states[ENT]["state"] = str(writes(h.ha)[-1][1])
    values = [v for _, v in writes(h.ha)]
    assert values == sorted(values) and values.count(40) == 1  # könnte unter 21 °C sein: sicherer Wert, nur einmal


def test_silent_thermostat_is_woken_with_the_same_value_before_any_message(silent_house):
    h = silent_house
    h.at(0)
    h.at(5.4)
    assert writes(h.ha) == []
    for i in range(int(5.5 * 60), 6 * 60):  # jede Minute ein Schritt: 5:30, 5:40, 5:50
        h.at(i / 60)
    assert writes(h.ha) == [(ENT, 0)] * 3 and not h.eng.notifier.open_keys(sensors.PREFIX)
    st = h.vp.state["rooms"][TRV]
    assert "check" not in st and "last" not in st  # kein Stellbefehl: hält keinen echten auf
    assert "gleichen Wert neu gesendet (3. Versuch)" in h.eng.store.control_log(1)[0]["reason"]
    h.at(5.99, fine=23.58)                  # das hat es geweckt
    for i in range(6 * 6, 11 * 6):
        assert "keine Raumtemperatur" not in h.at(i / 6)
    assert len(writes(h.ha)) == 3 and "nudge" not in st and not h.eng.notifier.open_keys(sensors.PREFIX)


def test_nudge_repeats_hourly_and_respects_pause_hand_and_open_commands(silent_house):
    h = silent_house
    h.eng.states[TRV]["attributes"]["current_temperature"] = 30.0  # bleibt sicher warm: nur das Anstoßen schreibt
    h.eng.states[FINE]["state"] = "30.02"
    h.at(0)
    st, loop = h.vp.state["rooms"][TRV], h.eng.control_loop
    loop.pause_until = 9999999999  # Pause zählt nach der Wanduhr
    h.at(5.6)
    assert writes(h.ha) == []
    loop.pause_until = None
    st["hold_until"] = T0 + int(5.7 * 3600)
    h.at(5.65)
    assert writes(h.ha) == []
    for i in range(int(5.7 * 60) + 1, 10 * 60):
        h.at(i / 60)
    assert writes(h.ha) == [(ENT, 0)] * 6   # 5:43, 5:53, 6:03, dann stündlich


@pytest.mark.parametrize("fine", [True, False])
def test_several_rooms_drift_down_to_16_degrees_without_blind_heating(tmp_path, monkeypatch, fine):
    """Leeres Haus, vier Räume kühlen in 60 h langsam bis zum Soll 16 °C: Kein Raum heizt „blind“ und keine Meldung.
    Gegenprobe ohne Temperatursensor am Gerät (wie bis 0.80.5): Dort fallen Räume aus."""
    n = 4
    rooms = [Room(f"R{i}", f"climate.r{i}", managed=True, comfort=16.0, lead="ventil", valve_pos=f"number.r{i}",
                  temp_sensor=f"sensor.r{i}" if fine else None) for i in range(n)]
    eng, ha, loop, vp = vhouse(tmp_path, rooms=rooms)
    eng.cfg.night_temp = eng.cfg.away_temp = 16.0
    eng.notifier = Notifier(eng.store, None, ["notify.mobile_app_test"])
    clock, shown, blind, alarms, seen = [T0], {}, set(), set(), 0
    monkeypatch.setattr(sensors, "time", SimpleNamespace(time=lambda: clock[0]))
    for i in range(n):
        eng.states[f"number.r{i}"] = {**eng.states[ENT], "state": "0"}
    for tick in range(60 * 4):              # 15-min-Schritte
        clock[0] = now = T0 + tick * 900
        for i in range(n):
            true = 16.9 + 0.1 * i - (0.012 + 0.004 * i) * tick / 4
            if tick % 4 == i:               # stündliche Meldung, Home Assistant zeigt nur Änderungen
                fresh = device(round(true, 1), round(true, 2), 0, 0, now)
                for eid, st in ((f"climate.r{i}", fresh[TRV]), (f"sensor.r{i}", fresh[FINE])):
                    value = st["attributes"].get("current_temperature", st["state"])
                    if shown.get(eid) != value:
                        shown[eid], eng.states[eid] = value, {**st, "entity_id": eid}
        vstep(eng, loop, vp, now)
        sensors.check(eng, now)
        for eid, value in writes(ha)[seen:]:
            eng.states[eid]["state"] = str(value)
        seen = len(writes(ha))
        if tick > 4:
            blind |= {c for c, st in vp.state["rooms"].items() if "keine Raumtemperatur" in st["why"]}
            assert eng.control_loop.rooms["climate.r0"]["desired"] == 16.0
            alarms |= set(eng.notifier.open_keys(sensors.PREFIX))
    assert (not blind and not alarms) if fine else (blind and alarms)


def test_open_valve_closes_when_the_target_drops_during_the_failure(silent_house):
    h = silent_house
    h.at(0)
    h.eng.states[ENT]["state"] = "55"
    h.vp.state["rooms"][TRV].pop("last", None)
    h.eng.states[TRV]["state"] = "unavailable"
    h.at(0.1)
    assert writes(h.ha) == []
    h.at(0.7)
    assert writes(h.ha) == [(ENT, 0)]
