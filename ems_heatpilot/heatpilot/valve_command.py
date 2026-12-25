"""Stellbefehle an die Ventile (seit 0.80): senden, bestätigen lassen, wiederholen – der Zustand je Ventil.

Anlass (23.12.2026): Die Shelly TRV übernahmen 100 % nicht, auch nicht nach mehreren Versuchen von Hand. Sie schlafen
(Batterie, Zigbee), und Zigbee2MQTT schickt einen verlorenen Befehl an „Valve position“ nicht noch einmal. HeatPilot
sendete bis 0.79 einmal, wartete bis zu 15 min auf die Bestätigung, stellte in dieser Zeit nichts Weiteres und pausierte
das Ventil nach drei Verlusten 1 h.

Seit 0.80 gilt je Ventil:

* **Wiederholen, bis das Ventil den Wert zeigt** (±``CONFIRM_PCT``): ``CHECK_S`` nach jedem Senden geprüft und neu
  gesendet, ab dem ``FAST_TRIES``. Versuch alle ``SLOW_S`` (schont die Batterie) – ohne Ende und ohne Pause.
* **Meldung** nach ``FAIL_S`` ohne Bestätigung (einmal je Störung), erledigt mit der Bestätigung.
* **Ein neues Ziel wartet nicht** auf die Bestätigung des alten: Ab ``valve_pid.JUMP_PCT`` Unterschied geht es sofort hinaus,
  ein kleinerer Unterschied mit der nächsten Wiederholung.
* **„Manual mode“ muss an sein** (``manual_due``): Er ist die Ventilsteuerung des Shelly – ist er aus, regelt das
  Thermostat nach seiner eigenen Temperatur und verstellt das Ventil wieder. HeatPilot schaltet ihn ein, solange es
  den Raum über das Ventil führt, und wiederholt auch das. Eine Abweichung bei „Manual mode“ aus ist keine fremde Hand.
* **Anstoßen** (``nudge_due``, 0.80.6): Meldet ein Thermostat lange nichts Neues, sendet HeatPilot denselben Wert noch
  einmal, ``NUDGE_TRIES``-mal alle ``NUDGE_S``, danach alle ``NUDGE_SLOW_S``. Das Ventil bewegt sich nicht, das Thermostat
  wacht aber auf: Am 24.12.2026 meldete es 3 min nach einem Stellbefehl wieder seine Temperatur.
* ``hurry`` – ein Knopf in HeatPilot beendet „von Hand am Ventil“ und sendet sofort.

Zustand je Ventil (kv ``valve_pid.state``): ``last`` {ts, value, before}, ``check`` {due, since, tries, value, before,
failed}, ``recent`` (überholte Befehle – sie können verspätet zurückkommen), ``echo``, ``hold_until`` (fremde Hand),
``manual`` {due, tries} (Einschalten von „Manual mode“ läuft), ``nudge`` {due, tries} (Thermostat still).
"""

from __future__ import annotations

import logging
from typing import NamedTuple

from . import room_lead

log = logging.getLogger(__name__)

CONFIRM_PCT = 5     # so nah am Stellwert gilt er als angekommen; weiter weg nach der Bestätigung: fremde Hand
CHECK_S = 60        # so lange nach dem Senden prüfen, dann wiederholen
FAST_TRIES = 5      # so viele Versuche in diesem Abstand …
SLOW_S = 300        # … danach so oft
FAIL_S = 900        # so lange ohne Bestätigung: melden
NUDGE_S = 600       # Abstand beim Anstoßen eines stillen Thermostats …
NUDGE_TRIES = 3     # … so oft (also noch vor der Meldung „kein neuer Messwert“) …
NUDGE_SLOW_S = 3600  # … danach so oft
ARRIVE_S = 900      # so lange kann ein überholter Befehl noch verspätet zurückgemeldet werden


class Valve(NamedTuple):
    name: str
    valve_pos: str


def valves(room, st: dict):
    """(Ventil, Zustand) je Heizkörper eines Raums – ein PID pro Raum, aber Bestätigung und Handeingriff je Ventil.
    Bei Einzelventilen steht der Zustand direkt am Raum."""
    targets = room_lead.valve_targets(room)
    for eid in targets:
        if len(targets) == 1:
            yield Valve(room.name, eid), st
        else:
            yield Valve(f"{room.name} ({eid})", eid), st.setdefault("valves", {}).setdefault(eid, {})


def hold(st: dict) -> int:
    """Bis wann HeatPilot nach einem Handeingriff wartet (0 = gar nicht)."""
    return int(st.get("hold_until") or 0)


def near(current: float | None, value) -> bool:
    return current is not None and abs(current - value) <= CONFIRM_PCT


def sent(st: dict, value: int, before: float | None, now: float) -> None:
    """Nach einem erfolgreichen HA-Aufruf merken. Eine offene Prüfung läuft weiter (``since``, ``tries``) – auch mit
    einem neuen Ziel: Das Ventil hat seit damals nichts bestätigt."""
    previous, chk = st.get("last"), st.get("check") or {}
    recent = st.get("recent", [])
    if previous:
        recent = [*recent, {"ts": previous["ts"], "value": previous["value"]}]
    # nur andere Ziele behalten, Zeitfenster auch nach einem Neustart einhalten
    st["recent"] = [c for c in recent if c["value"] != value and 0 <= now - c["ts"] <= ARRIVE_S][-30:]
    st["last"] = {"ts": int(now), "value": value, "before": before}
    tries = int(chk.get("tries") or 0) + 1
    st["check"] = {"due": now + (CHECK_S if tries < FAST_TRIES else SLOW_S), "since": chk.get("since") or int(now),
                   "tries": tries, "value": value, "before": before}
    if chk.get("failed"):
        st["check"]["failed"] = True


def earlier(valve: Valve, st: dict, current: float | None, ts: int) -> bool:
    """Meldet das Ventil genau einen früheren Stellwert (überholter Befehl, verspätet angekommen)? Nur die gesendete
    ganze Prozentzahl zählt, ±``CONFIRM_PCT`` wäre hier zu großzügig."""
    if not any(0 <= ts - c["ts"] <= ARRIVE_S and c["value"] == current for c in st.get("recent", ())):
        return False
    echo = st.get("echo") or {}
    if echo.get("value") != current or st["last"]["ts"] > echo["ts"]:
        log.info("Ventil %s meldet früheres Ziel %.0f %% – keine Handpause", valve.name, current)
        st["echo"] = {"value": current, "ts": ts}
    return True


def manual_due(st: dict, state: str | None, ts: int) -> bool:
    """„Manual mode“ jetzt einschalten? Nur, wenn er „aus“ meldet, im selben Abstand wie die Stellbefehle."""
    if state != "off":
        st.pop("manual", None)
        return False
    return ts >= (st.get("manual") or {}).get("due", 0)


def manual_sent(st: dict, now: float) -> None:
    tries = int((st.get("manual") or {}).get("tries") or 0) + 1
    st["manual"] = {"due": now + (CHECK_S if tries < FAST_TRIES else SLOW_S), "tries": tries}


def nudge_due(st: dict, quiet: bool, ts: int) -> bool:
    """Ein stilles Thermostat jetzt anstoßen? Meldet es wieder, beginnt das Zählen von vorn."""
    if not quiet:
        st.pop("nudge", None)
        return False
    return ts >= (st.get("nudge") or {}).get("due", 0)


def nudged(st: dict, now: float) -> int:
    tries = int((st.get("nudge") or {}).get("tries") or 0) + 1
    st["nudge"] = {"due": now + (NUDGE_S if tries < NUDGE_TRIES else NUDGE_SLOW_S), "tries": tries}
    return tries


def hurry(st: dict) -> None:
    """Knopf in HeatPilot: „von Hand am Ventil“ beenden, ohne Abstand senden, eine offene Prüfung gleich wiederholen."""
    for saved in (st, *st.get("valves", {}).values()):
        saved.pop("hold_until", None)
        saved["urgent"] = True
        if saved.get("check"):
            saved["check"].update(due=0, tries=0)
        saved.pop("manual", None)


def migrate(state: dict) -> dict:
    """Zustand aus 0.79: Fehlerpausen und ihre Zähler gibt es nicht mehr. Ein nie bestätigter Stellwert wird vergessen –
    sonst sähe die alte Stellung wie eine fremde Hand aus."""
    for room in (state.get("rooms") or {}).values():
        for saved in (room, *(room.get("valves") or {}).values()):
            saved.pop("pause_until", None)
            saved.pop("fails", None)
            old_check = saved.get("check") and "since" not in saved["check"]
            if old_check or (saved.get("last") or {}).get("failed"):
                for key in ("check", "last"):
                    saved.pop(key, None)
    return state
