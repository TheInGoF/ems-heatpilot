"""Warmwasser im leeren Haus (seit 0.82): Speicher auskühlen lassen, Desinfektion aussetzen und nachholen.

Ist niemand zu Hause und keine Ankunft in Sicht, braucht niemand warmes Wasser. Bis 0.81 hielt der Kessel den Speicher
trotzdem über dem Minimum (rund 1,4 kWh am Tag) und desinfizierte ihn jede Woche (6–9 kWh). Seit 0.82:

* **Auskühlen** (``low_set``): Das Soll geht auf ``dhw_rule.LOW_C`` statt auf Minimum + Hysterese – der Kessel lädt dann
  praktisch nie, nur als Frostschutz. Rechtzeitig vor der Ankunft gilt wieder Komfort (``dhw_target``); ein kalter
  Speicher beginnt entsprechend früher (``cold``). Macht der Kessel aus dem Wert einen höheren (30 °C am 25.12.2026),
  ist das sein kleinster: Er gilt dann im leeren Haus (0.82.1, ``lowest``), nach ``LOW_RETRY_S`` ein neuer Versuch.
* **Desinfektion aussetzen** (``postpones``): Ist das Haus zum Termin seit mindestens ``EMPTY_S`` leer oder Urlaub,
  schaltet ``DisinfectControl`` nicht ein, sondern merkt den Termin vor (``owed``). Nachgeholt wird er, sobald jemand da
  und wach ist (``needed``, seit 0.83 nicht mehr schon vor der Ankunft: Unterwegs gehört der Kessel den Räumen, und
  kommt doch niemand, wäre die Wärme verloren). Bei kurzer Abwesenheit bleibt der Termin.
* **Räume zuerst** (``rooms_first``, seit 0.84.7): Die Desinfektion belegt den Kessel 35–50 min, so lange bekommt kein
  Raum Wärme. Bis 0.84.6 begann sie in der Minute der Ankunft, und das Haus blieb kalt. Fehlt den Räumen im Mittel mehr
  als ``COLD_K``, wartet sie – höchstens ``ROOMS_MAX_S``, dann geht das hygienisch sichere Wasser vor.

Nur Regeln, schreibt nichts.
"""

from __future__ import annotations

from . import dhw_lead, room_contacts
from .dhw_rule import LOW_C
from .dhw_target import VACATION
from .values import num

EMPTY_S = 24 * 3600         # so lange muss das Haus leer sein, bis ein Desinfektionstermin ausfällt (Urlaub: sofort)
LOW_RETRY_S = 7 * 86400     # nimmt der Kessel ``LOW_C`` nicht an, so lange gilt sein kleinster Wert
COLD_K = 1.0                # fehlt den Räumen im Mittel mehr, ist das Haus kalt
SETTLE_S = 600              # so lange nach der Rückkehr, bis die Räume sicher ihr neues Soll haben
ROOMS_MAX_S = 4 * 3600      # länger wartet die Desinfektion nicht auf warme Räume
ROOMS = "die Räume sind noch kalt und gehen vor (höchstens 4 h)"
SETTLES = "gerade kam jemand nach Hause – HeatPilot prüft, ob die Räume warm sind"
WAITS = "niemand zu Hause – HeatPilot holt sie nach, sobald jemand da ist"
PAUSED = "im leeren Haus ausgesetzt, wird bei der Rückkehr nachgeholt"


def low_set(eng, now: float) -> float | None:
    """Kleinstes Speicher-Soll fürs leere Haus: ``LOW_C``, sonst der Mindestwert der Entität bzw. der Wert, den der
    Kessel zuletzt daraus gemacht hat (``lowest``). None ohne Entität: Es gilt das Minimum."""
    ctl = getattr(eng, "dhw_control", None)
    if ctl is None or not ctl.entity_id:
        return None
    low = num(((eng.states.get(ctl.entity_id) or {}).get("attributes") or {}).get("min"))
    lowest = ctl.state.get("lowest")
    if lowest and 0 <= now - lowest["ts"] < LOW_RETRY_S:
        return lowest["value"]
    return LOW_C if low is None else max(low, LOW_C)


def owed(eng) -> dict | None:
    """Ausgesetzter Desinfektionstermin, der noch nachzuholen ist ({due, label, since})."""
    return (getattr(getattr(eng, "disinfect_control", None), "state", None) or {}).get("owed")


def options(eng, now: float) -> dict:
    """Angaben für ``dhw_target.recommend`` (Takt und Vorschau): kleinstes Soll, Speichertemperatur, wenn er unter das
    Minimum ausgekühlt ist, und die gespeicherten Ladungen (0.84.2, ``dhw_lead``)."""
    tank = num(eng._boiler("dhw_temp"))
    return {"low": low_set(eng, now), "cold": tank if tank is not None and tank < eng.cfg.dhw_min_temp else None,
            "seen": dhw_lead.seen(eng, now)}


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
    """Ist jemand da (ohne Personen in den Einstellungen: ja) und wach? Dann wird heißes Wasser gebraucht."""
    rec, people = eng.dhw_rec, list(eng.persons.values())
    return (rec is not None and not rec.get("away") and not rec.get("drop")
            and (not people or any(p.home for p in people)))


def house_cold(eng) -> bool:
    """Fehlt den Räumen im Mittel mehr als ``COLD_K`` bis zum Soll? Zu warme Räume zählen 0, gelüftete gar nicht. Das
    Mittel, damit ein einzelner Raum, der nie ganz warm wird, die Desinfektion nicht aufhält."""
    gaps = [max(x[2] - x[1], 0.0) for r in eng.found.rooms if not r.ems and not room_contacts.paused(eng, r)
            and (x := eng.room_reading(r)) is not None and None not in x[1:3]]
    return bool(gaps) and sum(gaps) / len(gaps) > COLD_K


def rooms_first(eng, ts: float, since: float, back: bool) -> str | None:
    """Warum die Desinfektion noch auf die Räume wartet – None: Sie darf laufen. ``since``: Beginn des Wartens;
    ``back``: nachgeholt nach der Rückkehr, da stellt der nächste Takt das Raumsoll erst um (``SETTLE_S``)."""
    if not eng.found.rooms or ts - since >= ROOMS_MAX_S:
        return None
    if house_cold(eng):
        return ROOMS
    return SETTLES if back and ts - since < SETTLE_S else None
