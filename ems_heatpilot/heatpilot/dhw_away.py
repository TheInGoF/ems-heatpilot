"""Warmwasser im leeren Haus (seit 0.82): Speicher auskühlen lassen, Desinfektion aussetzen und nachholen.

Ist niemand zu Hause und keine Ankunft in Sicht, braucht niemand warmes Wasser. Bis 0.81 hielt der Kessel den Speicher
trotzdem über dem Minimum (rund 1,4 kWh am Tag) und desinfizierte ihn jede Woche (6–9 kWh). Seit 0.82:

* **Auskühlen** (``low_ok``): Das Soll geht auf ``dhw_rule.LOW_C`` statt auf Minimum + Hysterese – der Kessel lädt dann
  praktisch nie, nur als Frostschutz. Rechtzeitig vor der Ankunft gilt wieder Komfort (``dhw_target``); ein kalter
  Speicher beginnt entsprechend früher (``cold``). Bedingung: Die Entität lässt den Wert zu, und der Kessel hat ihn in
  den letzten ``LOW_RETRY_S`` nicht abgelehnt (``DhwControl`` prüft jeden Schreibvorgang) – sonst gilt das Minimum.
* **Desinfektion aussetzen** (``postpones``): Ist das Haus zum Termin seit mindestens ``EMPTY_S`` leer oder Urlaub,
  schaltet ``DisinfectControl`` nicht ein, sondern merkt den Termin vor (``owed``). Nachgeholt wird er, sobald Warmwasser
  wieder gebraucht wird: vor einer erkannten Ankunft oder wenn jemand da ist. Bei kurzer Abwesenheit bleibt der Termin.

Nur Regeln, schreibt nichts.
"""

from __future__ import annotations

from .dhw_rule import LOW_C
from .dhw_target import VACATION
from .values import num

EMPTY_S = 24 * 3600         # so lange muss das Haus leer sein, bis ein Desinfektionstermin ausfällt (Urlaub: sofort)
LOW_RETRY_S = 7 * 86400     # lehnt der Kessel das tiefe Soll ab, so lange nicht wieder versuchen
WAITS = "niemand zu Hause – HeatPilot holt sie nach, sobald jemand kommt"
PAUSED = "im leeren Haus ausgesetzt, wird bei der Rückkehr nachgeholt"


def low_ok(eng, now: float) -> bool:
    """Darf das Speicher-Soll im leeren Haus auf ``LOW_C``? Nicht ohne Entität, nicht unter deren Mindestwert und nicht,
    solange eine Ablehnung durch den Kessel gilt."""
    ctl = getattr(eng, "dhw_control", None)
    if ctl is None or not ctl.entity_id:
        return False
    low = num(((eng.states.get(ctl.entity_id) or {}).get("attributes") or {}).get("min"))
    refused = ctl.state.get("low_refused")
    return (low is None or low <= LOW_C) and not (refused is not None and 0 <= now - refused < LOW_RETRY_S)


def owed(eng) -> dict | None:
    """Ausgesetzter Desinfektionstermin, der noch nachzuholen ist ({due, label, since})."""
    return (getattr(getattr(eng, "disinfect_control", None), "state", None) or {}).get("owed")


def options(eng, now: float) -> dict:
    """Angaben für ``dhw_target.recommend`` (Takt und Vorschau): Auskühlen erlaubt, Desinfektion nachzuholen,
    Speichertemperatur, wenn er unter das Minimum ausgekühlt ist."""
    tank = num(eng._boiler("dhw_temp"))
    return {"low": low_ok(eng, now), "owed": owed(eng) is not None,
            "cold": tank if tank is not None and tank < eng.cfg.dhw_min_temp else None}


def _empty_since(eng) -> float | None:
    """Seit wann alle Personen weg sind – None, wenn jemand da oder unbekannt ist."""
    people = list(eng.persons.values())
    if not people or any(p.home is not False or p._away_since is None for p in people):
        return None
    return max(p._away_since for p in people).timestamp()


def postpones(eng, now: float) -> bool:
    """Desinfektion jetzt aussetzen? Niemand da, keine Ankunft in Sicht (``away`` der Empfehlung) und das Haus seit
    ``EMPTY_S`` leer oder Urlaub."""
    rec = eng.dhw_rec or {}
    if not rec.get("away"):
        return False
    since = _empty_since(eng)
    return rec.get("why") == VACATION or (since is not None and now - since >= EMPTY_S)


def needed(eng) -> bool:
    """Wird wieder warmes Wasser gebraucht (jemand da und wach oder Ankunft bzw. Aufstehen nahe)?"""
    rec = eng.dhw_rec
    return rec is not None and not rec.get("away") and not rec.get("drop")
