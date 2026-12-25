"""Auffüllmodus (seit 0.80): Heizungswasser nachfüllen mit einem Knopf unter Übersicht → Wartung.

Anlass (23.12.2026): Zum Nachfüllen gingen bisher alle Räume von Hand auf 25 °C, damit die Ventile öffnen und
die Pumpe läuft. Das dauerte und heizte mit hohem Vorlauf. Der Knopf macht jetzt dasselbe direkt, ``DURATION_S`` lang:

* **alle geführten Ventile auf 100 %**, wiederholt bis zur Bestätigung (``valve_pid_control._fixed``); auch „von Hand am
  Ventil“ und eine Lüftungspause halten das nicht auf,
* **Heizbetrieb an mit ``boiler_rule.FLOW_MIN`` (35 °C)**, damit die Pumpe läuft (``boiler_flow.compute``) – niedrig, weil
  warmes Wasser den Druck hebt und man sonst zu wenig nachfüllt; nur mit „Kessel über HeatPilot“, sonst sagt die
  Karte, dass der Kessel selbst heizen muss. Eine Warmwasser-Ladung läuft zu Ende.
* Danach (oder mit „Beenden“) führt HeatPilot Ventile und Kessel sofort wieder normal. Beginn, Ende und Druck stehen im
  Anlagen-Protokoll; stieg der Druck, zählt es als Nachfüllung (``boiler_health.add_refill``).

Zustand im kv ``fill_mode.state``: {start, end, press, last} – er überlebt einen Neustart, das Ende bleibt gleich.
``routes``: ``GET api/fill``, ``POST api/fill/start`` und ``api/fill/stop``.
"""

from __future__ import annotations

import logging
import time
from typing import Callable

from . import boiler_health, room_lead
from . import valve_command as vc
from .values import flag, num

log = logging.getLogger(__name__)

KV = "fill_mode.state"
DURATION_S = 1800
PRESS_GOAL = 1.5     # bar – Anzeige „bis etwa …“
RISE_BAR = 0.2       # ab so viel mehr Druck am Ende als Nachfüllung melden
NAME = "Auffüllmodus"


def state(eng) -> dict:
    return eng.store.get(KV) or {}


def active(eng, now: float | None = None) -> bool:
    """Läuft der Auffüllmodus? Nur bei „HeatPilot steuert“ – sonst darf HeatPilot nichts stellen."""
    ts = time.time() if now is None else now
    st = state(eng)
    return bool(st.get("start")) and st["start"] <= ts < st.get("end", 0) and eng.cfg.is_managing()


def _press(eng) -> float | None:
    return num(eng._boiler("sys_press"))


def _event(eng, ts: int, kind: str, press: float | None, text: str) -> None:
    eng.store.add_boiler_event(ts, kind, None, press, text)
    log.info("%s: %s", NAME, text)


def begin(eng, now: float | None = None) -> dict:
    """Starten bzw. verlängern (wieder volle ``DURATION_S``). ValueError mit Grund, wenn es nicht geht."""
    ts = int(time.time() if now is None else now)
    if not eng.cfg.is_managing():
        raise ValueError("Die Steuerung steht auf „Beobachten“ – HeatPilot darf keine Ventile stellen. "
                         "Einstellungen → Räume: „HeatPilot steuert“ wählen")
    if not eng.valve_pid.rooms():
        raise ValueError("Kein Raum wird über das Ventil geführt – der Auffüllmodus hätte nichts zu öffnen")
    st, again = state(eng), active(eng, ts)
    press = _press(eng)
    st = {**st, "end": ts + DURATION_S} if again else {
        "start": ts, "end": ts + DURATION_S, "press": press, "last": st.get("last")}
    eng.store.put(KV, st)
    if not again:
        _event(eng, ts, "fill_start", press, f"{NAME} gestartet ({DURATION_S // 60} min) – alle Ventile 100 %, "
                                             f"Druck {boiler_health.bar(press)}")
    _hurry(eng)
    return st


def finish(eng, now: float | None = None, by_hand: bool = False) -> None:
    """Beenden: Druck festhalten, Ventile sofort wieder frei für den PID."""
    ts, st = int(time.time() if now is None else now), state(eng)
    if not st.get("start"):
        return
    press, before = _press(eng), st.get("press")
    mins = max(1, round((min(ts, st["end"]) - st["start"]) / 60))
    eng.store.put(KV, {"last": {"ts": ts, "start": st["start"], "from": before, "to": press}})
    _event(eng, ts, "fill_end", press, f"{NAME} {'beendet' if by_hand else 'zu Ende'} nach {mins} min – Druck "
                                       f"{boiler_health.bar(before)} → {boiler_health.bar(press)}")
    health = getattr(eng, "boiler_health", None)
    if health is not None and None not in (press, before) and press - before >= RISE_BAR:
        health.add_refill({"ts": ts, "start": st["start"], "from": before, "to": press,
                           "flow": num(eng._boiler("flow_temp"))})
    _hurry(eng)


def _hurry(eng) -> None:
    """Alle Ventile ohne Abstand neu stellen (``valve_command.hurry``)."""
    vp = getattr(eng, "valve_pid", None)
    for room in ((vp.state.get("rooms") or {}) if vp is not None else {}).values():
        vc.hurry(room)


def step(eng, now: float | None = None) -> None:
    """Im 30-s-Takt vor Kessel und Ventilen: nach Ablauf (oder ohne „HeatPilot steuert“) beenden."""
    ts = time.time() if now is None else now
    st = state(eng)
    if st.get("start") and not active(eng, ts):
        finish(eng, ts)


# ------------------------------------------------------------------ Anzeige
def _boiler_note(eng, now: float) -> str | None:
    """Was der Pumpe im Weg steht – None, wenn HeatPilot den Kessel führt und schreiben darf."""
    bc = getattr(eng, "boiler_control", None)
    if bc is None or bc.mode != "heatpilot":
        return ("HeatPilot führt den Kessel nicht („Kessel über HeatPilot“) – die Pumpe läuft nur, wenn der Kessel "
                "selbst heizt")
    if bc.paused():
        return "Kessel über HeatPilot ist pausiert – in den Einstellungen wieder einschalten"
    if why := bc.blocker(now):
        return f"HeatPilot kann den Kessel gerade nicht stellen: {why}"
    if bc.charging(now):
        return "Warmwasser lädt gerade – die Heizungspumpe läuft erst danach"
    return None


def as_dict(eng, now: float | None = None) -> dict:
    """Für die Karte „Auffüllmodus“: Restzeit, Druck, Pumpe und je Ventil Stellung und Bestätigung."""
    ts = time.time() if now is None else now
    st, on = state(eng), active(eng, ts)
    vp = eng.valve_pid
    valves = []
    for room in vp.rooms():
        saved = (vp.state.get("rooms") or {}).get(room.climate, {})
        for valve, vst in vc.valves(room, saved):
            current = vp.current(valve)
            chk = vst.get("check") or {}
            valves.append({"name": room.name if len(room_lead.valve_targets(room)) == 1 else valve.name,
                           "current": current, "open": vc.near(current, 100), "tries": chk.get("tries") or 0,
                           "failed": bool(chk.get("failed"))})
    mod = num(eng._boiler("pump_mod"))
    pump = flag(eng._boiler("heating_pump")) if mod is None else mod > 0
    return {"active": on, "left_s": int(st["end"] - ts) if on else 0, "minutes": DURATION_S // 60,
            "press": _press(eng), "press_start": st.get("press") if on else None, "goal": PRESS_GOAL,
            "pump": pump, "flow": num(eng._boiler("flow_temp")),
            "note": _boiler_note(eng, ts) if on else None, "valves": valves, "last": st.get("last")}


# ------------------------------------------------------------------ Knopf
async def _write_now(eng) -> None:
    """Ventile und Kessel gleich stellen statt im nächsten 30-s-Takt."""
    try:
        await eng.valve_pid.step_now()
        if eng.boiler_control is not None:
            eng.boiler_control.plan()
            await eng.boiler_control.apply()
    except Exception:  # noqa: BLE001 – der nächste Takt schreibt es
        log.exception("%s: nicht sofort geschrieben – der nächste Takt holt es nach", NAME)


def routes(app, json_response: Callable) -> list[tuple[str, str, Callable]]:
    """(Methode, Pfad, Handler) für ``web.make_app``; ``app``: main.App."""

    def ready() -> bool:
        return app.eng is not None and getattr(app.eng, "valve_pid", None) is not None

    def starting():
        return json_response({"ok": False, "error": f"HeatPilot startet noch ({app.status})"}, status=503)

    async def get(_req):
        return json_response(as_dict(app.eng)) if ready() else starting()

    async def start(_req):
        if not ready():
            return starting()
        try:
            begin(app.eng)
        except ValueError as err:
            return json_response({"ok": False, "error": str(err)}, status=409)
        await _write_now(app.eng)
        return json_response({"ok": True, **as_dict(app.eng)})

    async def stop(_req):
        if not ready():
            return starting()
        finish(app.eng, by_hand=True)
        await _write_now(app.eng)
        return json_response({"ok": True, **as_dict(app.eng)})

    return [("GET", "/api/fill", get), ("POST", "/api/fill/start", start), ("POST", "/api/fill/stop", stop)]
