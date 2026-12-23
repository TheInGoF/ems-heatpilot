"""Heizsperre (seit 0.77): was das Heizen ganz verhindert – als schwerer Fehler oben auf jeder Seite, mit Ursache,
Abhilfe und Knopf, und als Meldung aufs Handy.

Anlass (07.12.2026): In EMS-ESP war „Heizen abschalten“ (``heatingoff``/``forceheatingoff``) an. EMS-ESP hält den
Kessel dann aus (es schickt laufend das Vorlauf-Soll 0) und HeatPilot schreibt nicht (``boiler_entity.write_problems``).
Die Oberfläche zeigte nur „Kessel: gesperrt“ mit orangem Punkt unter Übersicht → Status, ein Knopf zum Einschalten
fehlte, eine Meldung kam nur, wenn HeatPilot vorher schon geschrieben hatte. HeatPilot selbst schaltet „Heizen
abschalten“ nie ein (``Control`` lässt auf diese Entität nur ``turn_off`` zu).

* ``alerts`` – die schweren Fehler jetzt, je {key, title, cause, fix, action, since}:
  ``heat_off`` „Heizen ist abgeschaltet“ (mit ``action`` „heat_on“ = Knopf „Heizen einschalten“, wenn es den Schalter
  in Home Assistant gibt), ``fault`` „Kessel gestört“ (``boiler_health``), ``ignored`` „Kessel heizt nicht“ (nimmt
  das Vorlauf-Soll seit 15 min nicht an, ``boiler_watch``) und ``water`` „Zu wenig Wasser“ (Anlagendruck unter
  0,8 bar seit 10 min). Die letzten drei melden ihre Teile schon selbst; hier stehen sie zusätzlich oben.
* ``step`` – im 30-s-Takt: „Heizen abschalten“ seit ``HOLD_S`` an → Anlagen-Protokoll (mit Herkunft: von Hand in Home
  Assistant, Automation oder EMS-ESP selbst) und Meldung ``heat_stop_off``; wieder aus → Protokoll, „wieder an“.
* ``release`` – Knopf „Heizen einschalten“: ``Control.release_heating_off`` (``switch.turn_off`` auf die eine
  Entität, ``check_call``) – nur auf Knopfdruck, nie von selbst.
* ``routes`` – ``GET api/heat_stop`` (die Fehler) und ``POST api/heat_stop/release`` (der Knopf).
"""

from __future__ import annotations

import logging
import time
from typing import Callable

from . import boiler_health
from . import entity_guard as eg
from .discovery_roles import BOILER_ROLES
from .values import flag, local, num

log = logging.getLogger(__name__)

ROLE = "heating_off"
KV = "heat_stop.state"
K_OFF = "heat_stop_off"     # Schlüssel der Meldung (notify.Notifier)
ACT_RELEASE = "heat_release"  # Zeile im Protokoll (control_log), Kessel
HOLD_S = 60                 # so lange muss „Heizen abschalten“ an sein, bevor es gemeldet wird
NAMES = tuple(n.lower() for n in BOILER_ROLES[ROLE])
NO_ENTITY = ("„Heizen abschalten“ gibt es in Home Assistant nicht als Schalter – in EMS-ESP ausschalten "
             "(Weboberfläche → Geräte → Kessel → „Heizen abschalten“)")
BY_HAND, BY_AUTOMATION = "von Hand in Home Assistant", "von einer Automation in Home Assistant"
BY_EMS = ("nicht über Home Assistant: in EMS-ESP selbst, z. B. Startwert nach einem Neustart, "
          "oder vom Regler (Sommerbetrieb)")


# ------------------------------------------------------------------ Zustand
def entity(found, states: dict) -> str | None:
    """Der Schalter „Heizen abschalten“ in Home Assistant (erkannt oder am Namen) – nur ``switch``."""
    return eg.suggest(found, states, ROLE, "switch")


def is_off(eng) -> bool:
    """Ist „Heizen abschalten“ an (EMS-ESP direkt, sonst Home Assistant)?"""
    return flag(eng._boiler(ROLE)) == 1


def who(state: dict | None) -> str:
    """Wer hat geschaltet – aus dem Kontext des Zustands in Home Assistant (Nutzer, Automation, sonst EMS-ESP)."""
    ctx = (state or {}).get("context") or {}
    if ctx.get("user_id"):
        return BY_HAND
    if ctx.get("parent_id"):
        return BY_AUTOMATION
    return BY_EMS


def _since(eng, ent: str | None, st: dict) -> str | None:
    """Seit wann an: ``last_changed`` des Schalters, sonst der erste Takt, in dem HeatPilot es sah (ISO)."""
    state = eng.states.get(ent) if ent else None
    if state and state.get("state") == "on" and state.get("last_changed"):
        return str(state["last_changed"])
    return local(st["since"]).isoformat() if st.get("since") else None


# ------------------------------------------------------------------ schwere Fehler
def _heat_off(eng) -> dict | None:
    if not is_off(eng):
        return None
    ent = entity(eng.found, eng.states)
    st = eng.store.get(KV) or {}
    by = st.get("by") or who(eng.states.get(ent) if ent else None)
    fix = ("„Heizen einschalten“ drücken – HeatPilot schaltet „Heizen abschalten“ aus, " + _who_leads(eng) +
           " Schaltet es sich wieder ein: Automation, Startwert in EMS-ESP bzw. Sommer/Winter am Regler prüfen"
           if ent else NO_ENTITY)
    return {"key": "heat_off", "title": "Heizen ist abgeschaltet – kein Raum wird warm",
            "cause": f"In EMS-ESP ist „Heizen abschalten“ an ({by}). EMS-ESP hält den Kessel aus und überschreibt jedes "
                     "Vorlauf-Soll; HeatPilot schreibt den Kessel solange nicht.",
            "fix": fix, "action": "heat_on" if ent else None, "since": _since(eng, ent, st)}


def _plant(eng) -> list[dict]:
    """Störung, Kessel nimmt das Soll nicht an, Wassermangel – aus ``boiler_health`` und ``boiler_control``."""
    out, health = [], getattr(eng, "boiler_health", None)
    hs = health.state if health is not None else {}
    fault, press = hs.get("fault"), num(eng._boiler("sys_press"))
    if fault:
        out.append({"key": "fault", "title": f"Kessel gestört ({fault['code']}" +
                    (f", {fault['nr']}" if fault.get("nr") else "") + ") – er heizt nicht",
                    "cause": f"Der Kessel meldet eine Störung bzw. Sperre. {boiler_health.plant_text(eng)}.",
                    "fix": "Am Kessel das Display ablesen, entstören (Reset-Taste) bzw. Wasser nachfüllen; kommt die "
                           "Störung wieder, den Heizungsbauer rufen.",
                    "action": None, "since": local(fault["ts"]).isoformat()})
    bc = getattr(eng, "boiler_control", None)
    dropped = (bc.state.get("dropped") or {}) if bc is not None else {}
    if dropped.get("noted") and not fault and bc.mode == "heatpilot":
        out.append({"key": "ignored", "title": "Kessel heizt nicht – er nimmt das Vorlauf-Soll nicht an",
                    "cause": f"HeatPilot schreibt das Vorlauf-Soll, der Kessel verwirft es seit mindestens 15 min. "
                             f"{boiler_health.plant_text(eng)}.",
                    "fix": "Kessel gestört oder gesperrt? Display ablesen, ggf. entstören bzw. Wasser nachfüllen.",
                    "action": None, "since": local(dropped["since"]).isoformat()})
    if press is not None and press < boiler_health.PRESS_CRIT and hs.get("low_event"):
        out.append({"key": "water", "title": "Zu wenig Wasser in der Heizung – der Kessel schaltet gleich ab",
                    "cause": f"Anlagendruck {boiler_health.bar(press)}, unter {boiler_health.bar(boiler_health.PRESS_CRIT)}"
                             " – bei Wassermangel sperrt der Kessel.",
                    "fix": "Heizungswasser nachfüllen (kalte Anlage, Pumpe aus: etwa 1,5 bar); sinkt der Druck immer "
                           "wieder, Heizungsbauer: Ausdehnungsgefäß, Sicherheitsventil, Entlüfter prüfen.",
                    "action": "fill", "since": local(hs["low_event"]).isoformat()})
    return out


def alerts(eng) -> list[dict]:
    """Die schweren Fehler jetzt – leer, wenn das Heizen möglich ist. Nie ein Fehler beim Lesen."""
    if eng is None:
        return []
    try:
        return [a for a in (_heat_off(eng),) if a] + _plant(eng)
    except Exception:  # noqa: BLE001 – die Anzeige darf nie an einem fehlenden Wert scheitern
        log.exception("Heizsperre: Fehler nicht lesbar")
        return []


# ------------------------------------------------------------------ Takt
def step(eng, now: float | None = None) -> None:
    """Im 30-s-Takt: „Heizen abschalten“ an seit ``HOLD_S`` → Protokoll und Meldung, wieder aus → „wieder an“."""
    ts = int(time.time() if now is None else now)
    old = eng.store.get(KV) or {}
    st, off, n = dict(old), flag(eng._boiler(ROLE)), getattr(eng, "notifier", None)
    if off == 1:
        since = st.setdefault("since", ts)
        if ts - since >= HOLD_S and not st.get("noted"):
            ent = entity(eng.found, eng.states)
            st["noted"], st["by"] = ts, who(eng.states.get(ent) if ent else None)
            text = (f"Heizen ist abgeschaltet – in EMS-ESP ist „Heizen abschalten“ an ({st['by']}), kein Raum wird "
                    "warm. In HeatPilot oben „Heizen einschalten“ drücken")
            eng.store.add_boiler_event(since, "heat_off", None, None, f"„Heizen abschalten“ an – {st['by']}")
            log.warning("Heizsperre: %s", text)
            if n is not None:
                n.problem(K_OFF, text, ts)
    elif off == 0 and st:
        if st.get("noted"):
            mins = max(1, round((ts - st["since"]) / 60))
            text = f"Heizen wieder eingeschaltet – „Heizen abschalten“ war {mins} min an"
            eng.store.add_boiler_event(ts, "heat_on", None, None, text)
            log.info("Heizsperre: %s", text)
            if n is not None:
                n.solved(K_OFF, text, ts)
        st = {}
    if st != old:
        eng.store.put(KV, st)


# ------------------------------------------------------------------ Knopf
def check_call(entity_id: str, allowed: str | None, service: str, data: dict, state: dict | None) -> None:
    """Letzte Prüfung in ``Control``: nur die eine Entität „Heizen abschalten“ (Name passt), nur ``turn_off``, ohne
    Daten, verfügbar – alles andere hart abgewiesen."""
    obj = entity_id.split(".", 1)[-1].lower()
    if entity_id != allowed or not entity_id.startswith("switch.") or not obj.endswith(NAMES):
        raise PermissionError(f"switch auf {entity_id} ist gesperrt – nur „Heizen abschalten“")
    if service != "turn_off" or data:
        raise PermissionError(f"switch.{service} auf {entity_id} ist gesperrt – „Heizen abschalten“ nur ausschalten")
    if problem := eg.state_problem(entity_id, state):
        raise PermissionError(f"{problem} – gesperrt")


async def release(app) -> dict:
    """Knopf „Heizen einschalten“: „Heizen abschalten“ ausschalten (Protokoll, Anlagen-Protokoll). ValueError mit
    Grund, wenn es nichts zu tun gibt; PermissionError, wenn es nicht geht."""
    eng, ctl = app.eng, app.control
    ent = getattr(ctl, "release_entity", None)
    if not ent:
        raise PermissionError(NO_ENTITY)
    if (eng.states.get(ent) or {}).get("state") == "off" and not is_off(eng):
        raise ValueError("„Heizen abschalten“ ist schon aus – das Heizen ist eingeschaltet")
    await ctl.release_heating_off("Knopf „Heizen einschalten“")
    eng.store.add_boiler_event(int(time.time()), "heat_release", None, None,
                               "Knopf „Heizen einschalten“: „Heizen abschalten“ ausgeschaltet")
    log.info("Heizsperre: Knopf „Heizen einschalten“ – %s ausgeschaltet", ent)
    return {"note": "„Heizen abschalten“ ist aus – " + _who_leads(eng)}


def _who_leads(eng) -> str:
    """Wer den Kessel danach führt: HeatPilot nur mit „Kessel über HeatPilot“, sonst der Kessel selbst bzw. der
    Regler – ohne Regler mit seiner eigenen Heiztemperatur (Obergrenze in EMS-ESP, ab Werk oft 90 °C)."""
    if getattr(getattr(eng, "boiler_control", None), "mode", None) == "heatpilot":
        return "HeatPilot führt den Kessel im nächsten Schritt (höchstens 30 s)."
    return ("der Kessel heizt gleich (höchstens 30 s) – ohne „Kessel über HeatPilot“ nach Regler bzw. seiner eigenen "
            "Heiztemperatur in EMS-ESP (Obergrenze, oft 90 °C; bei Fußbodenheizung dort senken).")


def routes(app, json_response: Callable) -> list[tuple[str, str, Callable]]:
    """(Methode, Pfad, Handler) für ``web.make_app``; ``app``: main.App."""

    async def get(_req):
        return json_response({"alerts": alerts(app.eng)})

    async def post(_req):
        if app.eng is None or app.control is None:
            return json_response({"ok": False, "error": f"HeatPilot startet noch ({app.status})"}, status=503)
        try:
            res = await release(app)
        except ValueError as err:
            return json_response({"ok": False, "error": str(err), "alerts": alerts(app.eng)}, status=409)
        except PermissionError as err:
            return json_response({"ok": False, "error": str(err), "alerts": alerts(app.eng)}, status=400)
        except Exception as err:  # noqa: BLE001 – Home Assistant hat abgelehnt oder antwortet nicht
            log.warning("Heizsperre: „Heizen abschalten“ nicht ausgeschaltet – %s", err)
            return json_response({"ok": False, "error": f"Home Assistant: {err or type(err).__name__}",
                                  "alerts": alerts(app.eng)}, status=502)
        return json_response({"ok": True, **res, "alerts": alerts(app.eng)})

    return [("GET", "/api/heat_stop", get), ("POST", "/api/heat_stop/release", post)]
