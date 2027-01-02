"""Spülphase nach der nachgeholten Desinfektion (seit 0.83) und der mit dem Knopf (seit 0.85): heißes Wasser auch in
Leitungen und Zapfstellen.

Die Desinfektion erhitzt nur den Speicher. War das Haus lange leer, stand auch in den Leitungen Wasser – sie werden erst
heiß, wenn jemand zapft. Eine große Zapfung leert den Speicher in wenigen Minuten (06.12.2026: 74 → 26 °C in 6 min), und
der Kessel lädt danach nur bis zum Komfortwert. Deshalb nach einer **nachgeholten** Desinfektion (``dhw_away``) und
nach der mit dem Knopf (``disinfect_now``), nicht nach der wöchentlichen:

1. ``begin``: Der Speicher ist heiß – vormerken.
2. ``step``: Ist jemand da und wach, beginnt die Spülphase (``WINDOW_S``) mit einer Mitteilung. Ist in ``WAIT_S``
   niemand da, entfällt sie – der Speicher ist dann nicht mehr sicher heiß genug.
3. Fällt der Speicher in dieser Zeit unter ``COLD_C`` (nur durch Zapfen möglich: Auskühlen dauert viel länger), drückt
   HeatPilot den Schalter „Desinfizieren“ **einmal** noch einmal: Der Kessel lädt sofort mit voller Leistung wieder bis zur
   Desinfektionstemperatur. Läuft sein Programm noch, lädt er ohnehin – dann wartet HeatPilot. Ebenso, solange das Haus
   kalt ist (seit 0.84.7, ``dhw_away.house_cold``): Dann braucht es den Kessel für die Räume.

Halten kann der Kessel die Temperatur beim Zapfen nicht (18 kW reichen bei 70 °C nur für etwa 4 l/min). Scheitert das
Einschalten, gibt es eine Zeile im Protokoll, keine Meldung: Desinfiziert ist der Speicher schon. Der Stand liegt in
``DisinfectControl.state["flush"]``: {ready, until, again}.
"""

from __future__ import annotations

import logging

from . import dhw_away
from . import disinfect_rule as rule
from .dhw_rule import _c
from .disinfect_status import ACT_ABORT

log = logging.getLogger(__name__)

WINDOW_S = 3 * 3600   # so lange dauert die Spülphase (Ingo, 25.12.2026)
WAIT_S = 12 * 3600    # so lange nach dem Aufheizen darf sie noch beginnen
COLD_C = 60.0         # darunter wieder aufheizen
OVER_K = 6.0          # der Kessel heizt nach dem Erreichen weiter (06.12.2026: 75,9 °C bei eingestellten 70 °C)
PENDING = "spülphase"  # Kennung des vorgemerkten Schaltvorgangs (statt eines Termins)
N_FLUSH = "disinfect_flush"


def peak(temp: float) -> str:
    """Wie heiß das Wasser wird – für die Mitteilungen."""
    return f"bis etwa {_c(temp + OVER_K)} °C heiß"


def begin(ctl, ts: int, run: dict) -> None:
    """Desinfektion gelungen: War es eine nachgeholte oder die mit dem Knopf, die Spülphase vormerken."""
    if run.get("late") or run.get("hand"):
        ctl.state["flush"] = {"ready": ts}


def _start(ctl, ts: int, flush: dict) -> None:
    flush["until"] = ts + WINDOW_S
    if ctl.notifier is not None:
        ctl.notifier.info(N_FLUSH, "Speicher ist heiß – jetzt die Leitungen spülen: jede Zapfstelle 3 bis 5 min ganz auf "
                                   f"heiß. Vorsicht, das Wasser wird {peak(rule.reach(ctl.eng)[0])}")


def step(ctl, ts: int) -> None:
    """Im Takt von ``DisinfectControl.plan``: beginnen, enden oder das zweite Aufheizen vormerken."""
    st, flush = ctl.state, ctl.state.get("flush")
    if not flush:
        return
    if ctl.mode != "heatpilot" or ts >= flush.get("until", flush["ready"] + WAIT_S):
        st.pop("flush")
        return
    if "until" not in flush:
        if not dhw_away.needed(ctl.eng):
            return
        _start(ctl, ts, flush)
    tank = ctl.tank()
    if flush.get("again") or ctl.pending or st.get("run") or tank is None or tank >= COLD_C:
        return
    if ctl.eng.control_loop is not None and ctl.eng.dhw_rec is None:
        return  # gerade gestartet: ob das Haus kalt ist, weiß erst der erste Takt
    running = (ctl.eng.states.get(ctl.entity_id) or {}).get("state") == "on"
    if not running and rule.blocker(ctl.eng, ctl.entity_id) is None and not dhw_away.house_cold(ctl.eng):
        ctl.pending = PENDING


async def again(ctl, ts: int) -> bool:
    """Zum zweiten Mal aufheizen – höchstens einmal je Spülphase, auch wenn das Schalten scheitert."""
    flush = ctl.state.get("flush")
    if not flush or flush.get("again"):
        return False
    flush["again"] = ts
    ctl._save()
    temp, tank = rule.reach(ctl.eng)[0], ctl.tank()
    try:
        await ctl.control.start_disinfect(f"Spülphase: Speicher {_c(tank)} °C, wieder auf {_c(temp)} °C")
    except Exception as err:  # noqa: BLE001 – der Speicher ist schon desinfiziert: nur protokollieren
        text = f"Spülphase: nicht wieder aufgeheizt ({str(err).strip() or type(err).__name__})"
        ctl._log(ts, ACT_ABORT, tank, text)
        log.warning(text)
        return False
    log.info("Spülphase: Speicher %s °C – Kessel heizt noch einmal auf %s °C", _c(tank), _c(temp))
    return True
