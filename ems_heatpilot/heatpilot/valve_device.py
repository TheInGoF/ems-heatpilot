"""Direkt steuerbare Heizkörperventile am HA-Gerät erkennen, auch bei Zigbee2MQTT.

Eine Ventilstellung ist ein Schreibziel. Der Name allein oder eine beliebige Prozentzahl
reicht daher nicht. Nur eindeutig benannte number-Entitäten am selben Gerät vorschlagen.
"""

from __future__ import annotations

import re

from . import room_lead
from .values import num

_POSITION = re.compile(r"(?:^| )(?:valve (?:position|opening|pos)|ventil ?(?:stellung|position|öffnung|oeffnung))"
                       r"(?: percent| prozent)?(?: [0-9]+)?$")
_MANUAL = re.compile(r"(?:^| )manual mode$")
_LIMIT = re.compile(r"\b(?:max|min|maximum|minimum|limit|offset|calibration|grenze|korrektur)\b")


def shelly(climate: str, idx) -> bool:
    """HA meldet beim SBTR-001AEU die Integration mqtt. Hersteller und Modell stehen am Gerät."""
    if idx.entity.get(climate, {}).get("platform") == room_lead.SHELLY:
        return True
    dev = idx.device_of(climate)
    model = f"{dev.get('model') or ''} {dev.get('model_id') or ''}".lower()
    return "sbtr-001aeu" in model or (str(dev.get("manufacturer") or "").lower().startswith("shelly")
                                     and any(k in model for k in ("trv", "radiator valve", "heizkörper")))


def _matches(eid: str, reg: dict, state: dict) -> bool:
    if reg.get("disabled_by") or not state or not room_lead.NUMBER.fullmatch(eid):
        return False
    attrs = state.get("attributes") or {}
    unit = attrs.get("unit_of_measurement")
    lo, hi = num(attrs.get("min")), num(attrs.get("max"))
    if unit not in ("%", None, "") or lo not in (0, None) or hi not in (100, None):
        return False
    if unit != "%" and (lo, hi) != (0, 100):
        return False
    names = (reg.get("translation_key"), reg.get("original_name"), attrs.get("friendly_name"), eid)
    labels = [re.sub(r"[\W_]+", " ", str(v).lower()).strip() for v in names if v]
    return not any(_LIMIT.search(v) for v in labels) and any(_POSITION.search(v) for v in labels)


def info(climate: str, idx, states: dict) -> dict:
    """Gleiche Erkennung für die Geräteauswahl und beim Speichern."""
    hits = [e for e in idx.siblings(climate, "number.") if _matches(e, idx.entity[e], states.get(e))]
    return {"valve_only": shelly(climate, idx), "valve_suggestion": hits[0] if len(hits) == 1 else None,
            "valve_ambiguous": len(hits) > 1}


def manual_switches(rooms, idx) -> dict[str, str]:
    """{Ventil-Entität: Schalter „Manual mode“} am selben Gerät (Shelly TRV über Zigbee2MQTT, 0.80) – nur der direkt
    geführten Ventile, nur bei genau einem Treffer."""
    out = {}
    for valve in room_lead.valve_rooms(rooms):
        hits = []
        for eid in idx.siblings(valve, "switch."):
            reg = idx.entity[eid]
            names = [re.sub(r"[\W_]+", " ", str(v).lower()).strip()
                     for v in (reg.get("translation_key"), reg.get("original_name"), eid) if v]
            if not reg.get("disabled_by") and any(_MANUAL.search(n) for n in names):
                hits.append(eid)
        if len(hits) == 1:
            out[valve] = hits[0]
    return out


def resolve(d: dict, idx, states: dict, existing=()) -> dict:
    """Vor clean_room ergänzen. Manuelle Belegungen behalten, Zweifelsfälle von Hand zuordnen."""
    climate = str(d.get("climate") or "").strip()
    if not climate.startswith("climate.") or str(d.get("valve_pos") or "").strip():
        return d
    lead = str(d.get("lead") or "").lower().strip()
    direct = lead == "ventil"
    # Bereits gespeicherte Geräte nie bei einer anderen Einstellungsänderung auf Direktbetrieb umstellen.
    if not direct and (lead not in ("temp", "") or climate in existing or not shelly(climate, idx)):
        return d
    found = info(climate, idx, states)
    if pos := found["valve_suggestion"]:
        return {**d, "valve_pos": pos, "lead": "ventil"}
    if direct:
        why = "mehrere Ventilstellungen" if found["valve_ambiguous"] else "keine eindeutige Ventilstellung"
        raise ValueError(f"{climate}: {why} am Gerät gefunden. Bitte „Valve position“ (number, 0–100 %) wählen.")
    return d
