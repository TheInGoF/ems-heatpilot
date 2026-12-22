"""Ventilgeführte Räume (seit 0.51): HeatPilot stellt die Ventilöffnung selbst – Ablauf im 30-s-Takt.

Für Räume mit Führung „ventilgeführt“ (``room_lead``, z. B. Shelly BLU TRV) läuft je 30-s-Schritt der Live-Werte
(``main.valve_pid_step``, wie Weg B):

1. **Abweichung** von der bestätigten Stellung prüfen. Rückmeldungen zu kürzlich ersetzten Befehlen
   gelten als mögliche Verzögerung. Bei einer unerklärten Änderung wartet das Ventil ``HAND_HOLD_S``.
2. **Prüfung** 60 s nach dem Schreiben: Zeigt die Entität den Wert (±``HAND_PCT``, seit 0.74 – vorher ±1 %, was ein
   Shelly bei kleinen Schritten nie erfüllt)? Nach ``MAX_FAILS`` Fehlschlägen in Folge
   pausiert dieses Ventil ``FAIL_HOLD_S`` (Meldung), dann geht es von selbst weiter.
3. **PID-Schritt** (``valve_pid.step``): Wunsch-Soll und Phase kommen aus der Regelschleife (``controlloop``), die
   Raumtemperatur aus dem Raum (Zusatzsensor bzw. Thermostat), der Vorlauf aus HeatPilots Vorlauf-Ziel (seit 0.77.2,
   sonst gemessen – ``_heat_flow``). Der Öffnungs-Deckel kommt vom
   automatischen Abgleich (``balance_auto``), seit 0.70 mit der gelernten Wirkungsgrenze (``valve_range``, stündlich).
   Ohne Raumtemperatur stellt HeatPilot nach ``valve_pid.BLIND_S`` einmal
   den sicheren Wert ``FALLBACK_PCT`` (kein Frost, kein Überheizen) und wartet.
4. **Schreiben** nur über ``Control.set_valve`` (harte Schutzregeln in ``room_lead.check_valve_call``), nach den
   Schreibregeln ``valve_pid.decide``; die Nutzer-Pause der Steuerung hält auch diese Schiene an.

Die Soll-Schiene fasst solche Räume nicht an (``controlloop`` überspringt sie); gelernt wird der Raum weiter wie
bisher – das gestellte Prozent kommt als Ventilwert in ``room_samples`` an (``engine_sample``). Ein PID pro Raum,
Schreibzustand je Ventil (last, recent, echo, check, fails, Pausen) und der Abgleich (``bal``) im kv ``valve_pid.state``.
"""

from __future__ import annotations

import json
import logging
import time
from typing import NamedTuple

from . import balance_auto, guards, room_contacts, room_lead, room_learning, room_modes, valve_pid, valve_range
from .dhw_rule import CHECK_MAX_S, CHECK_S, MAX_FAILS
from .values import num

log = logging.getLogger(__name__)

KV = "valve_pid.state"
HAND_PCT = 5        # fremde Hand: Ventil weicht ab so vielen Prozentpunkten vom zuletzt Geschriebenen ab …
HAND_HOLD_S = 3600  # … dann wartet der Raum so lange
HAND_GRACE_S = 120  # so lange nach dem eigenen Schreiben zählt eine Abweichung nicht als fremd
ARRIVE_S = 900      # 0.73.4: so lange darf das Ventil noch den Wert von vorher melden (Shelly BLU über das Gateway)
FAIL_HOLD_S = 3600  # nach ``MAX_FAILS`` Fehlschlägen in Folge: Raum so lange pausieren, dann von selbst weiter
RANGE_EVERY_S = 3600  # 0.70: Wirkungsgrenze der Ventile (``valve_range``) so oft neu lernen
K_FAIL, K_HAND = "valve_pid_fail", "valve_pid_hand"
ACT_SET, ACT_FAIL = "valve_set", "valve_check_failed"


class _Valve(NamedTuple):
    name: str
    valve_pos: str


def _valves(room, st):
    """Einen PID pro Raum, aber Bestätigung, Pause und Handeingriff je Ventil.
    Bei Einzelventilen bleibt das bisherige Speicherformat erhalten."""
    targets = room_lead.valve_targets(room)
    for eid in targets:
        if len(targets) == 1:
            yield _Valve(room.name, eid), st
        else:
            yield _Valve(f"{room.name} ({eid})", eid), st.setdefault("valves", {}).setdefault(eid, {})


def _hold(st):
    return max(int(st.get("hold_until") or 0), int(st.get("pause_until") or 0))


def _record_write(st, value, before, now):
    """Erst nach erfolgreichem HA-Aufruf merken. Auch überholte Befehle können später zurückkommen."""
    previous = st.get("last")
    recent = st.get("recent", [])
    if previous:
        recent = [*recent, {"ts": previous["ts"], "value": previous["value"]}]
    # Pro Ventil nur eigene, andere Ziele behalten. Zeitfenster auch nach einem Neustart einhalten.
    st["recent"] = [c for c in recent if c["value"] != value and 0 <= now - c["ts"] <= ARRIVE_S][-30:]
    st["last"] = {"ts": int(now), "value": value, "before": before}
    st["check"] = {"due": now + CHECK_S, "until": now + max(CHECK_MAX_S, ARRIVE_S),
                   "value": value, "before": before}


def _earlier(room, st, current, ts):
    """Nur die gesendete ganze Prozentzahl zählt. Die ±5 der Bestätigung wären hier zu großzügig."""
    if not any(0 <= ts - c["ts"] <= ARRIVE_S and c["value"] == current for c in st.get("recent", ())):
        return False
    echo = st.get("echo") or {}
    if echo.get("value") != current or st["last"]["ts"] > echo["ts"]:
        log.info("Ventil %s meldet früheres Ziel %.0f %% – keine Handpause", room.name, current)
        st["echo"] = {"value": current, "ts": ts}
    return True


class ValvePidControl:
    """Zustand und Schritt der ventilgeführten Räume (siehe Modulbeschreibung)."""

    def __init__(self, eng, control=None, notifier=None, carry: "ValvePidControl | None" = None) -> None:
        self.eng, self.control, self.notifier = eng, control, notifier
        self.store = eng.store
        self.state: dict = carry.state if carry is not None else dict(self.store.get(KV) or {})
        self.pending: list[tuple] = []
        self.view: dict = {}
        self.stopped = False
        self._saved: str | None = None
        self.calculations: dict[str, dict] = {}
        self.flow_source = None
        self._clear_notes(int(time.time()))

    def stop(self) -> None:
        """Außer Dienst (main.build): vorgemerkte Schreibvorgänge werden verworfen."""
        self.stopped = True

    def rooms(self) -> list:
        """Die Räume, die HeatPilot über das Ventil führt (machen mit, Führung „ventil“, Entität gesetzt)."""
        return [r for r in self.eng.found.rooms if r.managed and room_lead.valve_led(r)]

    def current(self, room) -> float | None:
        """Ventilöffnung laut der number-Entität – None, wenn unbekannt."""
        v = num((self.eng.states.get(room.valve_pos) or {}).get("state"))
        return v if v is not None and 0 <= v <= 100 else None

    # -------------------------------------------------------------- Schritt
    def plan(self, now: float | None = None) -> None:
        """Im 30-s-Takt: je Raum Hand, Prüfung, PID, Entscheidung – schreibt nichts, merkt für ``apply`` vor."""
        now = time.time() if now is None else now
        ts, rooms = int(now), self.rooms()
        self.pending = []
        self.calculations = {}
        self._clear_notes(ts)
        rst = self.state.setdefault("rooms", {})
        for c in set(rst) - {r.climate for r in rooms}:
            rst.pop(c)  # nicht mehr ventilgeführt: Zustand weg, das Ventil bleibt, wie es steht
        if not rooms:
            self.view = {"ts": ts, "rooms": {}}
            self._save()
            return
        loop = self.eng.control_loop
        paused = loop is not None and loop.paused()
        managing = self.eng.cfg.is_managing()
        flow, t_out = self._heat_flow(), self.eng.outdoor_now()
        obs = []
        for room in rooms:
            st = rst.setdefault(room.climate, {})
            self._step_room(room, st, ts, loop, paused, managing, flow, t_out, obs)
        bal = self.state.setdefault("bal", {})
        balance_auto.observe(bal, obs, ts)
        if ts - int(bal.get("range_ts") or 0) >= RANGE_EVERY_S:  # 0.70
            bal["range_ts"] = ts
            valve_range.update(bal, self.eng.notifier, rooms, self.eng.store, ts)
        self.view = {"ts": ts, "rooms": {r.climate: dict(rst.get(r.climate) or {}) for r in rooms}}
        self._save()

    def _clear_notes(self, ts):
        """Handmeldung mit der Pause beenden, Fehler bis zur Bestätigung behalten. Gerätewechsel beachten."""
        if self.notifier is None:
            return
        keys = self.notifier.open_keys(K_HAND) | self.notifier.open_keys(K_FAIL)
        if not keys:
            return
        rooms = self.state.get("rooms") or {}
        active = set()
        for room in self.rooms():
            for valve, saved in _valves(room, rooms.get(room.climate, {})):
                if ts < saved.get("hold_until", 0):
                    active.add(K_HAND + ":" + valve.valve_pos)
                if saved.get("pause_until"):
                    active.add(K_FAIL + ":" + valve.valve_pos)
        # Frühere Einzelventile teilten je Meldungsart einen Schlüssel ohne Entitäts-ID.
        active |= {key.partition(":")[0] for key in active}
        for key in keys.keys() - active:
            self.notifier.discard(key)

    def _heat_flow(self) -> float | None:
        """Vorlauf für die Vorsteuerung: HeatPilots Vorlauf-Ziel (Weg B, auch „Beobachten“) – mit diesem Vorlauf kommt
        die Wärme am Ventil an. Ohne Ziel der gemessene. Bis 0.77.1 immer der gemessene: Beim ruhenden Kessel (knapp
        über dem Raum) stand das Ventil weit offen, beim Heizen fast zu (I-023)."""
        bc = self.eng.boiler_control
        t = (bc.view or {}).get("target") if bc is not None else None
        if t is not None and t.heating and t.flow:
            self.flow_source = "target"
            return float(t.flow)
        measured = num(self.eng._boiler("flow_temp"))
        self.flow_source = "measured" if measured is not None else None
        return measured

    def _step_room(self, room, st: dict, ts: int, loop, paused: bool, managing: bool, flow, t_out,
                   obs: list) -> None:
        """Ein gemeinsames Öffnungsziel je Raum, danach getrennte Entscheidungen je Heizkörper."""
        valves = [(v, saved, self.current(v)) for v, saved in _valves(room, st)]
        info = (loop.rooms if loop is not None else {}).get(room.climate) or {}
        opened = room_contacts.paused(self.eng, room)
        sp = room_contacts.FROST_C if opened else info.get("desired")
        reading = self.eng.room_reading(room)
        temp = reading[1] if reading else None
        active = sp is not None and not paused and managing
        stopping = opened and (temp is None or temp >= room_contacts.FROST_C)
        pid = {} if opened else st.get("pid", {})
        close = active and (stopping or (temp is not None and valve_pid.close_reason(pid, float(sp), temp) is not None))
        for valve, saved, current in valves:
            if saved.get("echo") and ts - saved["echo"]["ts"] > ARRIVE_S:
                saved.pop("echo")
            if not stopping and not saved.get("contact_close"):
                self._watch(valve, saved, current, ts)
            # Ein überholtes Öffnungsziel darf das Schließen nicht 15 min blockieren.
            if not (close and current is not None and (saved.get("check") or {}).get("value", 0) > 0):
                self._verify(valve, saved, current, ts)
        if not active:
            st.pop("want", None)
            st["why"] = "Pause" if paused else "Steuerung nicht auf „HeatPilot steuert“ bzw. noch kein Wunsch-Soll"
            return
        if temp is None and not stopping:
            st.pop("want", None)
            for valve, saved, current in valves:
                self._blind(valve, saved, ts, current)
            if len(valves) > 1:
                st["why"] = "keine Raumtemperatur"
            return
        cap = balance_auto.cap(self.state.get("bal") or {}, room.climate)
        trace = self.calculations[room.climate] = {}
        if stopping:
            trace.update(limit="contact", target=0, setpoint=sp, temperature=temp)
            target = 0.0  # keine PID- oder Abgleich-Lernschritte während der Lüftung
            if "pid" in st:
                st["pid"].pop("ts", None)
                st["pid"].pop("slow_since", None)
        else:
            model = self.eng.rooms.get(room.climate)
            ok = model is not None and guards.check_room(model)["ok"]
            if not opened:  # Frostschutz ohne I-Anteil des Komfortbetriebs
                st["pid"] = pid
            options = {}
            if (not opened and ok and not any(ts < _hold(saved) or current is None for _, saved, current in valves)
                    and not getattr(self.eng, "_dhw_now", False)):
                lead, slow = room_learning.anticipation(self.eng, room, ts, temp, float(sp))
                if lead or slow:
                    options = {"anticipate_k": lead, "sluggish": slow}
            target = valve_pid.step(pid, float(sp), temp, flow, t_out, model if ok else None, ts,
                                    hi=cap, trace=trace, **options)
            trace.update(flow_source=self.flow_source, model=ok, frost=opened)
            if not opened:
                obs.append((room.climate, temp, float(sp), target, cap))
        own = (info.get("own") or {}).get("mode")
        prefix = "Lüftungspause · " if opened else (f"{room_modes.LABELS.get(own, own)} · " if own else "")
        st["want"], st["cap"] = int(round(target)), cap
        st["why"] = f"{prefix}{len(valves)} Ventile · Ziel {st['want']} %"
        for valve, saved, current in valves:
            self._plan_valve(valve, saved, current, ts, target, stopping, close, prefix, temp, sp, info)

    def _plan_valve(self, valve, saved, current, ts, target, stopping, close, prefix, temp, sp, info):
        saved.pop("blind", None)
        if current is None:
            saved["why"] = "Ventilstellung nicht verfügbar"
            return
        last, chk = saved.get("last") or {}, saved.get("check")
        resume = saved.get("contact_close") and not stopping and round(target) > 0
        d = valve_pid.decide(target, current, ts, None if resume else last.get("ts"), _hold(saved), last.get("value"))
        if ts < _hold(saved):
            saved["why"] = "Fehlerpause" if ts < saved.get("pause_until", 0) else d.why
            return
        if stopping:
            saved["contact_close"] = True
        elif not chk:
            saved.pop("contact_close", None)
        if chk and not (close and chk["value"] > 0 or resume and chk["value"] == 0):
            saved["why"] = prefix + f"Warte auf Bestätigung für {chk['value']} %"
        elif d.write or chk:
            reason = "Lüftungspause" if stopping else ("Soll erreicht, Ventil schließen" if close else d.why)
            saved["why"] = prefix + d.why if stopping else prefix + reason
            actual = f"{temp:g} °C" if temp is not None else "unbekannt"
            why = f"{reason} · Ist {actual} · Soll {sp:g} °C ({info.get('phase') or '–'})"
            if (saved.get("echo") or {}).get("ts") == ts:
                why += f" · Rückmeldung {current:g} % passt zu früherem Befehl"
            self.pending.append((valve, saved, d.value, why))
        else:
            saved["why"] = prefix + d.why

    def _watch(self, room, st: dict, current: float | None, ts: int) -> None:
        """Fremde Hand: Ventil weicht vom zuletzt Geschriebenen ab, ohne dass HeatPilot gerade geschrieben hat."""
        last = st.get("last")
        if last is None or current is None or st.get("check") or ts < _hold(st):
            return
        # Auch vor dem Update gespeicherte Fehlerpausen kennen, damals noch ohne Kennzeichen am Befehl.
        failed = last.get("failed") or st.get("pause_until", -1) >= last["ts"]
        if abs(current - last["value"]) <= HAND_PCT:
            if failed:
                self._confirmed(room, st, last["value"], ts)
            return
        if failed or _earlier(room, st, current, ts):
            return  # Ein nicht übernommener Stellwert ist kein Beleg für einen Handeingriff.
        fresh = ts - last["ts"] <= HAND_GRACE_S
        before = last.get("before")  # 0.73.4: meldet es noch den Wert von vorher, ist es nicht angekommen – keine Hand
        arriving = before is not None and abs(current - before) <= HAND_PCT and ts - last["ts"] <= ARRIVE_S
        if not fresh and not arriving:
            st["hold_until"] = ts + HAND_HOLD_S
            st.pop("last", None)  # der fremde Wert ist jetzt der Stand – kein zweites Mal melden
            st.pop("recent", None)
            log.info("Ventil %s meldet unerwartet %.0f %% – HeatPilot wartet %d min", room.name, current,
                     HAND_HOLD_S // 60)
            if self.notifier is not None:
                self.notifier.problem(K_HAND + ":" + room.valve_pos,
                                      f"{room.name}: Ventil meldet {current:.0f} % statt {last['value']} %. "
                                      f"Möglicher Handeingriff. HeatPilot wartet {HAND_HOLD_S // 60} min.", ts)

    def _confirmed(self, room, st, value, ts):
        """Auch nach einer Fehlerpause kann die Bestätigung ohne erneutes Schreiben eintreffen."""
        st["fails"] = 0
        st.pop("pause_until", None)
        if st.get("last"):
            st["last"].pop("failed", None)
        if self.notifier is not None:
            self.notifier.solved(K_FAIL + ":" + room.valve_pos,
                                 f"{room.name}: Ventil wieder in Ordnung – {value} % übernommen", ts)

    def _verify(self, room, st: dict, current: float | None, ts: int) -> None:
        """Prüfung 60 s nach dem Schreiben: Zeigt die Entität den Wert (±``HAND_PCT``)? Fehlschläge zählen je Ventil."""
        chk = st.get("check")
        if not chk or ts < chk["due"]:
            return
        if current is None and ts < chk["until"]:
            return
        before = chk.get("before")
        ok = current is not None and abs(current - chk["value"]) <= HAND_PCT
        if not ok and current is not None and ts < chk["until"]:
            if before is not None and abs(current - before) <= HAND_PCT:
                return  # 0.73.4: noch der Wert von vorher
            if _earlier(room, st, current, ts):
                # Die alte Rückmeldung bestätigt das neue Ziel nicht. Beim Schließen einmal nachstellen.
                if chk["value"] == 0:
                    st.pop("check")
                return
        st.pop("check")
        if ok:
            self._confirmed(room, st, chk["value"], ts)
            return
        if st.get("last"):
            st["last"]["failed"] = True
        st["fails"] = int(st.get("fails", 0)) + 1
        shown = "unbekannt" if current is None else f"{current:.0f} %"
        msg = f"{room.name}: Ventil {chk['value']} % nicht übernommen (zeigt {shown})"
        self.store.add_control_log(ts, room.valve_pos, ACT_FAIL, chk["value"],
                                   f"{msg} – Fehlschlag {st['fails']} von {MAX_FAILS}")
        log.warning("Ventil %s – Fehlschlag %d von %d", msg, st["fails"], MAX_FAILS)
        if st["fails"] >= MAX_FAILS:
            st["pause_until"], st["fails"] = ts + FAIL_HOLD_S, 0
            if self.notifier is not None:
                self.notifier.problem(K_FAIL + ":" + room.valve_pos, f"{msg} – {MAX_FAILS}. Fehlschlag in Folge, das Ventil pausiert "
                                              f"{FAIL_HOLD_S // 60} min (Gateway/Batterie prüfen)", ts)

    def _blind(self, room, st: dict, ts: int, current: float | None) -> None:
        """Keine Raumtemperatur: nach ``valve_pid.BLIND_S`` einmal den sicheren Wert stellen und warten."""
        since = st.setdefault("blind", ts)
        st["why"] = "keine Raumtemperatur – ohne Messwert stellt HeatPilot nicht"
        if ts - since < valve_pid.BLIND_S or st.get("check") or ts < _hold(st) or current is None:
            return
        if abs(current - valve_pid.FALLBACK_PCT) <= 1.0:
            return
        st["why"] = f"keine Raumtemperatur seit {(ts - since) // 60} min – sicherer Wert {valve_pid.FALLBACK_PCT} %"
        self.pending.append((room, st, valve_pid.FALLBACK_PCT, st["why"]))

    # -------------------------------------------------------------- Schreiben
    async def apply(self, now: float | None = None) -> int:
        """Vorgemerktes schreiben – nur über ``Control.set_valve``, Zahl der Schreibvorgänge."""
        pending, self.pending = self.pending, []
        if not pending or self.stopped or self.control is None:
            return 0
        now = time.time() if now is None else now
        n = 0
        for room, st, value, why in pending:
            if self.stopped:
                return n
            before = self.current(room)
            try:
                await self.control.set_valve(room.valve_pos, int(value), f"{room.name}: {why}")
            except PermissionError as err:
                st["why"] = f"abgewiesen: {err}"
                log.info("Ventil %s: %s", room.name, err)
                continue
            except Exception as err:  # noqa: BLE001 – zählt wie „nicht übernommen“, nächster Versuch im Takt
                st["fails"] = int(st.get("fails", 0)) + 1
                st["why"] = f"nicht geschrieben ({err})"
                log.warning("Ventil %s: nicht geschrieben (%s)", room.name, err)
                continue
            if value > 0:
                st.pop("contact_close", None)
            _record_write(st, int(value), before, now)
            st.pop("hold_until", None)
            n += 1
        self._save()
        return n

    # -------------------------------------------------------------- Anzeige
    def as_dict(self) -> dict:
        """Je Raum {want, current, why, gain, cap, hold} plus die Abgleich-Zeile – für Oberfläche und Export."""
        names = {r.climate: r.name for r in self.eng.found.rooms}
        out = {}
        active = {r.climate: r for r in self.rooms()}
        for climate, st in (self.state.get("rooms") or {}).items():
            room = active.get(climate)
            valves = {v.valve_pos: {"current": self.current(v), "why": saved.get("why"),
                                     "pending": (saved.get("check") or {}).get("value"),
                                     "echo": saved.get("echo"), "last": saved.get("last"),
                                     "hold": _hold(saved) > (self.view.get("ts") or 0)}
                      for v, saved in _valves(room, st)} if room else {}
            values = [v["current"] for v in valves.values() if v["current"] is not None]
            out[climate] = {"want": st.get("want"), "why": st.get("why"), "cap": st.get("cap"),
                            "calculation": self.calculations.get(climate),
                            "gain": (st.get("pid") or {}).get("gain", 1.0), "valves": valves,
                            "current": sum(values) / len(values) if values else None,
                            "hold": any(v["hold"] for v in valves.values())}
        return {"rooms": out, "balance": balance_auto.text(self.state.get("bal") or {}, names)}

    def _save(self) -> None:
        """Zustand speichern – nur bei Änderung (der Schritt läuft alle 30 s)."""
        text = json.dumps(self.state, sort_keys=True, default=str)
        if text != self._saved:
            self.store.put(KV, self.state)
            self._saved = text
