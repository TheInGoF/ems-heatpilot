"""Gemeinsamer Heizlauf im leeren Haus (seit 0.81): einmal richtig heizen statt takten.

Anlass (25.12.2026): Ist niemand zu Hause, kühlt das Haus auf die Abwesenheitstemperatur aus. Danach braucht es wenig
Wärme (bei 16 °C innen und 4 °C außen etwa 0,9 kW), der Kessel gibt aber mindestens 5,8 kW ab. Öffnen die Räume einzeln
und nur ein wenig, geht der Brenner nach 1 bis 3 min wieder aus (21.–23.12.: 78 Läufe in 48 h, Median 3 min).

Solange niemand da ist (``_ready``), heizen die ventilgeführten Räume deshalb nur noch gemeinsam:

1. **wait** – alle Ventile zu, Kessel aus, bis der erste Raum ``START_K`` unter seinem Soll liegt,
2. **open** – alle Räume unter Soll + ``OVER_K`` öffnen ganz. Der Kessel wartet, bis die Ventile das bestätigen
   (höchstens ``OPEN_S``) – sonst wäre der Vorlauf schon nach 2 min heiß,
3. **heat** – der Kessel heizt bis zu einem niedrigen Endwert (``goal``). Sein Vorlauf-Soll liegt dabei immer nur
   ``LEAD_K`` über dem gemessenen Vorlauf und steigt mit ihm: Käme der Kessel an ein hohes Soll nicht heran, würde er
   die Leistung steigern. Schluss ist, sobald der Vorlauf den Endwert erreicht hat **und** jeder Raum sein Soll (0.84.2).
   Fehlt einem Raum noch Wärme, läuft der Kessel weiter, höchstens ``HOLD_C`` über dem Endwert, und alle Ventile bleiben
   ganz offen: Gedrosselt nähmen die Räume die Mindestleistung nicht ab, der Kessel schaltete ab, bevor der kälteste
   Raum warm ist. Ein warmer Raum schließt erst ``HELP_K`` über seinem Soll, sonst nach ``OVER_K`` (``_limit``),
4. **after** – ``AFTER_S`` bleiben die Ventile noch offen, das warme Wasser geht in die Räume. Danach wieder 1., frühestens
   ``PAUSE_S`` nach dem Ende des Laufs.

Gas: Der Raum pendelt um sein Soll, das Haus ist im Mittel kaum wärmer als mit der stetigen Regelung.

**Sicherheit:** Die gewohnte Regelung übernimmt sofort, wenn jemand kommt oder vorgeheizt wird, ein Raum oder Ventil von
Hand gestellt ist, eine Raumtemperatur fehlt, HeatPilot den Kessel nicht stellen darf oder ein Raum mehr als ``COLD_K``
unter sein Soll fällt. Dieser Abstand ist groß (bis 0.84.0: 1 K), denn die Anzeige fällt nach dem Öffnen erst einmal um
bis zu 1 K, 10 bis 40 min lang – der Lauf beendete sich dadurch selbst, und die Ventile drosselten mitten im Aufheizen.

Zustand im kv ``away_run.state``: {phase, since, rooms, burn, flow, end, cold} – er überlebt einen Neustart. ``step`` läuft im
30-s-Takt vor Kessel (``boiler_flow.compute`` fragt ``demand``) und Ventilen (``valve_pid_control`` fragt ``opening``).
"""

from __future__ import annotations

import logging
import math
import time
from typing import NamedTuple

from . import boiler_rule, fill_mode, guards, room_contacts, room_lead
from . import valve_command as vc
from .values import num

log = logging.getLogger(__name__)

KV = "away_run.state"
NAME = "Heizlauf"
START_K = 0.5       # so weit unter dem Soll liegt der erste Raum beim Start
OVER_K = 0.5        # so weit über dem Soll schließt ein Raum …
REST_H = 0.2        # … schnelle Räume früher: So lange heizt der volle Heizkörper nach dem Schließen etwa noch nach
HELP_K = 1.0        # … solange ein anderer Raum noch unter seinem Soll liegt: Der warme nimmt dem Kessel Wärme ab
COLD_K = 2.5        # so weit unter dem Soll reicht der Heizlauf nicht: gewohnte Regelung …
BACK_K = 1.5        # … bis nur noch so viel fehlt
FLOW_C = 40         # Endwert des Vorlaufs, unter 0 °C außen 1 K mehr je Grad …
FLOW_MAX_C = 50     # … höchstens so viel
HOLD_C = 5          # so viel darf der Vorlauf darüber, solange ein Raum unter seinem Soll liegt
LEAD_K = 3          # so weit liegt das Vorlauf-Soll über dem gemessenen Vorlauf (Kessel schaltet 2 K unter dem Soll ein)
OPEN_S = 300        # so lange wartet der Kessel auf die Bestätigung der Ventile
BURN_S = 180        # so lange muss der Brenner gelaufen sein, bevor „Vorlauf erreicht“ zählt (heißes Wasser vom Warmwasser)
HEAT_MAX_S = 5400   # spätestens dann ist Schluss (Taktsperre des Kessels eingerechnet)
AFTER_S = 600
PAUSE_S = 1800
PHASES = ("abwesend", "urlaub", "nacht")  # nicht beim Vorheizen


class Demand(NamedTuple):
    """Was der Kessel im leeren Haus soll: heizen mit ``flow`` oder aus."""

    heat: bool
    flow: int | None
    why: str


def state(eng) -> dict:
    return eng.store.get(KV) or {}


def goal(eng, more: int = 0) -> int:
    """Endwert des Vorlaufs (``more``: so viel mehr): niedrig; bei Frost etwas mehr, sonst wäre er zu früh erreicht und
    die Läufe würden kurz. Nie über der Grenze, die gerade gilt (höchster Vorlauf, Fußboden)."""
    value = int(min(FLOW_C + more + max(0.0, -(eng.outdoor_now() or 0.0)), FLOW_MAX_C))
    target = (eng.boiler_control.view or {}).get("target")
    return value if target is None or target.hi is None else max(min(value, target.hi), boiler_rule.FLOW_MIN)


def _follow(st: dict, now: float | None, end: int) -> int:
    """Vorlauf-Soll jetzt: ``LEAD_K`` über dem gemessenen Vorlauf, im Lauf nie sinkend, höchstens der Endwert."""
    value = end if now is None else math.ceil(now + LEAD_K)
    return int(min(max(value, st.get("flow") or 0, boiler_rule.FLOW_MIN), end))


def _held(eng, room, now: float) -> bool:
    """Steht ein Ventil des Raums gerade von Hand?"""
    saved = (eng.valve_pid.state.get("rooms") or {}).get(room.climate, {})
    return any(now < vc.hold(st) for _, st in vc.valves(room, saved))


def _temps(eng, now: float) -> dict[str, tuple[float, float]] | None:
    """{climate: (Ist, Soll)} der Räume, die mitheizen dürfen (ohne Lüftungspause) – None, wenn die gewohnte Regelung
    gebraucht wird: jemand da, Vorheizen, von Hand gestellt, Temperatur unbekannt, Raum ohne direkt geführtes Ventil."""
    shown, out = eng.control_loop.rooms, {}
    for room in eng.found.rooms:
        if not room.managed or room.ems:
            continue
        info, reading = shown.get(room.climate) or {}, eng.room_reading(room)
        if room_contacts.paused(eng, room):
            continue
        if (not room_lead.valve_led(room) or not info.get("empty") or info.get("phase") not in PHASES
                or info.get("own") or info.get("boost") or info.get("desired") is None
                or reading is None or reading[1] is None or _held(eng, room, now)):
            return None
        out[room.climate] = (reading[1], float(info["desired"]))
    return out or None


def _ready(eng, now: float) -> dict | None:
    """Darf der Heizlauf führen? Dann die Räume (``_temps``), sonst None."""
    loop, bc = eng.control_loop, getattr(eng, "boiler_control", None)
    if (not eng.cfg.is_managing() or loop.paused() or fill_mode.active(eng, now) or bc is None
            or bc.mode != "heatpilot" or bc.paused() or bc.blocker(now)):
        return None
    return _temps(eng, now)


def _low(temps: dict) -> float:
    """Abstand des kältesten Raums zu seinem Soll in K (negativ: darunter)."""
    return min(t - sp for t, sp in temps.values())


def _limit(eng, climate: str, temp: float, sp: float, over: float = OVER_K) -> float:
    """Ab dieser Temperatur schließt der Raum: Soll + ``over``, abzüglich dessen, was der heiße Heizkörper danach laut
    Raummodell noch bringt – aber nie unter dem Soll."""
    model, now = eng.rooms.get(climate), num(eng._boiler("flow_temp"))
    if model is None or now is None or now <= temp or not guards.check_room(model)["ok"]:
        return sp + over
    return sp + max(over - model.heating(now, temp) * REST_H, 0.0)


def _opened(eng, climates) -> tuple[bool, bool]:
    """(alle, mindestens eines) der Ventile dieser Räume steht offen."""
    values = [num((eng.states.get(eid) or {}).get("state")) for room in eng.found.rooms if room.climate in climates
              for eid in room_lead.valve_targets(room)]
    ok = [vc.near(v, 100) for v in values]
    return bool(ok) and all(ok), any(ok)


def _finish(eng, st: dict, ts: int, why: str) -> dict:
    mins = round((ts - (st.get("burn") or ts)) / 60)
    log.info("%s fertig nach %d min Brennerlauf: %s", NAME, mins, why)
    eng.store.add_boiler_event(ts, "away_run", None, mins, f"{NAME} fertig nach {mins} min – {why}")
    return {**st, "phase": "after", "since": ts, "end": ts, "why": why}


def _heating(eng, st: dict, ts: int, short: bool) -> dict:
    """Phase ``heat``: läuft der Brenner, und ist der Vorlauf erreicht? ``short``: Ein Raum liegt noch unter seinem Soll."""
    bc = eng.boiler_control
    if bc.charging(ts):  # Warmwasser geht vor: Der heiße Vorlauf gehört dem Speicher
        return {**st, "since": ts, "burn": None}
    if eng.burner_on() == 1 and not st.get("burn"):
        st = {**st, "burn": ts}
    if not st["rooms"]:
        return _finish(eng, st, ts, "alle Räume warm genug")
    end, now = goal(eng), num(eng._boiler("flow_temp"))
    if st.get("burn") and ts - st["burn"] >= BURN_S and now is not None and now >= end:
        if not short:
            return _finish(eng, st, ts, f"Vorlauf {end} °C erreicht")
        if eng.burner_on() == 0:
            return _finish(eng, st, ts, "Kessel hat abgeschaltet, ein Raum liegt noch unter seinem Soll")
    if ts - st["since"] >= HEAT_MAX_S:
        return _finish(eng, st, ts, f"{HEAT_MAX_S // 60} min vorbei")
    return {**st, "short": short, "flow": _follow(st, now, goal(eng, HOLD_C) if short else end)}


def _next(eng, st: dict, temps: dict, ts: int, join: bool) -> dict:
    """Ein Schritt der Phasen 1.–4. (siehe Modulbeschreibung). ``join``: Die gewohnte Regelung heizt gerade – der Lauf
    macht dort weiter, statt auf ``START_K`` zu warten (0.84.3: Update oder Neustart brachen das Heizen sonst ab)."""
    phase, short = st.get("phase") or "wait", _low(temps) < -1e-9
    over = HELP_K if short else OVER_K
    warm = {c for c, (t, sp) in temps.items()
            if t >= (sp + OVER_K if phase == "wait" else _limit(eng, c, t, sp, over)) - 1e-9}
    if phase == "wait":
        pause, enough = ts - (st.get("end") or 0) < PAUSE_S, _low(temps) > -START_K + 1e-9
        if eng.boiler_control.charging(ts) or (not short if join else pause or enough):
            return {**st, "phase": "wait"}
        rooms = sorted(set(temps) - warm)
        log.info("%s: %d Räume öffnen", NAME, len(rooms))
        return {"phase": "open", "since": ts, "rooms": rooms, "end": st.get("end")}
    st = {**st, "rooms": [c for c in st.get("rooms") or [] if c in temps and c not in warm]}
    if phase == "open":
        every, some = _opened(eng, st["rooms"])
        if every or (some and ts - st["since"] >= OPEN_S):
            return _heating(eng, {**st, "phase": "heat", "since": ts, "burn": None}, ts, short)
        return st if st["rooms"] else {**st, "phase": "wait"}
    if phase == "heat":
        return _heating(eng, st, ts, short)
    return st if ts - st["since"] < AFTER_S and st["rooms"] else {"phase": "wait", "end": st.get("end")}


def step(eng, now: float | None = None) -> None:
    """Im 30-s-Takt vor Kessel und Ventilen."""
    now = time.time() if now is None else now
    if getattr(eng, "valve_pid", None) is None or eng.control_loop is None or not eng.control_loop.rooms:
        return  # gerade gestartet: Der Zustand gilt weiter, bis die Regelschleife einmal gerechnet hat
    old, ts = state(eng), int(now)
    temps = _ready(eng, now)
    if temps is None:
        new = {"end": old["end"]} if old.get("end") else {}
    elif _low(temps) < -(BACK_K if old.get("cold") else COLD_K):
        new = {"cold": True, "end": old.get("end")}
    else:
        join = "phase" not in old and eng.burner_on() == 1
        new = _next(eng, {k: v for k, v in old.items() if k != "cold"}, temps, ts, join)
    if new != old:
        eng.store.put(KV, new)


# ------------------------------------------------------------------ Fragen von Kessel und Ventilen
def demand(eng) -> Demand | None:
    """Für ``boiler_flow.compute`` – None: Der Bedarf der Räume gilt wie sonst."""
    st = state(eng)
    phase = st.get("phase")
    if phase == "heat":
        end, n = goal(eng), len(st["rooms"])
        until = "bis jeder Raum sein Soll hat" if st.get("short") else f"bis der Vorlauf {end} °C erreicht"
        return Demand(True, st.get("flow") or end, f"{NAME} im leeren Haus: {n} {'Raum' if n == 1 else 'Räume'}, {until}")
    texts = {"wait": "niemand zu Hause – nächster gemeinsamer Heizlauf, wenn ein Raum "
                     f"{START_K:g} K unter dem Soll liegt".replace(".", ","),
             "open": f"{NAME}: Ventile öffnen, danach heizt der Kessel",
             "after": f"{NAME} fertig – die Restwärme geht in die Räume"}
    return Demand(False, None, texts[phase]) if phase in texts else None


def opening(eng, room) -> tuple[int, str] | None:
    """Für ``valve_pid_control``: (Öffnung in %, Text) – None: Der PID regelt den Raum wie sonst (auch beim Lüften)."""
    st = state(eng)
    phase = st.get("phase")
    if phase is None or room_contacts.paused(eng, room):
        return None
    if phase != "wait" and room.climate in (st.get("rooms") or ()):
        return 100, NAME
    return 0, "wartet auf den nächsten Heizlauf" if phase == "wait" else f"{NAME}: Raum warm genug"
