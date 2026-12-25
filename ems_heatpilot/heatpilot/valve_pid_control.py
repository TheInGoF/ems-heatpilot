"""Ventilgeführte Räume (seit 0.51): HeatPilot stellt die Ventilöffnung selbst – Ablauf im 30-s-Takt.

Für Räume mit Führung „ventilgeführt“ (``room_lead``, z. B. Shelly BLU TRV) läuft je 30-s-Schritt der Live-Werte
(``main.valve_pid_step``, wie Weg B):

1. **Abweichung** von der bestätigten Stellung prüfen. Rückmeldungen zu kürzlich ersetzten Befehlen
   gelten als mögliche Verzögerung. Bei einer unerklärten Änderung wartet das Ventil ``HAND_HOLD_S``.
2. **Prüfung** 60 s nach dem Senden (``valve_command``, seit 0.80): Zeigt die Entität den Wert nicht, sendet HeatPilot ihn
   wieder – so lange, bis das Ventil ihn zeigt. Nach 15 min kommt eine Meldung, eine Pause gibt es nicht mehr.
   Steht „Manual mode“ des Shelly auf aus, schaltet HeatPilot ihn ein (sonst regelt das Thermostat selbst).
3. **PID-Schritt** (``valve_pid.step``): Wunsch-Soll und Phase kommen aus der Regelschleife (``controlloop``), die
   Raumtemperatur aus dem Raum (Zusatzsensor bzw. Thermostat), der Vorlauf aus HeatPilots Vorlauf-Ziel (seit 0.77.2,
   sonst gemessen – ``_heat_flow``). Der Öffnungs-Deckel kommt vom
   automatischen Abgleich (``balance_auto``), seit 0.70 mit der gelernten Wirkungsgrenze (``valve_range``, stündlich).
   Ohne Raumtemperatur stellt HeatPilot nach ``valve_pid.BLIND_S`` den sicheren Wert und wartet: zu, solange der Raum
   nach dem letzten Messwert sicher warm genug ist (0.80.6), sonst ``FALLBACK_PCT`` (kein Frost, kein Überheizen).
   Vorher stößt HeatPilot das stille Thermostat an (``_nudge``).
4. **Schreiben** nur über ``Control.set_valve`` (harte Schutzregeln in ``room_lead.check_valve_call``), nach den
   Schreibregeln ``valve_pid.decide``; die Nutzer-Pause der Steuerung hält auch diese Schiene an.

Die Soll-Schiene fasst solche Räume nicht an (``controlloop`` überspringt sie); gelernt wird der Raum weiter wie
bisher – das gestellte Prozent kommt als Ventilwert in ``room_samples`` an (``engine_sample``). Ein PID pro Raum,
Schreibzustand je Ventil (``valve_command``) und der Abgleich (``bal``) im kv ``valve_pid.state``.

Während des Auffüllmodus (``fill_mode``, seit 0.80) stehen alle Ventile auf 100 %, der PID ruht. Ebenso ruht er im leeren
Haus (``away_run``, seit 0.81): Dort sind die Ventile zu und öffnen nur gemeinsam zum Heizlauf (``_fixed``). ``step_now``
stellt gleich nach einem Knopf, statt auf den nächsten 30-s-Takt zu warten.
"""

from __future__ import annotations

import json
import logging
import time

from . import (away_run, balance_auto, fill_mode, guards, room_contacts, room_lead, room_learning, room_measurements,
               room_modes, valve_pid, valve_range)
from . import valve_command as vc
from .values import num

log = logging.getLogger(__name__)

KV = "valve_pid.state"
HAND_HOLD_S = 3600  # fremde Hand am Ventil: so lange wartet HeatPilot
HAND_GRACE_S = 120  # so lange nach dem eigenen Schreiben zählt eine Abweichung nicht als fremd
BOOST_FREE_K = 1.0  # 0.80: von Hand so weit über der Raumtemperatur eingestellt – der Öffnungs-Deckel gilt nicht
FLOW_TAU_S = 3600   # 0.80: so träge folgt die Vorsteuerung einem neuen Vorlauf-Ziel
SEEN_EVERY_S = 600  # 0.80.6: letzte bekannte Raumtemperatur so oft merken, solange sie gleich bleibt
RANGE_EVERY_S = 3600  # 0.70: Wirkungsgrenze der Ventile (``valve_range``) so oft neu lernen
K_FAIL, K_HAND = "valve_pid_fail", "valve_pid_hand"
ACT_SET, ACT_FAIL = "valve_set", "valve_check_failed"


class ValvePidControl:
    """Zustand und Schritt der ventilgeführten Räume (siehe Modulbeschreibung)."""

    def __init__(self, eng, control=None, notifier=None, carry: "ValvePidControl | None" = None) -> None:
        self.eng, self.control, self.notifier = eng, control, notifier
        self.store = eng.store
        self.state: dict = carry.state if carry is not None else vc.migrate(dict(self.store.get(KV) or {}))
        self.pending: list[tuple] = []
        self.manual: list[tuple] = []  # 0.80: (Ventil, Zustand, Schalter „Manual mode“) einzuschalten
        self.nudges: list[tuple] = []  # 0.80.6: (Ventil, Zustand, gleicher Wert) an stille Thermostate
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

    def _switch(self, valve) -> str | None:
        """Schalter „Manual mode“ am selben Gerät (``valve_device.manual_switches``) – None, wenn es keinen gibt."""
        return (getattr(self.eng, "valve_manual", None) or {}).get(valve.valve_pos)

    def _manual_off(self, valve) -> bool:
        """Regelt das Thermostat gerade selbst nach Temperatur („Manual mode“ aus)?"""
        return (self.eng.states.get(self._switch(valve)) or {}).get("state") == "off"

    # -------------------------------------------------------------- Schritt
    def plan(self, now: float | None = None) -> None:
        """Im 30-s-Takt: je Raum Hand, Prüfung, PID, Entscheidung – schreibt nichts, merkt für ``apply`` vor."""
        now = time.time() if now is None else now
        ts, rooms = int(now), self.rooms()
        self.pending, self.manual, self.nudges = [], [], []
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
        flow, t_out = self._heat_flow(ts), self.eng.outdoor_now()
        obs, filling = [], managing and fill_mode.active(self.eng, now)
        for room in rooms:
            st = rst.setdefault(room.climate, {})
            if filling:
                self._fixed(room, st, ts, 100, fill_mode.NAME, force=True)
                continue
            if (fixed := away_run.opening(self.eng, room)) is not None:
                self._remember(st, (self.eng.room_reading(room) or (None, None))[1], ts)
                self._fixed(room, st, ts, *fixed)
            else:
                self._step_room(room, st, ts, loop, paused, managing, flow, t_out, obs)
            if managing and not paused:
                self._nudge(room, st, ts)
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
            for valve, saved in vc.valves(room, rooms.get(room.climate, {})):
                if ts < vc.hold(saved):
                    active.add(K_HAND + ":" + valve.valve_pos)
                if (saved.get("check") or {}).get("failed"):
                    active.add(K_FAIL + ":" + valve.valve_pos)
        # Frühere Einzelventile teilten je Meldungsart einen Schlüssel ohne Entitäts-ID.
        active |= {key.partition(":")[0] for key in active}
        for key in keys.keys() - active:
            self.notifier.discard(key)

    def _calm(self, value: float, ts: int) -> float:
        """0.80: Vorlauf-Ziel mit ``FLOW_TAU_S`` geglättet. Es springt mit der Abnahme-Regel von einem Takt zum nächsten
        (23.12.2026: 37 ↔ 55 °C) – das Wasser nicht. Die Vorsteuerung stellte die Ventile sonst mit: 8 → 62 → 11 → 95 %."""
        last = self.state.get("flow") or {}
        dt = ts - last.get("ts", 0)
        new = last["v"] + (value - last["v"]) * min(dt / FLOW_TAU_S, 1.0) if 0 <= dt <= FLOW_TAU_S else value
        self.state["flow"] = {"ts": ts, "v": round(new, 2)}
        return new

    def _heat_flow(self, ts: int) -> float | None:
        """Vorlauf für die Vorsteuerung: HeatPilots Vorlauf-Ziel (Weg B, auch „Beobachten“) – mit diesem Vorlauf kommt
        die Wärme am Ventil an. Ohne Ziel der gemessene. Bis 0.77.1 immer der gemessene: Beim ruhenden Kessel (knapp
        über dem Raum) stand das Ventil weit offen, beim Heizen fast zu (I-023)."""
        bc = self.eng.boiler_control
        t = (bc.view or {}).get("target") if bc is not None else None
        if t is not None and t.heating and t.flow:
            self.flow_source = "target"
            return float(t.flow) if t.idle else self._calm(float(t.flow), ts)
        measured = num(self.eng._boiler("flow_temp"))
        self.flow_source = "measured" if measured is not None else None
        return measured

    def _step_room(self, room, st: dict, ts: int, loop, paused: bool, managing: bool, flow, t_out,
                   obs: list) -> None:
        """Ein gemeinsames Öffnungsziel je Raum, danach getrennte Entscheidungen je Heizkörper."""
        valves = [(v, saved, self.current(v)) for v, saved in vc.valves(room, st)]
        info = (loop.rooms if loop is not None else {}).get(room.climate) or {}
        opened = room_contacts.paused(self.eng, room)
        sp = room_contacts.FROST_C if opened else info.get("desired")
        reading = self.eng.room_reading(room)
        temp = self._remember(st, reading[1] if reading else None, ts)
        active = sp is not None and not paused and managing
        stopping = opened and (temp is None or temp >= room_contacts.FROST_C)
        pid = {} if opened else st.get("pid", {})
        close = active and (stopping or (temp is not None and valve_pid.close_reason(pid, float(sp), temp) is not None))
        for valve, saved, current in valves:
            if saved.get("echo") and ts - saved["echo"]["ts"] > vc.ARRIVE_S:
                saved.pop("echo")
            auto = self._manual_off(valve)
            if active and vc.manual_due(saved, "off" if auto else None, ts):
                self.manual.append((valve, saved, self._switch(valve)))
            if not stopping and not saved.get("contact_close") and not auto:
                self._watch(valve, saved, current, ts)
            self._verify(valve, saved, current, ts)
        if not active:
            st.pop("want", None)
            st["why"] = "Pause" if paused else "Steuerung nicht auf „HeatPilot steuert“ bzw. noch kein Wunsch-Soll"
            return
        if temp is None and not stopping:
            st.pop("want", None)
            for valve, saved, current in valves:
                self._blind(valve, saved, ts, current, float(sp), st.get("seen"))
            if len(valves) > 1:
                st["why"] = "keine Raumtemperatur"
            return
        own = (info.get("own") or {}).get("mode")
        cap = balance_auto.cap(self.state.get("bal") or {}, room.climate)
        if own == "boost" or (own and temp is not None and sp - temp > BOOST_FREE_K):
            cap = 100.0  # 0.80: von Hand mehr Wärme verlangt – nicht erst nach 15 min am Deckel ganz öffnen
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
            if (not opened and ok and not any(ts < vc.hold(saved) or current is None for _, saved, current in valves)
                    and not getattr(self.eng, "_dhw_now", False)):
                lead, slow = room_learning.anticipation(self.eng, room, ts, temp, float(sp))
                if lead or slow:
                    options = {"anticipate_k": lead, "sluggish": slow}
            target = valve_pid.step(pid, float(sp), temp, flow, t_out, model if ok else None, ts,
                                    hi=cap, trace=trace, **options)
            trace.update(flow_source=self.flow_source, model=ok, frost=opened)
            if not opened:
                obs.append((room.climate, temp, float(sp), target, cap))
        prefix = "Lüftungspause · " if opened else (f"{room_modes.LABELS.get(own, own)} · " if own else "")
        st["want"], st["cap"] = int(round(target)), cap
        st["why"] = f"{prefix}{len(valves)} Ventile · Ziel {st['want']} %"
        for valve, saved, current in valves:
            self._plan_valve(valve, saved, current, ts, target, stopping, close, prefix, temp, sp, info)

    def _fixed(self, room, st: dict, ts: int, value: int, name: str, force: bool = False) -> None:
        """Feste Öffnung für alle Ventile eines Raums, wiederholt bis zur Bestätigung: Auffüllmodus (``force`` – auch gegen
        eine Hand am Ventil) und Heizlauf im leeren Haus (0.81). Der PID ruht – der I-Anteil sammelt nichts an, und das
        Lernen des Abgleichs bekommt diese Zeit nicht zu sehen."""
        st.get("pid", {}).pop("ts", None)
        st.update(want=value, cap=100.0, why=f"{name} · Ziel {value} %")
        for valve, saved in vc.valves(room, st):
            current, auto = self.current(valve), self._manual_off(valve)
            for key in ("contact_close", "blind", *(("hold_until",) if force else ())):
                saved.pop(key, None)
            if vc.manual_due(saved, "off" if auto else None, ts):
                self.manual.append((valve, saved, self._switch(valve)))
            if not force and not auto:
                self._watch(valve, saved, current, ts)
            self._verify(valve, saved, current, ts)
            chk, last = saved.get("check"), (saved.get("last") or {}).get("value")
            if current is None:
                saved["why"] = "Ventilstellung nicht verfügbar"
            elif ts < vc.hold(saved):
                saved["why"] = "von Hand am Ventil – HeatPilot wartet"
            elif chk and chk["value"] == value and ts < chk["due"]:
                saved["why"] = f"{name} · " + self._waiting(chk)
            elif chk or not vc.near(current, value) or (last != value and abs(current - value) > 1):
                saved["why"] = f"{name} · {current:.0f} → {value} %"
                self.pending.append((valve, saved, value, name))
            else:
                saved["why"] = f"{name} · Ventil {'offen' if value else 'zu'}"

    @staticmethod
    def _waiting(chk: dict) -> str:
        again = f" · {chk['tries']}. Versuch" if chk["tries"] > 1 else ""
        return f"Warte auf Bestätigung für {chk['value']} %{again}"

    def _plan_valve(self, valve, saved, current, ts, target, stopping, close, prefix, temp, sp, info):
        saved.pop("blind", None)
        if current is None:
            saved["why"] = "Ventilstellung nicht verfügbar"
            return
        last, chk = saved.get("last") or {}, saved.get("check")
        resume = saved.get("contact_close") and not stopping and round(target) > 0
        soon = saved.pop("urgent", False) or resume
        d = valve_pid.decide(target, current, ts, None if soon else last.get("ts"), vc.hold(saved), last.get("value"))
        if ts < vc.hold(saved):
            saved["why"] = d.why
            return
        if stopping:
            saved["contact_close"] = True
        elif not chk:
            saved.pop("contact_close", None)
        # 0.80: Ein neues Ziel wartet nicht auf die Bestätigung des alten, und ein unbestätigtes geht wieder hinaus.
        changed = chk and (abs(d.value - chk["value"]) >= valve_pid.JUMP_PCT or (close and chk["value"] > 0)
                           or (resume and chk["value"] == 0))
        if chk and not changed and ts < chk["due"]:
            saved["why"] = prefix + self._waiting(chk)
        elif d.write or chk:
            reason = "Lüftungspause" if stopping else ("Soll erreicht, Ventil schließen" if close else d.why)
            saved["why"] = prefix + d.why if stopping else prefix + reason
            actual = f"{temp:g} °C" if temp is not None else "unbekannt"
            why = f"{reason} · Ist {actual} · Soll {sp:g} °C ({info.get('phase') or '–'})"
            if chk and not changed:
                why += f" · {chk['tries'] + 1}. Versuch, Ventil zeigt {current:g} %"
            if (saved.get("echo") or {}).get("ts") == ts:
                why += f" · Rückmeldung {current:g} % passt zu früherem Befehl"
            self.pending.append((valve, saved, d.value, why))
        else:
            saved["why"] = prefix + d.why

    def _watch(self, valve, st: dict, current: float | None, ts: int) -> None:
        """Fremde Hand: Das Ventil verlässt den bestätigten Stellwert – oder zeigt, solange ein Befehl offen ist, weder
        die alte Stellung noch einen eigenen Befehl (0.80; bis dahin überschrieb HeatPilot am 23.12. die von Hand
        gestellten 100 % mit seinem noch offenen Wert)."""
        last, chk = st.get("last"), st.get("check")
        if last is None or current is None or ts < vc.hold(st) or vc.near(current, last["value"]):
            return
        if chk and (chk.get("before") is None or vc.near(current, chk["before"])):
            return  # noch die alte Stellung: Befehl unterwegs oder verloren – ``_verify``/``_plan_valve``
        if vc.earlier(valve, st, current, ts) or (not chk and ts - last["ts"] <= HAND_GRACE_S):
            return
        st["hold_until"] = ts + HAND_HOLD_S
        for key in ("last", "recent", "check"):  # der fremde Wert ist jetzt der Stand – kein zweites Mal melden
            st.pop(key, None)
        log.info("Ventil %s meldet unerwartet %.0f %% – HeatPilot wartet %d min", valve.name, current, HAND_HOLD_S // 60)
        if self.notifier is not None:
            self.notifier.problem(K_HAND + ":" + valve.valve_pos,
                                  f"{valve.name}: Ventil meldet {current:.0f} % statt {last['value']} %. "
                                  f"Möglicher Handeingriff. HeatPilot wartet {HAND_HOLD_S // 60} min.", ts)

    def _verify(self, valve, st: dict, current: float | None, ts: int) -> None:
        """Zeigt die Entität den Stellwert? Dann ist die Prüfung vorbei; sonst sendet ``_plan_valve`` ihn ab ``due``
        wieder. Nach ``valve_command.FAIL_S`` ohne Bestätigung einmal Protokoll und Meldung."""
        chk = st.get("check")
        if not chk:
            return
        if vc.near(current, chk["value"]):
            if ts < chk["due"] and not chk.get("failed") and chk["tries"] == 1:
                return  # wie bisher frühestens 60 s nach dem Senden bestätigt
            st.pop("check")
            if self.notifier is not None:
                self.notifier.solved(K_FAIL + ":" + valve.valve_pos,
                                     f"{valve.name}: Ventil wieder in Ordnung – {chk['value']} % übernommen", ts)
            return
        if current is not None:
            vc.earlier(valve, st, current, ts)
        if chk.get("failed") or ts - chk["since"] < vc.FAIL_S:
            return
        chk["failed"] = True
        shown = "unbekannt" if current is None else f"{current:.0f} %"
        msg = (f"{valve.name}: Ventil {chk['value']} % nicht übernommen (zeigt {shown}) – {chk['tries']} Versuche in "
               f"{(ts - chk['since']) // 60} min")
        self.store.add_control_log(ts, valve.valve_pos, ACT_FAIL, chk["value"], msg)
        log.warning("Ventil %s", msg)
        if self._manual_off(valve):
            msg += ", „Manual mode“ am Thermostat ist aus"
        if self.notifier is not None:
            self.notifier.problem(K_FAIL + ":" + valve.valve_pos, f"{msg}. HeatPilot sendet weiter alle "
                                  f"{vc.SLOW_S // 60} min. Batterie und Zigbee-Empfang prüfen.", ts)

    @staticmethod
    def _remember(st: dict, temp: float | None, ts: int) -> float | None:
        """Letzte bekannte Raumtemperatur im Zustand merken (für ``_blind``) – auch über einen Neustart."""
        seen = st.get("seen")
        if temp is not None and (not seen or seen["t"] != temp or ts - seen["ts"] >= SEEN_EVERY_S):
            st["seen"] = {"t": temp, "ts": ts}
        return temp

    def _blind(self, room, st: dict, ts: int, current: float | None, sp: float, seen: dict | None) -> None:
        """Keine Raumtemperatur: nach ``valve_pid.BLIND_S`` den sicheren Wert stellen (``valve_pid.without_reading``) und
        warten. Aus „zu“ wird ``FALLBACK_PCT``, sobald der Raum unter dem Soll liegen könnte."""
        since = st.setdefault("blind", ts)
        safe, why = valve_pid.without_reading(sp, seen, ts)
        st["why"] = f"keine Raumtemperatur – {'ohne Messwert stellt HeatPilot nicht' if safe else why}"
        chk = st.get("check")
        if ts - since < valve_pid.BLIND_S or ts < vc.hold(st) or current is None or (chk and ts < chk["due"]):
            return
        if abs(current - safe) <= 1.0 and (not chk or chk["value"] == safe):
            return
        st["why"] = f"keine Raumtemperatur seit {(ts - since) // 60} min – {why}"
        self.pending.append((room, st, safe, st["why"]))

    def _nudge(self, room, st: dict, ts: int) -> None:
        """Bald läuft der Messwert eines Thermostats ab (``room_measurements.SOON_S``) und das Ventil hat sonst nichts zu
        tun: denselben Wert noch einmal vormerken. Der Befehl weckt das Thermostat, das Ventil bleibt stehen."""
        devices = {d.get("valve_pos"): d for d in room.devices}
        busy = {valve.valve_pos for valve, *_ in self.pending}
        for valve, saved in vc.valves(room, st):
            dev, current = devices.get(valve.valve_pos), self.current(valve)
            quiet = dev is not None and room_measurements.silent(self.eng.states, dev, ts + room_measurements.SOON_S)
            if (not vc.nudge_due(saved, quiet, ts) or current is None or saved.get("check") or ts < vc.hold(saved)
                    or valve.valve_pos in busy):
                continue
            last = (saved.get("last") or {}).get("value")
            self.nudges.append((valve, saved, last if last is not None and vc.near(current, last) else round(current)))

    # -------------------------------------------------------------- Schreiben
    async def step_now(self, now: float | None = None) -> int:
        """Gleich nach einem Knopf (0.80): rechnen und schreiben statt auf den nächsten 30-s-Takt zu warten."""
        self.plan(now)
        return await self.apply(now)

    async def apply(self, now: float | None = None) -> int:
        """Vorgemerktes schreiben – nur über ``Control.set_valve``, Zahl der Schreibvorgänge."""
        pending, self.pending = self.pending, []
        manual, self.manual = self.manual, []
        nudges, self.nudges = self.nudges, []
        if not (pending or manual or nudges) or self.stopped or self.control is None:
            return 0
        now = time.time() if now is None else now
        n = 0
        for valve, st, switch in manual:  # zuerst – sonst verstellt das Thermostat den neuen Wert gleich wieder
            vc.manual_sent(st, now)
            try:
                await self.control.set_manual(switch, f"{valve.name}: Ventilsteuerung „Manual mode“ einschalten")
            except Exception as err:  # noqa: BLE001 – nächster Versuch nach dem Abstand
                log.warning("Ventil %s: „Manual mode“ nicht eingeschaltet (%s)", valve.name, err)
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
            except Exception as err:  # noqa: BLE001 – nächster Versuch im Takt
                st["why"] = f"nicht geschrieben ({err})"
                log.warning("Ventil %s: nicht geschrieben (%s)", room.name, err)
                continue
            if value > 0:
                st.pop("contact_close", None)
            vc.sent(st, int(value), before, now)
            st.pop("hold_until", None)
            n += 1
        for valve, st, value in nudges:
            n += await self._send_nudge(valve, st, value, now)
        self._save()
        return n

    async def _send_nudge(self, valve, st: dict, value: int, now: float) -> int:
        """Gleicher Wert noch einmal – ohne Prüfung und ohne neuen Zeitpunkt in ``last``: Ein echter Stellbefehl wartet
        deswegen nicht."""
        if self.stopped:
            return 0
        tries = vc.nudged(st, now)
        try:
            await self.control.set_valve(valve.valve_pos, int(value), f"{valve.name}: Thermostat meldet lange nichts "
                                         f"Neues – gleichen Wert neu gesendet ({tries}. Versuch)")
        except Exception as err:  # noqa: BLE001 – nächster Versuch nach dem Abstand
            log.warning("Ventil %s: nicht angestoßen (%s)", valve.name, err)
            return 0
        return 1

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
                                     "tries": (saved.get("check") or {}).get("tries"),
                                     "failed": bool((saved.get("check") or {}).get("failed")),
                                     "manual_off": self._manual_off(v),
                                     "echo": saved.get("echo"), "last": saved.get("last"),
                                     "hold": vc.hold(saved) > (self.view.get("ts") or 0)}
                      for v, saved in vc.valves(room, st)} if room else {}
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
