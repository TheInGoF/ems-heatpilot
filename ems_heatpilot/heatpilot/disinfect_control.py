"""Desinfektion auslösen (seit 0.42): zum Termin einschalten, danach nur noch den Speicher beobachten.

Wann HeatPilot schalten darf, steht in ``disinfect_rule`` (Termin, Warmwasser-Soll „HeatPilot setzt“, kein Regler am
Bus, keine Pause von Weg W; Schalter tauglich – ``disinfect_entity``). Geschrieben wird nur über
``Control.start_disinfect`` (``switch.turn_on`` auf die eine Entität); EMS-ESP bleibt nur lesend. Der Schalter ist ein
**Taster** (seit 0.74.1): Er rastet ein, der Kessel heizt und setzt ihn am Ende seines Programms selbst zurück –
HeatPilot schaltet nur ein, prüft den Schalter nicht und schaltet ihn nie aus.

Je Schritt (30-s-Takt von ``main.disinfect_step``: ``plan``, danach ``apply``):

1. **Fällig** (``disinfect_rule.due``): Termin begonnen, höchstens 12 h her, noch nicht erledigt. Macht ein Regler am
   Bus die Desinfektion (frisch gemeldet), ist der Termin damit erledigt (nichts geschaltet). Im Trockenlauf steht
   „würde Desinfektion starten“ im Protokoll. Bei „HeatPilot setzt“ wird eingeschaltet – nur ohne Hindernis; sonst
   wartet der Termin (Grund in der Anzeige) bis 12 h nach dem Beginn. Ein Termin gilt mit dem Einschalten als erledigt,
   auch wenn es scheitert: höchstens einmal ausgelöst, auch nach einem Neustart (Zustand in kv
   ``disinfect_control.state``). Gelang in den letzten 3 Tagen schon eine – auch mit dem Knopf „Jetzt desinfizieren“
   (``start_now``, seit 0.85) –, wird er übersprungen (``too_soon``).
2. **Verpasst** (``disinfect_rule.missed``): Lief HeatPilot länger als 12 h nach dem Termin nicht bzw. war es so lange
   gesperrt: Meldung „Desinfektion … verpasst“, dann gilt der nächste Termin.
3. **Leeres Haus** (seit 0.82, ``dhw_away``): Ist niemand da und keine Ankunft in Sicht, wird ein fälliger Termin
   ausgesetzt und vorgemerkt (``owed``). Sobald jemand da und wach ist, holt HeatPilot ihn nach – mit
   Mitteilung, weil das Wasser dann außer der Reihe heiß wird. Lief inzwischen eine Desinfektion, entfällt das.
   Danach folgt die Spülphase für die Leitungen (seit 0.83, ``disinfect_flush``).
   **Räume zuerst** (seit 0.84.7, ``dhw_away.rooms_first``): Ist das Haus noch kalt, wartet jeder Termin darauf. Wer
   nicht warten will, drückt „Jetzt desinfizieren“.
4. **Beobachten** vom Einschalten an: Erreicht der Speicher die Desinfektionstemperatur − 3 K, ist sie gelungen (lag
   er schon beim Einschalten darüber, erst die volle Temperatur); sonst nach Ladedauer laut Modell + 60 min ein
   Fehlschlag mit Meldung (``K_FAIL``, Problem-Sensor). Der nächste Erfolg meldet „wieder in Ordnung“. Scheitert schon
   das Einschalten (gesperrt, Fehler von Home Assistant), ist das der Fehlschlag; ist sein Ausgang unklar
   (Zeitüberlauf), entscheidet ebenso der Speicher.

Solange ein Ablauf läuft (``active``: vom Einschalten bis zum Ergebnis), lassen Weg W (Speicher-Soll) und Weg B
(Vorlauf-Soll) den Kessel in Ruhe – ``dhw_control.special_running`` fragt das, danach den Schalter selbst, solange der
Kessel desinfiziert. Wird Weg W umgestellt, bricht der Ablauf ab (der Kessel beendet die Desinfektion selbst). Ein
gescheiterter Termin zählt im Warmwasser-Modell nicht mehr (``triggered``). Die Anzeige steht in ``disinfect_status``.
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from datetime import datetime

from . import dhw_away, disinfect_flush
from . import disinfect_rule as rule
from .dhw_rule import EMS_FRESH_S, _c
from .discovery_roles import BOILER_ROLES
from .disinfect_status import ACT_ABORT, ACT_DONE, ACT_DRY, ACT_FAIL, ACT_MISSED, ACT_SKIP, LOG_ROOM, DisinfectStatus
from .values import local, num

log = logging.getLogger(__name__)

KV = "disinfect_control.state"
# Schlüssel der Meldungen (notify.Notifier) – Anfang „disinfect_“ (``settle`` schließt alle anderen still)
K_FAIL, K_MISSED = "disinfect_failed", "disinfect_missed"
N_LATE = "disinfect_late"  # Mitteilung ohne Problem: Termin wird nachgeholt bzw. wartet dafür auf warme Räume


def _err(err: Exception) -> str:
    """Fehlertext für Meldung und Protokoll – nie leer (ein Zeitüberlauf hat oft keinen Text)."""
    text = str(err).strip()
    if text:
        return text
    return "Zeitüberlauf" if isinstance(err, (asyncio.TimeoutError, TimeoutError)) else type(err).__name__


class DisinfectControl(DisinfectStatus):
    """Zustand des Auslösens (erledigte Termine, laufender Ablauf, letztes Ergebnis) und der Schritt dazu."""

    def __init__(self, eng, control=None, notifier=None, entity: tuple = (None, None),
                 carry: DisinfectControl | None = None) -> None:
        """``entity``: (Entität, Herkunft) aus ``disinfect_entity.target`` – dieselbe bekommt ``Control``. ``carry``:
        Instanz vor einem Neuaufbau, ihr Zustand geht über."""
        self.eng, self.control, self.notifier = eng, control, notifier
        self.store = eng.store
        self.entity_id, self.entity_source = entity
        self.state: dict = carry.state if carry is not None else dict(self.store.get(KV) or {})
        self.pending: str | None = None  # Kennung des Termins (bzw. ``disinfect_flush.PENDING``) zum Einschalten
        self.planned_ts: int | None = None
        self.stopped = False
        self.busy = False  # das Einschalten läuft gerade (Knopf und 30-s-Takt können sich treffen)
        self._saved: str | None = None

    def stop(self) -> None:
        """Außer Dienst (main.build): ein vorgemerkter Schaltvorgang wird verworfen."""
        self.stopped = True

    @property
    def mode(self) -> str:
        return rule.mode(self.eng.cfg)

    def active(self) -> bool:
        """Läuft ein Ablauf (eingeschaltet bis zum Ergebnis)? Dann fassen Weg W und Weg B den Kessel nicht an."""
        return bool(self.state.get("run"))

    # -------------------------------------------------------------- Kessel lesen
    def _fresh(self) -> dict:
        """Kesselwerte direkt von EMS-ESP – nur frisch (höchstens 90 s alt), sonst leer."""
        ts = getattr(self.eng, "ems_ts", None)
        return (self.eng.ems.get("boiler") or {}) if ts is not None and time.time() - ts <= EMS_FRESH_S else {}

    def tank(self) -> float | None:
        """Speichertemperatur jetzt: EMS-ESP direkt (frisch), sonst die Entität in Home Assistant."""
        boiler = self._fresh()
        raw = next((boiler[k] for k in BOILER_ROLES["dhw_temp"] if k in boiler), None)
        if raw is None:
            raw = self.eng._val((getattr(self.eng.found, "boiler", None) or {}).get("dhw_temp"))
        v = num(raw)
        return v if v is not None and 0.0 < v < 100.0 else None

    # -------------------------------------------------------------- Schritt
    def plan(self, now: float | None = None) -> None:
        """Im 30-s-Takt: Termin fällig oder verpasst, laufender Ablauf. Schaltet selbst nichts – ``apply`` tut es."""
        now = time.time() if now is None else now
        ts, st = int(now), self.state
        self.pending, self.planned_ts = None, ts
        self._arm(ts)
        self.eng.cfg.disinfect_triggered = self.triggered(ts)
        if st.get("run"):
            self._follow(ts, st["run"])
        elif self.mode != "aus":
            self._missed(ts)
            self._due(ts)
        else:
            for key in ("waiting", "owed"):
                st.pop(key, None)
        disinfect_flush.step(self, ts)
        self.eng.cfg.disinfect_skip = self.skips(ts)
        self._settle(ts)
        self._save()

    def skips(self, ts: float) -> float | None:
        """Zeitpunkt des nächsten Termins, wenn er entfällt (``disinfect_rule.skips``, ``cfg.disinfect_skip``)."""
        t = rule.skips(self.eng.cfg, self.state.get("on"), self.state.get("last"), ts) if self.mode == "heatpilot" else None
        return None if t is None else t.timestamp()

    def triggered(self, ts: float) -> bool | None:
        """Zählt der Termin im Warmwasser-Modell (``cfg.disinfect_triggered``)? HeatPilot löst ihn aus und nichts sperrt
        – aber nicht, solange das Modell noch mit der Wärme eines gescheiterten Termins rechnen würde
        (``disinfect_rule.failed_recently``): Dann rechnet es bis dahin ohne sie. None: im leeren Haus ausgesetzt."""
        if self.mode != "heatpilot" or not rule.triggers(self.eng, self.entity_id):
            return False
        if self.state.get("owed") or dhw_away.postpones(self.eng, ts):
            return None
        last = self.state.get("last") or {}
        return last.get("ok") is not False or not rule.failed_recently(last, ts, self.eng.disinfect_ready_h())

    def _arm(self, ts: int) -> None:
        """Termin, Uhrzeit oder Schalter geändert (auch: erster Start mit 0.42): Termine zählen erst ab jetzt. Lag
        ``armed`` in der Zukunft (die Uhr ging beim Scharfschalten vor), gilt jetzt – sonst zählte bis dahin keiner."""
        key = rule.arm_key(self.eng.cfg)
        armed = self.state.get("armed")
        if not armed or armed.get("key") != key:
            self.state["armed"] = {"ts": ts, "key": key}
            self.state.pop("waiting", None)
        elif (armed.get("ts") or 0) > ts:
            log.warning("Desinfektion: Uhr ging beim Scharfschalten vor (%s) – Termine zählen ab jetzt", armed["ts"])
            armed["ts"] = ts

    def _done(self) -> list[str]:
        return list(self.state.get("done") or [])

    def _mark(self, due_key: str) -> None:
        self.state["done"] = ([d for d in self._done() if d != due_key] + [due_key])[-rule.KEEP:]

    def _due(self, ts: int) -> None:
        """Fälliger Termin: Regler macht es, Trockenlauf protokolliert, „HeatPilot setzt“ schaltet ein (vormerken)."""
        st = self.state
        t = rule.due(self.eng.cfg, ts, st["armed"]["ts"], self._done())
        if t is None:
            self._catch_up(ts)
            return
        if self.eng.control_loop is not None and self.eng.dhw_rec is None:
            return  # gerade gestartet: ob das Haus leer ist, weiß erst der erste Takt
        k, lab = rule.key(t), rule.label(t)
        if rule.regulator_does_it(self.eng):
            self._mark(k)
            st["last"] = {"due": k, "label": lab, "ts": ts, "end": ts, "ok": None, "result": "regler",
                          "text": "macht der Regler (Regler am Bus)"}
            return
        if self._skip(ts, t):
            return
        if dhw_away.postpones(self.eng, ts):
            self._postpone(ts, t)
            return
        temp = rule.reach(self.eng)[0]
        if self.mode == "trocken":
            self._mark(k)
            st["last"] = {"due": k, "label": lab, "ts": ts, "end": ts, "ok": None, "result": "trocken",
                          "text": "Beobachten – nur im Protokoll"}
            self._log(ts, ACT_DRY, None, f"Beobachten: würde Desinfektion {lab} starten ({_c(temp)} °C, Schalter "
                                         f"{self.entity_id or 'fehlt'})")
            return
        self._arrange(ts, k, lab)

    def _arrange(self, ts: int, k: str, lab: str, owed: dict | None = None) -> None:
        """Einschalten vormerken – solange ein Hindernis besteht oder die Räume vorgehen, warten (mit Grund)."""
        st, why, rooms = self.state, rule.blocker(self.eng, self.entity_id), None
        w = st.get("waiting") if (st.get("waiting") or {}).get("due") == k else None
        since = (w or {}).get("since", ts)
        if not why and (self.eng.states.get(self.entity_id) or {}).get("state") != "on":  # an: jemand will sie jetzt
            why = rooms = dhw_away.rooms_first(self.eng, ts, since, owed is not None)
        if not why:
            st.pop("waiting", None)
            self.pending = k
            return
        st["waiting"] = {"due": k, "label": lab, "why": why, "since": since, **({"rooms": True} if rooms else {})}
        if owed is not None and rooms == dhw_away.ROOMS and not owed.get("told"):
            owed["told"] = ts
            if self.notifier is not None:
                self.notifier.info(N_LATE, f"Desinfektion {lab} folgt, sobald die Räume warm sind, spätestens um "
                                          f"{local(since + dhw_away.ROOMS_MAX_S):%H:%M} – bis dahin möglichst nicht "
                                          "duschen oder baden")

    # -------------------------------------------------------------- leeres Haus (0.82)
    def _postpone(self, ts: int, t: datetime) -> None:
        """Termin im leeren Haus aussetzen und vormerken (Trockenlauf: nur im Protokoll)."""
        k, lab, dry = rule.key(t), rule.label(t), self.mode != "heatpilot"
        self._mark(k)
        self.state.pop("waiting", None)
        if not dry:
            self.state["owed"] = {"due": k, "label": lab, "since": ts}
        self._log(ts, ACT_DRY if dry else ACT_SKIP, None, f"Beobachten: würde Desinfektion {lab} aussetzen – niemand zu "
                  "Hause" if dry else f"Desinfektion {lab} ausgesetzt – {dhw_away.WAITS}")

    def _catch_up(self, ts: int) -> None:
        """Ausgesetzten Termin nachholen, sobald jemand da und wach ist (``dhw_away.needed``)."""
        st, owed = self.state, self.state.get("owed")
        ran = (st.get("on") or {}).get("ts")
        if owed and (rule.regulator_does_it(self.eng) or (ran is not None and ran > owed["since"])):
            owed = st.pop("owed") and None  # inzwischen gelaufen bzw. macht jetzt der Regler
        if owed and self.mode == "heatpilot" and dhw_away.needed(self.eng):
            self._arrange(ts, owed["due"], owed["label"], owed)
        else:
            st.pop("waiting", None)

    def _missed(self, ts: int) -> None:
        """Termin, der länger als 12 h her ist und nicht erledigt: verpasst – Meldung (nur „HeatPilot setzt“, ohne
        Regler am Bus), dann gilt der nächste."""
        st, cfg = self.state, self.eng.cfg
        t = rule.missed(cfg, ts, st["armed"]["ts"], self._done())
        if t is None:
            return
        k, lab = rule.key(t), rule.label(t)
        if self._skip(ts, t):
            return
        self._mark(k)
        wait = st.pop("waiting", None) if (st.get("waiting") or {}).get("due") == k else None
        if self.mode != "heatpilot" or rule.regulator_does_it(self.eng):
            return
        if dhw_away.postpones(self.eng, ts):
            self._postpone(ts, t)
            return
        why = wait["why"] if wait else "HeatPilot lief zum Termin nicht"
        nxt = rule.next_after(cfg, ts)
        text = f"Desinfektion {lab} verpasst – {why}" + (f"; nächster Termin {rule.when(nxt)}" if nxt else "")
        st["last"] = {"due": k, "label": lab, "ts": ts, "end": ts, "ok": False, "result": "verpasst", "text": why}
        self._log(ts, ACT_MISSED, None, text)
        self._notify(K_MISSED, text, ts)

    def _skip(self, ts: int, t: datetime) -> bool:
        """Lief in den letzten 3 Tagen schon eine Desinfektion (``disinfect_rule.too_soon`` – Knopf, nachgeholt oder
        Termin verlegt)? Dann ist dieser Termin erledigt, ohne zu schalten – mit einer Zeile im Protokoll."""
        st = self.state
        if self.mode != "heatpilot" or not rule.too_soon(t, st.get("on"), st.get("last")):
            return False
        k, lab = rule.key(t), rule.label(t)
        self._mark(k)
        if (st.get("waiting") or {}).get("due") == k:
            st.pop("waiting", None)
        before = rule.label(datetime.fromisoformat(st["on"]["due"])) if st["on"].get("due") else "eben"
        self._log(ts, ACT_SKIP, None, f"Termin {lab} übersprungen – die Desinfektion {before} lief vor weniger als "
                                      f"{rule.GAP_S // 86400} Tagen")
        return True

    # -------------------------------------------------------------- laufender Ablauf
    def _follow(self, ts: int, run: dict) -> None:
        """Laufender Ablauf: den Speicher beobachten (siehe Modulbeschreibung). Weg W umgestellt: abbrechen."""
        if (self.state.get("last") or {}).get("due") == run["due"]:  # Ergebnis steht schon fest (Ablauf von vor
            self.state.pop("run", None)                              # 0.74.1 im Nachlauf bzw. beim Ausschalten)
            return
        if self.mode != "heatpilot":
            self._finish(ts, run, None, "abgebrochen – Warmwasser-Soll nicht mehr „HeatPilot setzt“ bzw. kein Termin; "
                                        "der Kessel beendet die Desinfektion selbst")
            return
        t = self.tank()
        if t is not None:
            run["peak"] = max(run.get("peak") or t, t)
        need = rule.need(run)
        if t is not None and t >= need:
            self._finish(ts, run, True, f"{_c(t)} °C erreicht (Ziel {_c(need)} °C)")
        elif ts >= run["deadline"]:
            peak = run.get("peak")
            why = (f"Speicher erreichte nur {_c(peak)} °C, nötig {_c(need)} °C" if peak is not None
                   else "Speichertemperatur unbekannt – Erfolg nicht feststellbar")
            self._finish(ts, run, False, why + (f" (das Einschalten meldete „{run['unclear']}“)"
                                                if run.get("unclear") else ""))

    def _finish(self, ts: int, run: dict, ok: bool | None, text: str) -> None:
        """Ergebnis merken, protokollieren, melden – damit ist der Ablauf vorbei (den Schalter setzt der Kessel zurück)."""
        st, lab = self.state, run["label"]
        st["last"] = {"due": run["due"], "label": lab, "ts": run["ts"], "end": ts, "ok": ok, "text": text,
                      "result": "gelungen" if ok else "abgebrochen" if ok is None else "fehlgeschlagen",
                      "peak": run.get("peak"), "temp": run.get("temp"), "goal": run.get("goal")}
        st.pop("run", None)
        peak = None if run.get("peak") is None else round(run["peak"], 1)
        if ok:
            disinfect_flush.begin(self, ts, run)
            self._log(ts, ACT_DONE, peak, f"Desinfektion {lab} gelungen – {text}")
            if self.notifier is not None:
                for key in (K_FAIL, K_MISSED):
                    self.notifier.solved(key, f"Desinfektion wieder in Ordnung – {lab} gelaufen ({text})", ts)
        elif ok is False:
            self._log(ts, ACT_FAIL, peak, f"Desinfektion {lab} nicht gelaufen – {text}")
            self._notify(K_FAIL, f"Desinfektion {lab} nicht gelaufen – {text}", ts)
        else:
            self._log(ts, ACT_ABORT, peak, f"Desinfektion {lab} {text}")

    # -------------------------------------------------------------- Schalten
    async def apply(self) -> bool:
        """Vorgemerktes Einschalten – nur über ``Control.start_disinfect``, nur bei „HeatPilot setzt“, ohne Hindernis,
        nicht nach einem Neuaufbau. True, wenn eingeschaltet wurde."""
        due_key, self.pending = self.pending, None
        if due_key is None:
            return False
        if self.stopped or self.control is None or self.mode != "heatpilot":
            log.info("Desinfektion: Einschalten verworfen – Schalter, Termin oder Neuaufbau")
            return False
        ts = self.planned_ts or int(time.time())
        if due_key == disinfect_flush.PENDING:
            return await disinfect_flush.again(self, ts)
        return await self._switch_on(ts, due_key)

    async def start_now(self, ts: int) -> bool:
        """Knopf „Jetzt desinfizieren“ (0.85, Prüfungen in ``disinfect_now``): sofort, ohne auf warme Räume zu warten.
        Derselbe Ablauf wie zum Termin, danach die Spülphase. Wartet gerade ein Termin, ist er damit erledigt."""
        self.pending = None
        return await self._switch_on(ts, local(ts).isoformat(timespec="seconds"), hand=True)

    async def _switch_on(self, ts: int, due_key: str, hand: bool = False) -> bool:
        """Einschalten, nie zwei zugleich."""
        if self.busy or self.active():
            return False
        self.busy = True
        try:
            return await self._start(ts, due_key, hand)
        finally:
            self.busy = False

    async def _start(self, ts: int, due_key: str, hand: bool) -> bool:
        """Einschalten. Klar abgelehnt (gesperrt, Fehler von Home Assistant): Fehlschlag mit Meldung. Ausgang unklar
        (Zeitüberlauf, Verbindung getrennt – ``Control.maybe_arrived``): der Ablauf beginnt trotzdem, der Speicher
        entscheidet."""
        why = rule.blocker(self.eng, self.entity_id)
        if why:
            log.info("Desinfektion: Einschalten verworfen – %s", why)
            return False
        late = not hand and (self.state.pop("owed", None) or {}).get("due") == due_key
        lab = rule.label(datetime.fromisoformat(due_key)) + (" (nachgeholt)" if late else " (Knopf)" if hand else "")
        temp, goal = rule.reach(self.eng)
        if not hand:
            self._mark(due_key)  # höchstens einmal – auch wenn das Schalten scheitert oder HeatPilot gleich neu startet
            self._save()
        run = {"due": due_key, "label": lab, "ts": ts, "temp": temp, "goal": goal, "late": late, "hand": hand,
               "deadline": rule.deadline(self.eng, ts), "from": self.tank(), "peak": self.tank()}
        sent = True
        try:
            await self.control.start_disinfect(f"Desinfektion {lab} ({_c(temp)} °C)")
        except Exception as err:  # noqa: BLE001 – Fehlschlag mit Meldung, kein neuer Versuch vor dem nächsten Termin
            if not self._unclear(err):
                self._finish(ts, run, False, f"nicht gestartet ({_err(err)})")
                self._save()
                return False
            sent, run["unclear"] = False, _err(err)
            log.warning("Desinfektion %s: Einschalten unklar (%s) – der Speicher entscheidet", lab, run["unclear"])
        self.state["run"], self.state["on"] = run, {"ts": ts, "due": due_key}
        for key in ("waiting", "flush"):
            self.state.pop(key, None)
        if sent:
            log.info("Desinfektion %s eingeschaltet (%s °C) – der Kessel beendet sie selbst", lab, _c(temp))
        if (late or hand) and self.notifier is not None:
            self.notifier.info(N_LATE, f"Desinfektion {lab} läuft – Vorsicht, das Warmwasser wird "
                                      f"{disinfect_flush.peak(temp)}")
        self._save()
        return sent

    def _unclear(self, err: Exception) -> bool:
        """Kann der Aufruf trotz Fehler angekommen sein? Eine Sperre (``PermissionError``) nie."""
        if isinstance(err, PermissionError):
            return False
        probe = getattr(self.control, "maybe_arrived", None)
        return bool(probe(err)) if probe is not None else isinstance(err, (asyncio.TimeoutError, TimeoutError))

    # -------------------------------------------------------------- Meldungen, Protokoll, Zustand
    def _settle(self, ts: int) -> None:
        """Offene Meldungen abgleichen: bei „HeatPilot setzt“ bleiben nur „nicht gelaufen“ und „verpasst“ – alle
        anderen schließen still (etwa „Schalter steht noch an“ von vor 0.74.1); sonst alle."""
        n = self.notifier
        if n is None:
            return
        keep = {k: text for k, text in n.open_keys("disinfect_").items() if k in (K_FAIL, K_MISSED)}
        n.settle("disinfect_", keep if self.mode == "heatpilot" else {}, ts)

    def _notify(self, key: str, text: str, ts: int) -> None:
        """Jedes Ereignis einmal melden – ein noch offenes vom letzten Termin vorher still schließen."""
        if self.notifier is not None:
            self.notifier.solved(key, ts=ts, quiet=True)
            self.notifier.problem(key, text, ts)

    def _log(self, ts: int, action: str, value, reason: str) -> None:
        self.store.add_control_log(int(ts), self.entity_id or LOG_ROOM, action, value, reason)

    def _save(self) -> None:
        """Zustand speichern – nur bei Änderung (der Schritt läuft alle 30 s)."""
        text = json.dumps(self.state, sort_keys=True, default=str)
        if text != self._saved:
            self.store.put(KV, self.state)
            self._saved = text
