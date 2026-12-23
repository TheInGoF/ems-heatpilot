"""Heizwasser begrenzen (seit 0.80): Obergrenze und Ausschaltdifferenz des Kessels – Ablauf und Schreibprüfung.

Wie heiß das Heizwasser wird, bestimmen drei Werte am Kessel: das Vorlauf-Soll (HeatPilot, höchstens ``max_flow_temp``),
die **Ausschaltdifferenz** (``boilhystoff``: der Brenner geht erst so viel über dem Soll aus) und – solange niemand ein
Soll schreibt – die eigene **Heiztemperatur** des Kessels (``heatingtemp``, ab Werk oft 90 °C). Mit „Kessel über
HeatPilot“ = „heatpilot“ setzt HeatPilot deshalb:

* **Heiztemperatur** auf ``max_flow_temp``, wenn sie darüber liegt. Fällt HeatPilot aus oder ist es gesperrt, heizt der
  Kessel damit nie heißer. Einen kleineren Wert, den jemand am Kessel gewählt hat, lässt es stehen.
* **Ausschaltdifferenz** auf ``boiler_hyst_max`` (K), wenn sie darüber liegt; 0 = nicht anfassen (Standard). Wird die
  Einstellung wieder 0, kommt der Wert von vorher zurück.

Höchste Temperatur des Heizwassers also: Vorlauf-Soll + Ausschaltdifferenz (``top``). Das Laden des Speichers begrenzt
das nicht – dort rechnet der Kessel mit seinem eigenen Soll.

Geschrieben wird nur bei einem Unterschied, geprüft nach ``CHECK_S``, wiederholt nach 1 und 5 min. Nimmt der Kessel den Wert
nach ``TELL_TRIES`` Versuchen nicht an, gibt er ihn selbst vor – die Heiztemperatur z. B. am Drehregler, den kein Gerät am
Bus überstimmt (23.12.2026: 90 °C in Stellung „Auto“, auch aus EMS-ESP nicht zu ändern). Das merkt sich HeatPilot
(``fixed``, seit 0.80.3): Es lässt den Wert stehen, auch nach einer neuen Grenze, und versucht es nur alle ``FIXED_S``
noch einmal still. Eine Meldung (einmal) gibt es nur für die Ausschaltdifferenz. Der Drehregler ist die Rückfallebene,
wenn HeatPilot oder EMS-ESP ausfällt; wo er steht, entscheidet der Nutzer. Die Grenze hält
trotzdem: HeatPilot fordert nie mehr Vorlauf an. Gesperrt wie das Vorlauf-Soll
(``BoilerControl.blocker``). ``LimitWrite`` ist der Teil von ``Control``: nur diese zwei Entitäten, nur ganze Grad in
den Grenzen. Zustand im kv ``boiler_limits.state``: je Wert {orig, sent, ts, tries, due, fixed, told}.
"""

from __future__ import annotations

import logging
import time

from . import entity_guard as eg
from .boiler_entity import boiler_top
from .boiler_rule import CHECK_S, FLOW_MIN
from .discovery_roles import ROLE_LABELS
from .values import num

log = logging.getLogger(__name__)

KV = "boiler_limits.state"
ROLES = {"top": "heating_temp", "hyst": "hyst_off"}
UNITS = {"top": "°C", "hyst": "K"}
HYST_MIN, HYST_MAX = 2, 20         # K – darunter taktet der Brenner nur noch
RETRY_S = (CHECK_S, 300)
FIXED_S = 30 * 86400
TELL_TRIES = 3
ACT_SET = "limit_set"
K_FAIL = "boiler_limit_failed"


def entities(found, states: dict) -> dict[str, str]:
    """{„top“: Heiztemperatur, „hyst“: Ausschaltdifferenz} – nur erkannte ``number``-Entitäten."""
    hits = {what: eg.suggest(found, states, role, "number") for what, role in ROLES.items()}
    return {what: e for what, e in hits.items() if e}


def wanted(what: str, cfg) -> int | None:
    """Grenze aus den Einstellungen – None = nicht anfassen."""
    if what == "top":
        return max(int(cfg.max_flow_temp), FLOW_MIN)
    k = int(getattr(cfg, "boiler_hyst_max", 0) or 0)
    return max(k, HYST_MIN) if k else None


def decide(current: float, want: int | None, sent, orig) -> int | None:
    """Was zu schreiben ist – None = nichts: senken, wenn der Kessel darüber liegt; einen selbst gesetzten Wert mit
    der Einstellung nachführen (höchstens bis zum Wert von vorher) bzw. zurückstellen."""
    own = sent is not None and current == sent
    if want is None:
        return int(orig) if own and orig is not None and orig != current else None
    if current > want:
        return want
    if own and current < want:
        value = min(want, int(orig)) if orig is not None else want
        return value if value != current else None
    return None


class BoilerLimits:
    """Zustand und Schritt der Begrenzung (siehe Modulbeschreibung)."""

    def __init__(self, eng, control=None, notifier=None, found: dict | None = None) -> None:
        self.eng, self.control, self.notifier, self.store = eng, control, notifier, eng.store
        self.entities = found or {}
        self.state: dict = dict(self.store.get(KV) or {})

    def current(self, what: str) -> float | None:
        eid = self.entities.get(what)
        return num((self.eng.states.get(eid) or {}).get("state")) if eid else None

    def blocker(self, now: float) -> str | None:
        """Hindernis – dasselbe wie beim Vorlauf-Soll."""
        bc = self.eng.boiler_control
        if bc is None or bc.mode != "heatpilot":
            return "nur mit „Kessel über HeatPilot“"
        return "Kessel über HeatPilot pausiert" if bc.paused() else bc.blocker(now)

    async def step(self, now: float | None = None) -> int:
        """Im 30-s-Takt nach dem Kessel: vergleichen, schreiben, prüfen. Zahl der Schreibvorgänge."""
        now = time.time() if now is None else now
        if self.control is None or self.blocker(now):
            return 0
        n = 0
        for what in ROLES:
            st, cur = self.state.get(what) or {}, self.current(what)
            if cur is None:
                continue
            value = decide(cur, wanted(what, self.eng.cfg), st.get("sent"), st.get("orig"))
            tried = int(st.get("tries") or 0) >= TELL_TRIES and now >= st["ts"] + CHECK_S
            if st.get("fixed") and cur == st.get("sent") and now - st["ts"] <= RETRY_S[-1]:
                st = {k: v for k, v in st.items() if k not in ("fixed", "told")}  # nimmt ihn doch an
            elif value is not None and tried and not st.get("fixed"):
                st = {**st, "fixed": True, "due": now + FIXED_S}
                self._save(what, st)
                log.info("Kessel: %s %g %s gibt der Kessel selbst vor", ROLE_LABELS[ROLES[what]], cur, UNITS[what])
            if st.get("fixed") and (value is None or now < st["due"]):
                self._hint(what, st, cur, value, int(now))
            elif value is None:
                self._settled(what, st, cur, int(now))
            elif now >= st.get("due", 0) or value != st.get("sent"):
                n += await self._write(what, st, cur, value, now)
        return n

    def _hint(self, what: str, st: dict, cur: float, value: int | None, ts: int) -> None:
        """Vom Kessel vorgegebener Wert: Bei der Ausschaltdifferenz einmal melden, dass die Grenze nicht hält. Offen
        bleibt nichts (der Stand steht unter Übersicht → Wartung)."""
        if self.notifier is None:
            return
        name, unit, key = ROLE_LABELS[ROLES[what]], UNITS[what], f"{K_FAIL}:{what}"
        if what == "hyst" and value is not None and not st.get("told"):
            self.notifier.problem(key, f"{name}: Der Kessel gibt {cur:g} {unit} selbst vor, HeatPilot kann sie nicht auf "
                                       f"{value} {unit} senken", ts)
            self._save(what, {**st, "told": True})
        self.notifier.solved(key, ts=ts, quiet=True)

    def _settled(self, what: str, st: dict, cur: float, ts: int) -> None:
        """Der Kessel liegt in der Grenze: Prüfung beendet; nach dem Zurückstellen den Stand vergessen."""
        if not st.get("tries"):
            return
        log.info("Kessel: %s jetzt %g %s", ROLE_LABELS[ROLES[what]], cur, UNITS[what])
        st = {k: v for k, v in st.items() if k not in ("tries", "due")}
        self._save(what, {} if cur == st.get("orig") else st)
        if self.notifier is not None:
            self.notifier.solved(f"{K_FAIL}:{what}", ts=ts, quiet=True)

    async def _write(self, what: str, st: dict, cur: float, value: int, now: float) -> int:
        tries = int(st.get("tries") or 0) + 1 if value == st.get("sent") else 1
        orig = st["orig"] if st.get("orig") is not None else cur
        name, unit = ROLE_LABELS[ROLES[what]], UNITS[what]
        wait = FIXED_S if st.get("fixed") else RETRY_S[min(tries, len(RETRY_S)) - 1]
        st = {**st, "orig": orig, "sent": value, "ts": int(now), "tries": tries, "due": now + wait}
        self._save(what, st)
        try:
            await self.control.set_limit(what, value, f"{name} {cur:g} → {value} {unit}")
        except Exception as err:  # noqa: BLE001 – nächster Versuch nach dem Abstand
            log.warning("Kessel: %s %s %s nicht geschrieben (%s)", name, value, unit, err)
        else:
            log.info("Kessel: %s %g → %s %s geschrieben (%d. Versuch)", name, cur, value, unit, tries)
        return 1

    def _save(self, what: str, st: dict) -> None:
        self.state[what] = st
        self.store.put(KV, self.state)

    def as_dict(self, now: float | None = None) -> dict:
        """Für die Karten: höchste Heizwassertemperatur und je Wert Kessel, Grenze und Stand."""
        now = time.time() if now is None else now
        own, hyst = boiler_top(self.eng), num(self.eng._boiler(ROLES["hyst"]))
        flow = int(min(self.eng.cfg.max_flow_temp, own or self.eng.cfg.max_flow_temp))
        out = {"flow_max": flow, "hyst": hyst, "top": None if hyst is None else round(flow + hyst),
               "blocked": self.blocker(now), "values": {}}
        for what in ROLES:
            st = self.state.get(what) or {}
            out["values"][what] = {"entity": self.entities.get(what), "current": self.current(what),
                                   "want": wanted(what, self.eng.cfg), "orig": st.get("orig"),
                                   "open": bool(st.get("tries")), "tries": st.get("tries") or 0,
                                   "fixed": bool(st.get("fixed"))}
        return out


class LimitWrite:
    """Teil von ``Control`` (0.80): ``number.set_value`` auf Heiztemperatur und Ausschaltdifferenz des Kessels."""

    limits: dict[str, str] = {}

    def _limit_entities(self, boiler: dict) -> dict[str, str]:
        """Die erlaubten Ziele – nie Vorlauf-Soll, Warmwasser-Soll oder Antipendelzeit."""
        other = {self.flow_entity, self.dhw_entity, self.period_entity}
        return {w: e for w, e in (boiler.get("limits") or {}).items() if e.startswith("number.") and e not in other}

    def _check_limit(self, entity_id: str, data: dict) -> None:
        """Nur ``value``, ganze Grad: Heiztemperatur 35 °C…``max_flow_temp``, Ausschaltdifferenz 0…``HYST_MAX`` (auch
        der Wert von vorher), in den Grenzen der Entität; Name bzw. Rolle müssen passen, gesperrt wie das Vorlauf-Soll."""
        what = next(w for w, e in self.limits.items() if e == entity_id)
        value, state, name = data.get("value"), self._state(entity_id), ROLE_LABELS[ROLES[what]]
        lo, hi = (FLOW_MIN, max(int(self.flow_max or 0), FLOW_MIN)) if what == "top" else (0, HYST_MAX)
        whole = isinstance(value, int) and not isinstance(value, bool)
        if set(data) != {"value"} or not whole or not lo <= value <= hi:
            raise PermissionError(f"{name} {value!r} gesperrt – nur ganze Grad von {lo} bis {hi}")
        problem = (eg.wrong_role(entity_id, None, ROLES[what], eg.other_names(ROLES[what]), f"„{name}“")
                   or eg.state_problem(entity_id, state))
        if problem:
            raise PermissionError(f"{problem} – gesperrt")
        attrs = state.get("attributes") or {}
        e_lo, e_hi = num(attrs.get("min")), num(attrs.get("max"))
        if (e_lo is not None and value < e_lo) or (e_hi is not None and value > e_hi):
            raise PermissionError(f"{name} {value} außerhalb der Grenzen von {entity_id}")
        self._boiler_guard(entity_id, name)

    async def set_limit(self, what: str, value: int, reason: str) -> None:
        """Heiztemperatur („top“) bzw. Ausschaltdifferenz („hyst“) schreiben – Prüfung in ``_check_limit``."""
        if what not in self.limits:
            raise PermissionError("Begrenzung: Schreiben gesperrt (nicht „Kessel über HeatPilot“ oder keine Entität)")
        await self._call("number", "set_value", self.limits[what], {"value": value}, reason, action=ACT_SET)
