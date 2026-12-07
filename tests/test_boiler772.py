"""0.77.2 (I-021): Nach „Heizen abschalten“ aus zeigt der Kessel sein eigenes Heiz-Soll (Heiztemperatur, z. B. 90 °C)
und brennt mit voller Leistung. Das ist kein Warmwasser-Lade-Soll, auch wenn der Speicher etwas unter seinem Soll ist:
HeatPilot greift sofort ein (Schutz: über der Grenze → eigenes Soll). Am 07.12.2026 hielt er es 5 min für eine Ladung."""
import time

from test_boiler41 import FLOW, T0, calls
from test_boiler493 import DHW, TANK, _house, _run
from test_control34 import climate, run


def _step(eng, ha, bc, t, shown, heatingtemp=90):
    """Ein Schritt: Kessel zeigt ``shown`` °C, meldet „lädt nicht“, Speicher 45,5 °C (Soll 50 °C)."""
    climate(eng, "climate.wz", 20.0, 21.0, hvac_action="heating")
    eng.states[FLOW]["state"] = str(shown)
    eng.states[DHW]["state"] = "off"
    eng.states[TANK]["state"] = "45.5"
    eng.ems, eng.ems_ts = {"boiler": {"curflowtemp": 30.0, "heatingtemp": heatingtemp}}, time.time()
    n = len(calls(ha))
    bc.plan(t)
    run(bc.apply(t))
    return [c[3]["value"] for c in calls(ha)[n:] if c[2] == FLOW]


def test_own_heating_temperature_is_no_charge(tmp_path):
    eng, ha, bc = _house(tmp_path, max_flow_temp=65)
    written = _step(eng, ha, bc, T0, 90)
    assert written and written[0] <= 65  # sofort gesenkt, nicht 5 min „Warmwasser lädt“
    assert "Schutz" in bc.view["decision"]["flow"] or "verworfen" in bc.view["decision"]["flow"]


def test_high_setpoint_without_report_counts_as_charge_only_briefly(tmp_path):
    eng, ha, bc = _house(tmp_path, max_flow_temp=65)
    assert _step(eng, ha, bc, T0, 75, heatingtemp=None) == []  # könnte eine beginnende Ladung sein
    assert bc.charging(T0 + 60)
    assert not bc.charging(T0 + 120)  # meldet nach 90 s immer noch „lädt nicht“: keine Ladung
    written = _step(eng, ha, bc, T0 + 120, 75, heatingtemp=None)
    assert written and written[0] <= 65


def test_real_charges_still_hold(tmp_path):
    """Ladungen wie bisher: Lade-Soll 75 °C, „lädt“ 30 s später, danach 3,5 min Lade-Soll – nichts geschrieben."""
    eng, ha, bc = _house(tmp_path, max_flow_temp=65)
    assert _run(eng, ha, bc, 30, charge=(10, 10.5, 20, 23.5)) == []
