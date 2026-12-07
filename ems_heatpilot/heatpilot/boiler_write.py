"""Schreibwege zum Kessel in ``Control`` (seit 0.77 eigene Datei, vorher in ``control.py``): Vorlauf-Soll und
Heizbetrieb (Weg B, seit 0.41) und der Knopf „Heizen einschalten“ (0.77, ``heat_stop``).

``BoilerWrite`` ist ein Teil von ``Control`` (wie ``boiler_period.PeriodWrite``) und braucht dessen ``flow_entity``,
``heat_entity``, ``flow_max``, ``floors``, ``flow_pump``, ``boiler_lock``, ``release_entity``, ``_state`` und ``_call``:

* ``number.set_value`` auf die eine Entität des Vorlauf-Solls (``set_flow``/``_check_flow``): ganzzahlig, 35 °C bis
  ``max_flow_temp`` und höchstens die Fußboden-Grenze mit den Messwerten von jetzt (``floor_limit.flow_cap``), bei
  „nur Pumpe“ genau ``PUMP_FLOW``; innerhalb der Grenzen der Entität, gesperrt, solange ein Regler am Bus ist.
* ``switch.turn_on``/``turn_off`` auf die eine Entität des Heizbetriebs (``set_heating``/``_check_heating``);
  eingeschaltet wird nur, wenn das Vorlauf-Soll am Kessel höchstens bei der Grenze liegt (``_flow_safe``).
* ``switch.turn_off`` auf die eine Entität „Heizen abschalten“ von EMS-ESP (``release_heating_off``, 0.77): nur
  ausschalten, nur auf Knopfdruck, nie von selbst – Prüfung in ``heat_stop.check_call``.
"""

from __future__ import annotations

import math
import time

from . import boiler_entity, floor_limit, heat_stop
from .boiler_rule import CHECK_MAX_S, CHECK_TOL_K, FLOW_MIN, PUMP_FLOW
from .values import num


class BoilerWrite:
    """Teil von ``Control``: Vorlauf-Soll, Heizbetrieb und „Heizen einschalten“ – sonst nichts am Kessel."""

    flow_entity: str | None = None
    heat_entity: str | None = None
    release_entity: str | None = None

    def _boiler_guard(self, entity_id: str, what: str) -> None:
        """Weg B: gesperrt ohne Schalter „heatpilot“, für eine andere Entität und solange ein Regler am Bus ist."""
        if self.boiler_lock is not None and (why := self.boiler_lock()):
            raise PermissionError(f"{what} auf {entity_id} gesperrt: {why}")

    def _flow_hi(self) -> tuple[int, str | None]:
        """Höchstes Vorlauf-Soll jetzt: ``max_flow_temp`` und die Fußboden-Grenze mit den Messwerten von jetzt
        (``floor_limit.flow_cap``) – mit dem Grund, wenn die Fußboden-Grenze tiefer liegt."""
        hi = int(self.flow_max)
        cap, why = floor_limit.flow_cap(self.floors, floor_limit.read(self.floors, self.states))
        if cap is not None and math.floor(cap + 1e-9) < hi:
            return math.floor(cap + 1e-9), why
        return hi, None

    def _check_flow(self, entity_id: str, data: dict) -> None:
        """Vorlauf-Soll (Weg B): nur die eine Entität, nur ``value``, ganzzahlig, 35 °C ≤ Wert ≤ ``max_flow_temp`` (bzw.
        seit 0.46.5 „nur Pumpe“: genau ``PUMP_FLOW`` bzw. der Mindestwert der Entität, unter 35 °C, wenn erlaubt) und
        ≤ Fußboden-Grenze jetzt (``floor_limit.flow_cap`` mit den Messwerten), innerhalb der Grenzen der Entität; die
        Entität muss taugen (``boiler_entity.flow_problem``). Alles andere hart abgewiesen."""
        if not self.flow_entity or entity_id != self.flow_entity or self.flow_max is None:
            raise PermissionError(f"number.set_value auf {entity_id} ist gesperrt – nur das Vorlauf-Soll bei „Kessel "
                                  "über HeatPilot“")
        value, (hi, why) = data.get("value"), self._flow_hi()
        whole = isinstance(value, int) and not isinstance(value, bool)
        attrs = self._state(entity_id).get("attributes") or {}
        e_lo, e_hi = num(attrs.get("min")), num(attrs.get("max"))
        # nur Pumpe (0.46.5): genau ``PUMP_FLOW`` bzw. der Mindestwert der Entität darüber, unter 35 °C
        idle = PUMP_FLOW if e_lo is None else max(PUMP_FLOW, math.ceil(e_lo - 1e-9))
        pump = whole and self.flow_pump and value == idle < FLOW_MIN
        if set(data) != {"value"} or not whole or not (FLOW_MIN <= value <= hi or pump):
            limit = f" ({why})" if why else ""
            raise PermissionError(f"Vorlauf-Soll {value!r} gesperrt – nur ganze Grad von {FLOW_MIN} bis {hi} °C{limit}")
        problem = boiler_entity.flow_problem(entity_id, self._state(entity_id))
        if problem:
            raise PermissionError(f"{problem} – gesperrt")
        if (e_lo is not None and value < e_lo) or (e_hi is not None and value > e_hi):
            raise PermissionError(f"Vorlauf-Soll {value} °C außerhalb der Grenzen von {entity_id}")
        self._boiler_guard(entity_id, "Vorlauf-Soll")

    def _check_heating(self, entity_id: str, data: dict, on: bool = False) -> None:
        """Heizbetrieb (Weg B): nur die eine ``switch``-Entität, ohne Daten; sie muss taugen (``heat_problem``).
        Einschalten nur, wenn das Vorlauf-Soll am Kessel nicht über der Grenze liegt (``_flow_safe``)."""
        if not self.heat_entity or entity_id != self.heat_entity or data:
            raise PermissionError(f"switch auf {entity_id} ist gesperrt – nur der Heizbetrieb bei „Kessel über "
                                  "HeatPilot“")
        problem = boiler_entity.heat_problem(entity_id, self._state(entity_id))
        if problem:
            raise PermissionError(f"{problem} – gesperrt")
        if on and (why := self._flow_safe()):
            raise PermissionError(f"Heizbetrieb an gesperrt: {why}")
        self._boiler_guard(entity_id, "Heizbetrieb")

    def _flow_safe(self) -> str | None:
        """Darf der Heizbetrieb an? None = ja: Das Vorlauf-Soll laut Home Assistant liegt höchstens bei der Grenze
        jetzt, oder HeatPilot hat in den letzten 5 min einen Wert bis zur Grenze geschrieben (Home Assistant zeigt ihn
        oft erst Sekunden später). Sonst der Grund – über der Grenze bzw. unbekannt heizt der Kessel womöglich zu heiß
        in einen Fußboden."""
        if not self.flow_entity or self.flow_max is None:
            return "kein Vorlauf-Soll zum Prüfen"
        hi, why = self._flow_hi()
        sent = self._flow_sent
        if sent is not None and time.time() - sent[1] <= CHECK_MAX_S and sent[0] <= hi:
            return None
        shown = num(self._state(self.flow_entity).get("state"))
        if shown is None:
            return "Vorlauf-Soll am Kessel unbekannt"
        if shown > hi + CHECK_TOL_K:
            return f"Vorlauf-Soll am Kessel {shown:g} °C liegt über {hi} °C{f' ({why})' if why else ''}"
        return None

    async def set_flow(self, value: int, reason: str) -> None:
        """Vorlauf-Soll schreiben (Weg B, seit 0.41): ``number.set_value`` – Prüfung in ``_check_flow``."""
        if not self.flow_entity:
            raise PermissionError("Vorlauf-Soll: Schreiben gesperrt (Schalter nicht „heatpilot“ oder keine Entität)")
        await self._call("number", "set_value", self.flow_entity, {"value": value}, reason, action="flow_set")

    async def set_heating(self, on: bool, reason: str) -> None:
        """Heizbetrieb schalten (Weg B, seit 0.41): ``switch.turn_on``/``turn_off`` – Prüfung in ``_check_heating``."""
        if not self.heat_entity or not isinstance(on, bool):
            raise PermissionError("Heizbetrieb: Schalten gesperrt (Schalter nicht „heatpilot“ oder keine Entität)")
        await self._call("switch", "turn_on" if on else "turn_off", self.heat_entity, {}, reason,
                         action="heating_on" if on else "heating_off")

    async def release_heating_off(self, reason: str) -> None:
        """Knopf „Heizen einschalten“ (0.77): ``switch.turn_off`` auf die eine Entität „Heizen abschalten“ – Prüfung in
        ``_call`` (``heat_stop.check_call``). Gilt in jedem Modus: Es hebt nur die Sperre von EMS-ESP auf, das
        Vorlauf-Soll setzt danach wie sonst HeatPilot bzw. der Kessel selbst."""
        if not self.release_entity:
            raise PermissionError(heat_stop.NO_ENTITY)
        await self._call("switch", "turn_off", self.release_entity, {}, reason, action=heat_stop.ACT_RELEASE)
