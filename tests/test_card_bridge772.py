"""0.77.2: Raum-Sensor ohne Temperatur (Thermostat „unavailable“) – Zustand „unknown“ statt leer. HA lehnte den leeren
Zustand mit HTTP 400 ab (Arbeitszimmer: 1259 Warnungen bis 05.12.2026, immer wenn das Thermostat weg war)."""

from heatpilot import card_bridge as cb

from test_card_bridge56 import make_app, run


def test_room_without_temperature_is_unknown():
    app = make_app()
    app.eng.states["climate.wohnzimmer"] = {"state": "unavailable", "attributes": {}}
    run(cb.publish(app))
    state, a = app.ha.states["sensor.heatpilot_raum_wohnzimmer"]
    assert state == "unknown" and a["mode"] == "unavailable"
