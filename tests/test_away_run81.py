"""0.81: gemeinsamer Heizlauf im leeren Haus – alle Räume zugleich, niedriger Vorlauf, Schluss am Endwert, kein Überheizen
(Ingo, 25.12.2026: „einmal richtig heizen, statt dass das Takten anfängt“, „überheizt darf ein Raum auch nicht werden“)."""

import time

import pytest

from heatpilot import away_run, room_lead
from heatpilot.boiler_flow import compute
from heatpilot.config import Config
from heatpilot.control import Control
from heatpilot.controlloop import Presence
from heatpilot.discovery import Room
from heatpilot.valve_pid_control import ValvePidControl
from test_boiler41 import house
from test_control import FakeHA
from test_control34 import MON, climate, make, run, slow_room, ts_of
from test_control34 import step as loop_step

FLOW_IST, BURNER = "sensor.flow", "binary_sensor.burner"
T0 = int(time.time())


class Home:
    """Drei ventilgeführte Räume, niemand da, Soll 16 °C; ``step`` ist ein 30-s-Takt wie im Add-on."""

    def __init__(self, tmp_path, temps=(16.2, 16.2, 17.0), **cfg):
        self.ids = [f"climate.r{i}" for i in range(len(temps))]
        rooms = [Room(f"R{i}", c, managed=True, comfort=20.0, lead="ventil", valve_pos=f"number.r{i}")
                 for i, c in enumerate(self.ids)]
        self.eng, _, self.bc = house(tmp_path, rooms=rooms, max_flow_temp=50, boiler_idle="aus", **cfg)
        self.eng.found.boiler.update(flow_temp=FLOW_IST, burner_on=BURNER)
        self.eng.rooms.clear()
        self.info = {c: {"desired": 16.0, "phase": "abwesend", "empty": True} for c in self.ids}
        self.eng.control_loop.rooms = self.info
        self.temps(*temps)
        for i in range(len(temps)):
            self.eng.states[f"number.r{i}"] = {"state": "0", "attributes": {"min": 0, "max": 100, "step": 1,
                                                                            "unit_of_measurement": "%"}}
        self.ha = FakeHA()
        ctl = Control(self.ha, self.eng.store, rooms, states=self.eng.states, valves=room_lead.valve_rooms(rooms))
        self.vp = self.eng.valve_pid = ValvePidControl(self.eng, ctl, None)
        self.boiler(20, False)

    def temps(self, *values):
        for c, t in zip(self.ids, values):
            self.eng.states[c] = {"state": "off", "attributes": {"current_temperature": t, "temperature": 16}}

    def boiler(self, flow, burning=True):
        self.eng.states[FLOW_IST] = {"state": str(flow), "attributes": {"unit_of_measurement": "°C"}}
        self.eng.ems = {"boiler": {"curflowtemp": float(flow)}}
        self.eng.states[BURNER] = {"state": "on" if burning else "off", "attributes": {}}

    def step(self, sec, confirm=True):
        """Ein Takt bei ``sec`` Sekunden: gibt die Ventilbefehle {Raumnummer: %} zurück."""
        now, before = T0 + sec, len(self.ha.calls)
        self.eng.ems_ts = now
        away_run.step(self.eng, now)
        self.bc.plan(now)
        self.vp.plan(now)
        run(self.vp.apply(now))
        sent = {c[2]: c[3]["value"] for c in self.ha.calls[before:]}
        if confirm:
            for eid, value in sent.items():
                self.eng.states[eid]["state"] = str(value)
        return {int(k[-1]): v for k, v in sent.items()}

    @property
    def phase(self):
        return away_run.state(self.eng).get("phase")

    @property
    def target(self):
        return self.bc.view["target"]

    def heating(self, temps=(15.5, 16.0, 17.0)):
        """Bis zum laufenden Brenner: Start bei 0 s, Heizen ab 30 s."""
        self.temps(*temps)
        self.step(0)
        self.step(30)
        assert self.phase == "heat"


def test_one_joint_run_from_the_first_cold_room_to_the_flow_goal(tmp_path):
    h = Home(tmp_path)
    assert h.step(-60) == {} and h.phase == "wait" and h.target.heating is False
    h.temps(15.6, 15.8, 17.0)               # unter dem Soll, aber noch kein halbes Grad: warten statt takten
    assert h.step(-30) == {} and h.target.heating is False and "nächster gemeinsamer Heizlauf" in h.target.reason
    h.temps(15.5, 15.8, 17.0)
    assert h.step(0) == {0: 100, 1: 100}    # der warme dritte Raum bleibt zu
    assert h.phase == "open" and h.target.heating is False  # der Kessel wartet auf die Ventile
    h.step(30)
    assert h.phase == "heat" and (h.target.heating, h.target.flow) == (True, 35)
    for sec, ist, soll in ((60, 30, 35), (120, 33.2, 37), (180, 36, 39), (210, 35, 39), (240, 39.5, 40)):
        h.boiler(ist)
        h.step(sec)
        assert (h.phase, h.target.flow) == ("heat", soll)   # 3 K über dem Ist, nie sinkend, höchstens 40 °C
    assert h.target.boost_k == h.target.stall_k == 0
    h.boiler(40)
    assert h.step(270) == {} and h.phase == "after" and h.target.heating is False  # nicht erst bei 45 °C
    assert h.step(840) == {}                # Restwärme geht noch in die Räume
    assert h.step(870) == {0: 0, 1: 0} and h.phase == "wait"
    assert h.step(270 + 1770) == {}         # noch kalt, aber erst nach der Pause wieder
    assert h.step(270 + 1800) == {0: 100, 1: 100}
    events = [r["text"] for r in h.eng.store.query("SELECT text FROM boiler_events")]
    assert events == ["Heizlauf fertig nach 4 min – Vorlauf 40 °C erreicht"]


def test_warm_rooms_close_during_the_run_and_the_last_one_ends_it(tmp_path):
    h = Home(tmp_path)
    h.heating()
    h.boiler(33)
    h.temps(15.9, 16.5, 17.0)
    assert h.step(60) == {1: 0} and h.phase == "heat"
    h.temps(16.5, 16.5, 17.0)
    assert h.step(90) == {0: 0} and h.phase == "after" and h.target.heating is False


def test_a_fast_room_closes_earlier(tmp_path):
    h = Home(tmp_path)
    model = h.eng.rooms["climate.r0"] = slow_room(a=0.1, b=0.05)
    h.boiler(35)
    assert model.heating(35, 16.2) * away_run.REST_H == pytest.approx(0.376, abs=0.01)
    assert away_run._limit(h.eng, "climate.r0", 16.2, 16.0) == pytest.approx(16.12, abs=0.01)
    assert away_run._limit(h.eng, "climate.r1", 16.2, 16.0) == 16.5     # ohne Raummodell
    h.boiler(60)
    assert away_run._limit(h.eng, "climate.r0", 16.2, 16.0) == 16.0     # nie unter dem Soll


def test_hot_water_left_in_the_boiler_is_not_the_goal(tmp_path):
    h = Home(tmp_path)
    h.boiler(48, False)
    h.heating()
    h.step(60)
    assert h.phase == "heat"                # Brenner lief in diesem Lauf noch gar nicht
    h.boiler(45)
    for sec in (90, 180, 240):
        h.step(sec)
        assert h.phase == "heat"
    h.step(270)
    assert h.phase == "after"


def test_boiler_waits_for_valves_but_not_forever(tmp_path):
    h = Home(tmp_path)
    h.temps(15.5, 15.8, 17.0)
    h.step(0, confirm=False)
    h.step(270, confirm=False)
    assert h.phase == "open"
    h.step(330, confirm=False)
    assert h.phase == "open"                # kein einziges Ventil offen: nicht heizen
    h.eng.states["number.r0"]["state"] = "100"
    h.step(360, confirm=False)
    assert h.phase == "heat"


def test_run_ends_when_the_boiler_is_locked(tmp_path):
    h = Home(tmp_path)
    h.heating()
    h.step(30 + away_run.HEAT_MAX_S - 30)
    assert h.phase == "heat"
    h.step(30 + away_run.HEAT_MAX_S)
    assert h.phase == "after"


def test_hot_water_charge_goes_first(tmp_path, monkeypatch):
    h = Home(tmp_path)
    charging = [True]
    monkeypatch.setattr(h.bc, "charging", lambda now=None: charging[0])
    h.temps(15.4, 15.8, 17.0)
    assert h.step(0) == {} and h.phase == "wait"
    charging[0] = False
    h.heating()
    h.boiler(39)
    h.step(60)
    charging[0] = True
    h.boiler(65)
    h.step(400)
    assert h.phase == "heat" and away_run.state(h.eng)["burn"] is None


@pytest.mark.parametrize("change", ["home", "preheat", "own", "boost", "hand", "no_temp", "temp_led", "pause",
                                    "boiler_off", "filling", "observe", "cold"])
def test_usual_control_takes_over(tmp_path, change):
    h = Home(tmp_path)
    h.heating()
    room, info = h.eng.found.rooms[1], h.info["climate.r1"]
    if change == "home":
        info.update(phase="komfort", empty=False)
    elif change == "preheat":
        info.update(phase="vorheizen")
    elif change in ("own", "boost"):
        info[change] = {"mode": "manuell"}
    elif change == "hand":
        h.vp.state["rooms"]["climate.r1"]["hold_until"] = T0 + 3600
    elif change == "no_temp":
        h.eng.states["climate.r1"]["state"] = "unavailable"
    elif change == "temp_led":
        room.lead = "temp"
    elif change == "pause":
        h.eng.control_loop.pause_until = 9999999999
    elif change == "boiler_off":
        h.eng.cfg.boiler_control = "aus"
    elif change == "filling":
        h.eng.store.put("fill_mode.state", {"start": T0, "end": T0 + 1800})
    elif change == "observe":
        h.eng.cfg.control_mode = "beobachten"
    else:
        h.temps(13.4, 15.8, 17.0)
    away_run.step(h.eng, T0 + 60)
    assert h.phase is None and away_run.demand(h.eng) is None
    assert away_run.opening(h.eng, h.eng.found.rooms[0]) is None


def test_after_a_cold_spell_the_run_leads_again_only_near_the_setpoint(tmp_path):
    h = Home(tmp_path, temps=(14.9, 15.8, 17.0))
    for sec, temp, phase in ((0, 14.9, None), (30, 15.2, None), (60, 15.4, None), (90, 15.5, "open")):
        h.temps(temp, 15.8, 17.0)
        h.step(sec)
        assert h.phase == phase


def test_draft_at_the_radiator_does_not_stop_the_run(tmp_path):
    """0.84.1: Anzeige der Küche nach dem Öffnen wie am 23.12.2026 (erst 0,9 K tiefer, nach 1 h wie vorher)."""
    h = Home(tmp_path)
    h.heating()
    for minute, temp in ((5, 15.2), (13, 14.8), (21, 14.6), (29, 14.6)):
        h.temps(temp, 15.9, 17.0)
        h.boiler(30 + minute / 5)
        h.step(minute * 60)
        assert h.phase == "heat" and h.target.heating, minute
    h.boiler(40)
    h.step(1800)
    end = away_run.state(h.eng)["end"] - T0
    assert h.phase == "after" and end == 1800
    for sec, temp in ((end + 600, 14.8), (end + 1860, 14.9), (end + 2400, 14.9)):  # Pause um, Fühler noch zu tief
        h.temps(temp, 15.9, 17.0)
        h.step(sec)
        assert h.phase == "wait" and not h.target.heating, sec
    h.temps(15.2, 15.9, 17.0)               # erholt, aber unter dem Startwert: der nächste Lauf
    h.step(end + 2700)
    assert h.phase == "open"


def test_a_room_still_cold_an_hour_after_the_run_gets_the_usual_control(tmp_path):
    h = Home(tmp_path)
    h.heating()
    h.temps(14.6, 15.9, 17.0)
    h.boiler(40)
    h.step(60)
    h.step(240)
    end = away_run.state(h.eng)["end"] - T0
    h.step(end + 600)
    h.step(end + away_run.SETTLE_S - 30)
    assert h.phase == "wait"
    h.step(end + away_run.SETTLE_S)
    assert h.phase is None and away_run.demand(h.eng) is None


def test_pump_keeps_running_between_runs_if_set(tmp_path):
    h = Home(tmp_path)
    h.eng.cfg.boiler_idle = "pumpe"
    h.step(0)
    assert h.phase == "wait" and h.target.idle and h.target.flow == 20  # wie sonst ohne Bedarf: Brenner aus


def test_state_survives_a_restart(tmp_path):
    h = Home(tmp_path)
    h.heating()
    h.eng.control_loop.rooms = {}           # die Regelschleife hat noch nicht gerechnet
    away_run.step(h.eng, T0 + 60)
    assert h.phase == "heat"


def test_goal_rises_with_frost_and_respects_the_limits(tmp_path):
    h = Home(tmp_path)
    h.step(0)
    for outside, goal in (("8", 40), ("0", 40), ("-5", 45), ("-20", 50)):
        h.eng.states["sensor.out"]["state"] = outside
        assert away_run.goal(h.eng) == goal
    h.eng.cfg.max_flow_temp = 42
    h.step(30)
    assert away_run.goal(h.eng) == 42


def test_boiler_target_without_away_run_is_unchanged(tmp_path):
    h = Home(tmp_path, temps=(15.7, 15.8, 17.0))
    h.eng.rooms["climate.r0"] = slow_room()
    for info in h.info.values():
        info.update(empty=False)
    h.step(0)
    target, _ = compute(h.eng, T0)
    assert target.heating and "Heizlauf" not in target.reason


@pytest.mark.parametrize("home,vacation,empty", [(0, False, True), (1, False, False), (None, False, False),
                                                 (None, True, True)])
def test_control_loop_knows_the_empty_house(tmp_path, monkeypatch, home, vacation, empty):
    eng, _, _, loop = make(tmp_path, rooms=[Room("Wz", "climate.wz", managed=True)], cfg=Config(control_mode="heatpilot"))
    climate(eng, "climate.wz", 18, 16)
    monkeypatch.setattr(loop, "presence", lambda now, sample: Presence(home_count=home, vacation=vacation))
    loop_step(eng, loop, ts_of(MON, 12))
    assert loop.rooms["climate.wz"]["empty"] is empty


def test_hand_at_a_closed_valve_is_respected(tmp_path):
    h = Home(tmp_path)
    h.vp.state["rooms"] = {"climate.r0": {"last": {"ts": T0 - 4000, "value": 0, "before": 0}}}
    h.step(-30)
    h.eng.states["number.r0"]["state"] = "60"
    assert 0 not in h.step(0)
    assert h.vp.state["rooms"]["climate.r0"]["hold_until"] > T0
    h.step(30)
    assert h.phase is None                  # ab jetzt führt die gewohnte Regelung
