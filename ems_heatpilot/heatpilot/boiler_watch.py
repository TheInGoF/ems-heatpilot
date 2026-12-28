"""Weg B (seit 0.41): fremde Schreiber, Pause, Sperre, Abweisungen – und die Meldungen dazu.

``BoilerWatch`` ist ein Mixin für ``boiler_control.BoilerControl`` (wie ``boiler_status`` für die Anzeige): Es braucht
dessen ``state``, ``notifier``, ``eng``, ``paused``, ``_ch``, ``_log``, ``_save`` und schreibt selbst nichts am Kessel.

* ``_watch`` – fremden Schreiber erkennen: Ein Wert ist anders als zuletzt gesehen, ohne dass HeatPilot schrieb.
  Änderungen in **einem** Schritt (Vorlauf-Soll und Heizbetrieb zugleich) zählen als **ein** Ereignis; 2 Ereignisse
  in 1 h → Pause bis „wieder einschalten“.
* ``_rejected`` – ``Control`` weist einen Schreibvorgang ab (Schutzregel, z. B. Grenze der Entität): Hinweis, nach
  ``REJECT_NOTE_S`` Meldung; erledigt, sobald 5 min nichts mehr abgewiesen wurde.
* ``_blocked_note`` – nach dem ersten Schreiben 15 min gesperrt (EMS-ESP antwortet nicht, Regler wieder dran): Meldung.
* ``_dropped`` – der Kessel verwirft das Vorlauf-Soll gleich wieder (zeigt seinen Ruhewert): einzeln normal, hält es
  ``IGNORE_NOTE_S`` an, ohne dass ein Wert übernommen wurde, heizt er nicht (Störung, zu wenig Wasser) – Meldung mit
  Anlagendruck und Kesselstatus (seit 0.76, Anlass: 21.11.2026, 6 h ohne Heizen und ohne Hinweis).
* ``_program_over`` – die Desinfektion ist fertig, ihr Schalter steht aber noch an (seit 0.84.7).
* ``_settle`` – Meldungen abgleichen (Schalter nicht „heatpilot“, Pause aufgehoben, seit 1 h nichts Fremdes).
"""

from __future__ import annotations

import logging
import time

from . import boiler_health
from . import boiler_rule as br
from .boiler_entity import boiler_top
from .boiler_rule import CHECK_TOL_K, FOREIGN_MAX, FOREIGN_WINDOW_S, HINT_S, PUMP_FLOW, shown
from .boiler_status import ACT_FOREIGN, ACT_PAUSE, ACT_RESUME

log = logging.getLogger(__name__)

# Schlüssel der Meldungen (notify.Notifier)
K_FAIL, K_PAUSED, K_FOREIGN, K_BLOCKED = "boiler_write_failed", "boiler_paused", "boiler_foreign", "boiler_blocked"
K_REJECTED, K_BLIND, K_IGNORED = "boiler_rejected", "boiler_blind", "boiler_ignored"
BLOCKED_NOTE_S = 900   # gesperrt, nachdem HeatPilot schon geschrieben hat: nach so langer Zeit melden
REJECT_NOTE_S = 900    # Control weist ab: nach so langer Zeit melden …
REJECT_CLEAR_S = 300   # … erledigt, wenn so lange nichts mehr abgewiesen wurde
IGNORE_NOTE_S = 900    # 0.76: Kessel verwirft das Vorlauf-Soll so lange, ohne eines zu übernehmen: melden …
DHW_JUMP_K = 5         # 0.49.3: so weit über dem eigenen Vorlauf-Soll gilt ein Kessel-Soll als Lade-Soll
IGNORE_GAP_S = 300     # … ein Verwerfen zählt zur selben Folge, wenn das letzte höchstens so lange her ist


def same(what: str, a, b) -> bool:
    """Gleicher Wert am Kessel: Vorlauf ±0,5 K, Heizbetrieb gleich; unbekannt ist nie gleich. Seit 0.47.4 gelten zwei
    Vorlauf-Soll bis ``PUMP_FLOW`` als gleich: Der Kessel meldet „kein Wärmebedarf“ selbst als eigenen Wert (z. B. 7 °C
    statt der geschriebenen 20 °C) – das ist kein anderer Schreiber."""
    if a is None or b is None:
        return False
    if what == "flow" and float(a) <= PUMP_FLOW + CHECK_TOL_K and float(b) <= PUMP_FLOW + CHECK_TOL_K:
        return True
    return abs(float(a) - float(b)) <= CHECK_TOL_K if what == "flow" else bool(a) == bool(b)


def forget_rest_drops(st: dict) -> None:
    """Fremde Änderungen aus der Zeit vor 0.48.1 vergessen (seit 0.49.1): Damals zählte der Rückfall des Kessels auf
    seinen Ruhewert (Vorlauf-Soll 7 °C) noch als fremder Schreiber – heute nicht mehr, der Hinweis bliebe sonst 24 h
    stehen. Erkannt an der letzten fremden Änderung; mit ihr gehen die Zeitpunkte bis dahin."""
    last = st.get("foreign_last")
    if last and last.get("what") == "flow" and last.get("to") is not None and float(last["to"]) <= PUMP_FLOW + CHECK_TOL_K:
        st.pop("foreign_last")
        st["foreign"] = [t for t in st.get("foreign") or [] if t > last["ts"]]


class BoilerWatch:
    """Überwachungs-Teil von ``BoilerControl`` (siehe Modulbeschreibung)."""

    # -------------------------------------------------------------- fremde Schreiber, Wächter
    def _watch(self, ts: int, cur: dict, charging: bool, blocked: str | None) -> None:
        """Fremden Schreiber erkennen: ein Wert anders als zuletzt gesehen, ohne dass HeatPilot schrieb. Zurück auf
        den eigenen Wert ist nicht fremd, ebenso der Rückfall des Kessels auf seine Heiztemperatur (0.80.2, z. B. 53 °C
        am Drehregler, wenn EMS-ESP neu startet); gesperrt (Regler am Bus …) zählt nichts, der Bezug beginnt danach neu."""
        changes, top = [], boiler_top(self.eng)
        for what in ("flow", "heating"):
            ch = self._ch(what)
            seen = ch.get("seen")
            if blocked:
                ch.pop("seen", None)
                continue
            if cur[what] is not None:
                ch["seen"] = cur[what]
            if (cur[what] is None or seen is None or ch.get("check") or self.paused()
                    or charging or same(what, cur[what], seen)  # 0.57: Ladung schaltet auch den Heizbetrieb
                    or (what == "flow" and float(cur[what]) <= PUMP_FLOW + CHECK_TOL_K)):  # 0.48.1: verworfen
                continue
            last = ch.get("last")
            if (last and same(what, cur[what], last["value"])) or (what == "flow" and same(what, cur[what], top)):
                continue
            changes.append((what, seen, cur[what]))
        if changes:
            self._foreign(ts, changes)

    def _foreign(self, ts: int, changes: list[tuple]) -> None:
        """Fremde Änderungen eines Schritts: ein Ereignis (auch wenn Vorlauf-Soll und Heizbetrieb zugleich), je Wert
        eine Zeile im Protokoll, eine Meldung; ab ``FOREIGN_MAX`` Ereignissen in 1 h Pause."""
        st = self.state
        st["foreign"] = [t for t in st.get("foreign") or [] if t > ts - HINT_S] + [ts]
        what, seen, now_value = changes[0]
        st["foreign_last"] = {"ts": ts, "what": what, "from": seen, "to": now_value}
        texts = []
        for what, seen, now_value in changes:
            change = f"{br.LABELS[what]} von außen geändert: {shown(what, seen)} → {shown(what, now_value)}"
            texts.append(change)
            self._log(ts, ACT_FOREIGN, now_value if what == "flow" else int(bool(now_value)),
                      f"{change} – anderer Schreiber aktiv")
        self._notify(K_FOREIGN, f"Kessel: {'; '.join(texts)} – Regler noch am Bus oder eine Automation?", ts)
        recent = [t for t in st["foreign"] if t > ts - FOREIGN_WINDOW_S and t > st.get("resumed", 0)]
        if len(recent) >= FOREIGN_MAX:
            self._pause(ts, f"{FOREIGN_MAX} fremde Änderungen in 1 h",
                        f"Kessel: {len(recent)}× in 1 h von außen geändert – Kessel über HeatPilot pausiert, damit "
                        "nicht gegeneinander geschrieben wird. Regler noch am Bus oder eine Automation? Danach in "
                        "HeatPilot wieder einschalten")

    # -------------------------------------------------------------- Pause
    def _pause(self, ts: int, reason: str, text: str) -> None:
        if self.state.get("paused"):
            return
        self.state["paused"] = {"ts": ts, "reason": reason}
        self.pending = []
        self._log(ts, ACT_PAUSE, None, f"Kessel über HeatPilot pausiert: {reason}")
        self._notify(K_PAUSED, text, ts)

    def resume(self, ts: int | None = None) -> bool:
        """„Wieder einschalten“ – nur bei bestehender Pause (sonst False, nichts geändert): Pause aufheben,
        Fehlschläge zurück, fremde Änderungen ab jetzt neu zählen. True, wenn pausiert war."""
        st = self.state
        was = st.get("paused")
        if not was:
            return False
        ts = int(time.time()) if ts is None else int(ts)
        st.pop("paused")
        st["fails"], st["resumed"] = 0, ts
        for what in ("flow", "heating"):
            self._ch(what).pop("seen", None)
        self._log(ts, ACT_RESUME, None, f"Kessel über HeatPilot wieder eingeschaltet (pausiert wegen: {was['reason']})")
        if self.notifier is not None:
            for key in (K_PAUSED, K_FOREIGN):
                self.notifier.solved(key, ts=ts, quiet=True)
        self._save()
        return True

    # -------------------------------------------------------------- gesperrt, abgewiesen
    def _blocked_note(self, ts: int, blocked: str | None) -> None:
        """Hat HeatPilot schon geschrieben und ist das Schreiben seit 15 min gesperrt (EMS-ESP antwortet nicht, Regler
        wieder angeschlossen …), wird es gemeldet – der Kessel behält solange den letzten Wert."""
        st, n = self.state, self.notifier
        if not blocked:
            if st.pop("blocked_since", None) is not None and n is not None:
                n.solved(K_BLOCKED, "Kessel über HeatPilot schreibt wieder", ts)
            return
        if not any((self._ch(w).get("last") or {}).get("ts", 0) >= st.get("since", 0) for w in ("flow", "heating")):
            return  # in diesem Einschalten noch nichts geschrieben (z. B. Regler noch dran): nur Hinweis
        since = st.setdefault("blocked_since", ts)
        if ts - since >= BLOCKED_NOTE_S:
            kept = (self._ch("flow").get("last") or {}).get("value")
            self._notify(K_BLOCKED, f"Kessel über HeatPilot schreibt seit {BLOCKED_NOTE_S // 60} min nicht: {blocked}"
                                    f" – der Kessel behält {f'{kept} °C' if kept is not None else 'den letzten Wert'}",
                         ts)

    def _rejected(self, ts: int, what: str, value, err: Exception) -> None:
        """``Control`` hat den Schreibvorgang abgewiesen (Schutzregel): kein Fehlschlag, aber Hinweis – der Kessel
        behält seinen Wert. Bleibt es dabei, kommt nach ``REJECT_NOTE_S`` eine Meldung."""
        rej = self.state.get("rejected")
        first = rej is None or rej.get("what") != what
        since = ts if first else rej["ts"]
        self.state["rejected"] = {"ts": since, "last": ts, "what": what, "value": value, "text": str(err)}
        (log.warning if first else log.debug)("Kessel über HeatPilot: %s %s abgewiesen – %s", br.LABELS[what],
                                              shown(what, value), err)

    def _rejected_note(self, ts: int) -> None:
        """Abweisung erledigt (seit ``REJECT_CLEAR_S`` keine mehr) bzw. seit ``REJECT_NOTE_S`` anhaltend: melden."""
        rej = self.state.get("rejected")
        if rej and ts - rej["last"] > REJECT_CLEAR_S:
            self.state.pop("rejected")
            rej = None
        if not rej:  # auch nach einem gelungenen Schreiben (``_write`` räumt ``rejected`` ab)
            if self.notifier is not None:
                self.notifier.solved(K_REJECTED, "Kessel: HeatPilot schreibt wieder", ts)
        elif ts - rej["ts"] >= REJECT_NOTE_S:
            self._notify(K_REJECTED, f"Kessel: {br.LABELS[rej['what']]} {shown(rej['what'], rej['value'])} wird seit "
                                     f"{REJECT_NOTE_S // 60} min abgewiesen ({rej['text']}) – bitte prüfen", ts)

    # -------------------------------------------------------------- Kessel verwirft das Soll
    def _dropped(self, ts: int, value) -> None:
        """Der Kessel hat das Vorlauf-Soll schon wieder verworfen (kein Fehlschlag, es wird neu geschrieben). Seit
        ``IGNORE_NOTE_S`` ohne ein übernommenes Soll: Protokoll, Warnung, Meldung – mit Druck und Kesselstatus."""
        st = self.state
        d = st.get("dropped")
        if d is None or ts - d["last"] > IGNORE_GAP_S:
            d = st["dropped"] = {"since": ts, "n": 0}
        d["n"], d["last"], d["value"] = d["n"] + 1, ts, value
        mins = (ts - d["since"]) // 60
        if ts - d["since"] < IGNORE_NOTE_S:
            return
        plant = boiler_health.plant_text(self.eng)
        text = (f"Kessel nimmt das Vorlauf-Soll ({value} °C) seit {mins} min nicht an und heizt nicht – {plant}. "
                "Kessel gestört oder gesperrt? Display ablesen, ggf. entstören bzw. Wasser nachfüllen")
        if not d.get("noted"):
            d["noted"] = ts
            log.warning("Kessel über HeatPilot: %s", text)
            self.store.add_boiler_event(ts, "ignored", None, value, text)  # Anlagen-Protokoll (boiler_health)
        self._notify(K_IGNORED, text, ts)

    def _dropped_clear(self, ts: int, value) -> None:
        """Ein Soll wurde übernommen: die Folge ist vorbei; war sie gemeldet, „wieder in Ordnung“."""
        d = self.state.pop("dropped", None)
        if d and d.get("noted"):
            mins = round((ts - d["since"]) / 60)
            log.info("Kessel über HeatPilot: Kessel nimmt das Vorlauf-Soll wieder an (nach %d min)", mins)
            if self.notifier is not None:
                self.notifier.solved(K_IGNORED, f"Kessel nimmt das Vorlauf-Soll wieder an ({value} °C, nach {mins} min)",
                                     ts)

    # -------------------------------------------------------------- Ende der Desinfektion
    def _program_over(self, special: bool, active: int | None) -> bool:
        """Ist das Programm des Kessels fertig, obwohl die Sonderladung (``special``) noch als laufend gilt? Der Schalter
        „Desinfizieren“ bleibt eine volle Stunde an (acht Termine im Log), das Programm brauchte 33 bzw. 48 min – bis
        dahin fehlte den Räumen die Wärme. Fertig: Der Kessel hat geladen (``active``), meldet jetzt „lädt nicht“ und sein
        Vorlauf-Soll steht auf dem Ruhewert. Lädt er wieder oder zeigt er ein Lade-Soll, läuft es weiter. Ohne
        „lädt“-Meldung zählt der Schalter wie bisher."""
        st, flow = self.state, self.current("flow")
        if not special:
            st.pop("program", None)
        elif active == 1:
            st["program"] = "läuft"
        elif st.get("program") == "läuft" and active == 0 and flow is not None and flow <= PUMP_FLOW + CHECK_TOL_K:
            st["program"] = "fertig"
        elif st.get("program") == "fertig" and flow is not None:
            last = (self._ch("flow").get("last") or {}).get("value")
            if flow >= (self.eng.cfg.max_flow_temp if last is None else last) + DHW_JUMP_K:
                st["program"] = "läuft"
        return st.get("program") == "fertig"

    # -------------------------------------------------------------- Meldungen
    def _settle(self, ts: int) -> None:
        """Meldungen abgleichen: ohne „heatpilot“ alle still schließen, Pause aufgehoben → still, seit 1 h keine
        fremde Änderung → „wieder in Ordnung“; der Eingriff des Wächters nach 1 h still."""
        n = self.notifier
        if n is None:
            return
        if self.mode != "heatpilot":
            self.state.pop("dropped", None)
            n.settle("boiler_", {}, ts)
            return
        if not self.paused():
            n.solved(K_PAUSED, ts=ts, quiet=True)
        if not any(t > ts - FOREIGN_WINDOW_S for t in self.state.get("foreign") or []):
            n.solved(K_FOREIGN, "Kessel: seit 1 h keine fremden Änderungen mehr", ts)

    def _notify(self, key: str, text: str, ts: int) -> None:
        if self.notifier is not None:
            self.notifier.problem(key, text, ts)
