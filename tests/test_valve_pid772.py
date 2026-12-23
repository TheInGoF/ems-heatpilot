"""0.77.2 (I-023): Flur 06./07.12.2026 – Ventil 99 % bei ruhendem Kessel (Vorlauf 29–45 °C), 5–12 % sobald er heizt
(55–83 °C), Raum 1 K unter Soll. Ursache: Die Vorsteuerung rechnete mit dem Vorlauf des ruhenden Kessels (knapp über
dem Raum → 100 %), das Anti-Windup zog dafür den I-Anteil weit ins Minus (−41,5). Seitdem: Vorsteuerung mit HeatPilots
Vorlauf-Ziel, und in der Sättigung hält der I-Anteil, statt zurückgerechnet zu werden."""
from types import SimpleNamespace

import pytest

from heatpilot import valve_pid
from heatpilot.boiler_flow import Target

from test_control34 import slow_room
from test_valve_pid51 import T0, vhouse


def test_idle_boiler_does_not_close_the_valve_for_later():
    m, st = slow_room(), {}
    for k in range(240):  # 2 h Kessel aus: Vorlauf 28 °C, Raum 1 K unter Soll – Vorsteuerung satt
        valve_pid.step(st, 20.0, 19.0, 28.0, 1.5, m, T0 + k * 30)
    assert st["i"] >= 0.0  # nicht ins Minus zurückgerechnet
    out = valve_pid.step(st, 20.0, 19.0, 55.0, 1.5, m, T0 + 7230)  # Kessel heizt
    assert out >= valve_pid.feedforward(m, 20.0, 55.0, 1.5) + valve_pid.KP  # bisher ≈ 26 % – jetzt deutlich offen


def test_saturation_holds_the_integral_both_ways():
    st = {}
    valve_pid.step(st, 20.0, 15.0, None, None, None, T0)
    for k in range(1, 40):  # weit unter Soll ohne Vorsteuerung: P allein satt – I wächst nicht
        assert valve_pid.step(st, 20.0, 15.0, None, None, None, T0 + k * 300) == 100.0
    assert st["i"] == 0.0
    st["i"] = -30.0
    assert valve_pid.step(st, 20.0, 20.1, None, None, None, T0 + 40 * 300) == 0.0  # knapp über Soll, unten satt
    assert st["i"] == -30.0  # I sinkt nicht weiter


def test_old_state_starts_fresh_once():
    st = {"i": -41.54, "gain": 2.01, "ts": T0 - 30, "out": 0.0}  # Flur am 07.12. vor dem Update
    valve_pid.step(st, 20.0, 18.8, 55.0, 1.5, slow_room(), T0)
    assert st["v"] == 2 and st["gain"] == 1.0 and abs(st["i"]) < 1.0
    st["i"] = -5.0
    valve_pid.step(st, 20.0, 18.8, 55.0, 1.5, slow_room(), T0 + 30)
    assert st["i"] < -4.0  # nur einmal


def test_feedforward_uses_heatpilots_flow_target(tmp_path):
    eng, _, _, vp = vhouse(tmp_path)  # gemessen 45 °C
    assert vp._heat_flow(T0) == 45.0  # ohne Weg B: gemessen
    eng.boiler_control = SimpleNamespace(view={"target": Target(heating=True, flow=55, reason="x")})
    assert vp._heat_flow(T0) == 55.0
    eng.boiler_control.view = {"target": Target(heating=True, flow=37, reason="x")}
    assert vp._heat_flow(T0 + 30) == pytest.approx(54.85)  # 0.80: ein Sprung für einen Takt ändert fast nichts …
    assert vp._heat_flow(T0 + 3630) == 37.0                # … ein bleibendes Ziel gilt nach 1 h
    eng.boiler_control.view = {"target": Target(heating=False, flow=None, reason="aus")}
    assert vp._heat_flow(T0) == 45.0
