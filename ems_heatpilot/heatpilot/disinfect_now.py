"""Knopf „Jetzt desinfizieren“ (seit 0.85): die Desinfektion sofort starten, Übersicht → Warmwasser.

Anlass: Der Termin liegt in einer Zeit, in der niemand da ist und spülen kann. Der Knopf startet denselben Ablauf wie der
Termin (``DisinfectControl.start_now``): einschalten, den Speicher beobachten, danach 3 h Spülphase für die Leitungen
(``disinfect_flush``). Gelingt sie, entfällt ein Termin in den nächsten 3 Tagen (``disinfect_rule.skips``).

Anders als der Termin wartet der Knopf nicht auf warme Räume – wer drückt, will es jetzt; die Seite sagt vorher, dass
die Räume so lange keine Wärme bekommen. Alle Sperren des Termins gelten auch hier (``disinfect_rule.blocker``: Regler
am Bus, Warmwasser-Soll nicht auf „HeatPilot setzt“ …). Abbrechen geht nicht: Der Schalter ist ein Taster, der Kessel
beendet sein Programm selbst.
"""

from __future__ import annotations

import time
from collections.abc import Callable

from . import dhw_away, disinfect_flush, fill_mode
from . import disinfect_rule as rule
from .dhw_rule import _iso
from .disinfect_status import RESULTS
from .values import local


def refusal(eng, ctl, ts: float) -> str | None:
    """Warum der Knopf jetzt nichts tun darf – None = er darf."""
    if ctl.busy or ctl.active():
        return "Die Desinfektion läuft schon"
    if fill_mode.active(eng, ts):
        return "Der Auffüllmodus läuft – erst beenden"
    return rule.blocker(eng, ctl.entity_id)


def as_dict(eng, now: float | None = None) -> dict:
    """Stand für die Karte. ``state``: „running“, „flush“ (Spülphase läuft), „hot“ (sie beginnt, sobald jemand da und
    wach ist), „idle“."""
    ts = time.time() if now is None else now
    ctl, cfg = eng.disinfect_control, eng.cfg
    run, flush, last = (ctl.state.get(k) or {} for k in ("run", "flush", "last"))
    temp = rule.reach(eng)[0]
    due = None if ctl.skips(ts) else cfg.next_disinfection(local(ts))
    until = flush.get("until")
    return {
        "state": "running" if run or ctl.busy else "flush" if until and until > ts else "hot" if flush else "idle",
        "why": None if run or ctl.busy else refusal(eng, ctl, ts),
        "tank": ctl.tank(), "temp": temp, "peak": temp + disinfect_flush.OVER_K,
        "goal": rule.need(run) if run else None, "since": _iso(run.get("ts")), "until": _iso(until),
        "cold": dhw_away.house_cold(eng),
        # dieser Termin entfällt, wenn die Desinfektion jetzt läuft
        "drops": rule.when(due) if due is not None and due.timestamp() - ts < rule.GAP_S else None,
        "last": None if not last.get("end") else {
            "label": rule.when(local(last["ts"])), "ok": last.get("ok"), "text": last.get("text"),
            "result": RESULTS.get(last.get("result"), last.get("result"))},
    }


async def start(eng, now: float | None = None) -> None:
    """Sofort einschalten. ``ValueError`` mit dem Grund, wenn es nicht geht oder Home Assistant es ablehnt."""
    ts, ctl = int(time.time() if now is None else now), eng.disinfect_control
    why = refusal(eng, ctl, ts)
    if why:
        raise ValueError(why)
    if not await ctl.start_now(ts) and not ctl.active():  # unklarer Ausgang: der Ablauf läuft, der Speicher entscheidet
        raise ValueError((ctl.state.get("last") or {}).get("text") or "nicht gestartet")


def routes(app, json_response: Callable) -> list[tuple[str, str, Callable]]:
    """(Methode, Pfad, Handler) für ``web.make_app``; ``app``: main.App."""

    def starting():
        if app.eng is not None and getattr(app.eng, "disinfect_control", None) is not None:
            return None
        return json_response({"ok": False, "error": f"HeatPilot startet noch ({app.status})"}, status=503)

    async def get(_req):
        return starting() or json_response(as_dict(app.eng))

    async def post(_req):
        if (wait := starting()) is not None:
            return wait
        try:
            await start(app.eng)
        except ValueError as err:
            return json_response({"ok": False, "error": str(err)}, status=409)
        return json_response({"ok": True, **as_dict(app.eng)})

    return [("GET", "/api/disinfect", get), ("POST", "/api/disinfect/start", post)]
