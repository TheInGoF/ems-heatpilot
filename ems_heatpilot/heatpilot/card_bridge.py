"""Brücke zu den HeatPilot-Karten in Home Assistant (seit 0.56, Repository ``heatpilot-card`` über HACS).

Die Karten laufen im Browser in Home Assistant, nicht im Add-on – sie lesen nur Entitäten und schreiben Befehle in
einen Helfer. Darum stellt HeatPilot bereit:

* ``sensor.heatpilot_raum_<raum>`` je Raum (``rooms``, seit 0.56.3 nach dem Raumnamen in HeatPilot, z. B.
  ``sensor.heatpilot_raum_kleines_bad``; Sensoren mit altem Namen entfernt ``publish`` einmal): Zustand = Ist-Temperatur, Attribute wie die Raumkachel der
  HeatPilot-Seite – Soll, Betriebsart, heizt, Ventil, Luftfeuchte, Phase und Wunsch-Soll der Steuerung, nächster
  Wechsel, Boost (Soll, Ende, Restzeit), Klima-Entität, Heizkreis von EMS-ESP (nur Anzeige).
* ``sensor.heatpilot_boost`` (``boost``): Zahl der Räume mit Boost; Attribute: die laufenden Boosts, die Grenzen für
  Soll und Dauer, das Ergebnis des letzten Befehls (``last``).
* ``sensor.heatpilot_modus`` (seit 0.62, ``override.sensor``): Override „nur jetzt“ – nacht, anwesend, abwesend
  oder auto, mit Ende (``until``).
* ``sensor.heatpilot_hinweise`` (seit 0.75, ``hints``): anstehende Hinweise für die Karte „Hinweise“ – Zustand = Zahl,
  Attribut ``items``: Lüften (``mold.hints``, nie als Meldung aufs Handy) und die offenen Probleme des Problem-Sensors,
  seit 0.75.1 je mit Gruppe (``group_of``: lueften, ventile, kessel, warmwasser, thermostate, sonstiges) – die Karte
  zeigt nur die gewählten.
* ``input_text.heatpilot_befehl`` (``ensure_command``): legt HeatPilot einmal als Helfer an (WebSocket
  ``input_text/create``). Die Karte schreibt einen Befehl als JSON hinein, z. B.
  ``{"a": "boost", "rooms": ["climate.wohnzimmer"], "temp": 22, "minutes": 120, "n": 1730000000}`` (``n`` macht
  gleiche Befehle unterscheidbar). HeatPilot führt ihn aus (``heat_actions`` – dieselbe Stelle wie die Seite), leert
  das Feld und meldet das Ergebnis in ``sensor.heatpilot_boost`` → ``last``. Aktionen: boost, schedule, temp, mode,
  override. Seit 0.75.3 nennt die Karte Räume auch als Nummer (``order`` des Raum-Sensors, ``_climates``): Der Helfer
  fasst 255 Zeichen, mehrere lange Entitäten passten nicht hinein.
* ``GET api/cards`` (``routes``, seit 0.56.4): Stand für Einstellungen → Haus → „Karten für Home Assistant“ –
  Helfer vorhanden, Raum-Sensoren, Wetter-Entität, Link zum Repository.

Geschrieben wird nur an die eigenen Sensoren und den eigenen Helfer; an Tado und Kessel nur über ``control``.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
import time
import unicodedata

from . import control as control_mod
from . import heat_actions, mold, override, room_contacts, room_lead, room_modes
from .values import num

log = logging.getLogger(__name__)

COMMAND = "input_text.heatpilot_befehl"
BOOST = "sensor.heatpilot_boost"
HINTS = "sensor.heatpilot_hinweise"
GROUPS = (("valve_", "ventile"), ("room_write_failed", "thermostate"), ("boiler_", "kessel"), ("plant_", "kessel"),
          ("dhw_", "warmwasser"), ("disinfect_", "warmwasser"))  # 0.75.1: Gruppe je Meldung (Anfang des Schlüssels), sonst „sonstiges“
ROOM_PREFIX = "sensor.heatpilot_raum_"
CARD_ACTIONS = ("boost", "schedule", "temp", "mode", "override")  # Pause bleibt der HeatPilot-Seite (Admins) vorbehalten
REPO = "https://github.com/TheInGoF/heatpilot-card"
EVERY_S = 30


def slug(name: str) -> str:
    """Wie Home Assistant: klein, Umlaute ohne Punkte (ß → ss), alles andere zu „_“."""
    s = unicodedata.normalize("NFKD", str(name).replace("ß", "ss")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_") or "raum"


def room_entities(found_rooms) -> dict[str, str]:
    """Klima-Entität → Sensor nach dem Raumnamen; gleiche Namen bekommen _2, _3 …"""
    out, used = {}, set()
    for r in found_rooms:
        base = ROOM_PREFIX + slug(r.name)
        e, i = base, 2
        while e in used:
            e, i = f"{base}_{i}", i + 1
        used.add(e)
        out[r.climate] = e
    return out


def rooms(eng, ctl) -> list[tuple[str, object, dict]]:
    """(Entität, Zustand, Attribute) je Raum – wie die Raumkachel der HeatPilot-Seite."""
    targets = {r.climate: (eng.states.get(getattr(r, "thermostat", r.climate)) or {}).get("attributes", {}).get("temperature")
               for r in eng.found.rooms}
    boosts = {**(ctl.active(targets) if ctl else {}), **room_modes.boosts(eng.control_loop)}  # 0.73.3: auch eigene
    loop, managing = eng.control_loop, eng.cfg.is_managing()
    vp = getattr(eng, "valve_pid", None)  # ventilgeführte Räume: Wunsch-Öffnung, von Hand gehalten
    vps = (vp.as_dict().get("rooms") or {}) if vp is not None else {}
    out, names = [], room_entities(eng.found.rooms)
    for i, r in enumerate(eng.found.rooms):
        st = eng.states.get(getattr(r, "thermostat", r.climate)) or {}
        a, reading = st.get("attributes", {}), eng.room_reading(r)
        c = (loop.rooms if loop else {}).get(r.climate) or {}
        b, v = boosts.get(r.climate), vps.get(r.climate) or {}
        airing = room_contacts.paused(eng, r)
        temp = reading[1] if reading else (None if getattr(r, "fixed", False) else a.get("current_temperature"))
        # 0.77.2: ohne Temperatur „unknown“ – einen leeren Zustand lehnt HA ab (HTTP 400, Arbeitszimmer 1259× bis 05.12.)
        out.append((names[r.climate], "unknown" if temp is None else temp, {
            "friendly_name": f"HeatPilot {r.name}", "icon": "mdi:thermostat", "unit_of_measurement": "°C",
            "device_class": "temperature", "room": r.name, "order": i, "climate": r.climate, "mode": st.get("state"),
            "action": a.get("hvac_action"),
            "target": room_lead.valve_setpoint(eng, r, a.get("temperature")),
            "valve": reading[3] if reading else eng._val(r.heating_power),
            "room_id": getattr(r, "room_id", None), "thermostat": getattr(r, "thermostat", r.climate),
            "sensors": eng.room_sensors(r) if getattr(r, "sensors", None) else [],
            "temperature_mode": getattr(r, "temperature_mode", "avg"),
            "temperature_sensor": getattr(r, "temperature_sensor", None),
            "temperature_sources": getattr(r, "temperature_sources", None),
            "humidity": reading[4] if reading else num(a.get("current_humidity")), "modes": a.get("hvac_modes") or [],
            "managed": bool(r.managed), "lead": c.get("lead"), "phase": c.get("phase"), "desired": c.get("desired"),
            "next_change": c.get("next_change"), "next_phase": c.get("next_phase"), "ems": bool(r.ems),
            "managing": managing, "manual": bool(c.get("manual")), "manual_until": c.get("manual_until"),
            "contact_paused": airing,
            "paused": bool(c.get("paused")) or airing, "reach_c": c.get("reach_c"), "preheat_flow": c.get("preheat_flow"),
            "valve_calculation": v.get("calculation"),
            "valve_want": v.get("want"), "valve_hold": bool(v.get("hold")), "own": c.get("own"),  # 0.72: eigenes Climate
            "boost": None if not b else {"temp": b["temp"], "until": int(b["end"]), "left_min": b["left_min"]},
        }))
    return out


def boost(eng, ctl, last: dict | None) -> tuple[str, int, dict]:
    targets = {r.climate: (eng.states.get(getattr(r, "thermostat", r.climate)) or {}).get("attributes", {}).get("temperature")
               for r in eng.found.rooms}
    act = {**(ctl.active(targets) if ctl else {}), **room_modes.boosts(eng.control_loop)}  # 0.73.3: auch eigene
    names = {r.climate: r.name for r in eng.found.rooms}
    return BOOST, len(act), {
        "friendly_name": "HeatPilot Boost", "icon": "mdi:fire",
        "rooms": [{"climate": c, "room": names.get(c, c), "temp": b["temp"], "until": int(b["end"]),
                   "left_min": b["left_min"], "minutes": b.get("minutes")} for c, b in act.items()],
        "temp_min": control_mod.TEMP_MIN, "temp_max": control_mod.TEMP_MAX,
        "dur_min": control_mod.DUR_MIN, "dur_max": control_mod.DUR_MAX, "command": COMMAND, "last": last}


def group_of(key: str) -> str:
    """Gruppe einer Meldung für die Karte „Hinweise“ (0.75.1)."""
    return next((group for prefix, group in GROUPS if key.startswith(prefix)), "sonstiges")


def hints(eng) -> tuple[str, int, dict]:
    """Anstehende Hinweise (0.75): Lüften je zu feuchtem Raum, dazu die offenen Probleme – Zustand = Zahl."""
    items = mold.hints(getattr(eng, "control_loop", None), eng.found.rooms)
    notifier = getattr(eng, "notifier", None)
    items += [{"kind": "problem", "group": group_of(key), "room": None, "text": text}
              for key, text in (notifier.open_keys().items() if notifier is not None else ())]
    return HINTS, len(items), {"friendly_name": "HeatPilot Hinweise", "icon": "mdi:bell-badge-outline" if items
                               else "mdi:bell-outline", "items": items}


async def publish(app) -> int:
    """Raum-, Boost-, Modus- und Hinweis-Sensoren setzen; Zahl der gesetzten Sensoren."""
    eng = app.eng
    items = [*rooms(eng, app.control), boost(eng, app.control, getattr(app, "card_last", None)),
             override.sensor(eng.store), hints(eng)]  # 0.62: Modus „nur jetzt“, 0.75: Hinweise
    for entity, state, attrs in items:
        await app.ha.set_state(entity, state, attrs)
    keep = {e for e, _s, _a in items}  # Raum umbenannt oder entfernt, alte Namen (bis 0.56.2: nach Thermostat)
    for e in [e for e in eng.states if e.startswith(ROOM_PREFIX) and e not in keep]:
        await app.ha.remove_state(e)
        eng.states.pop(e, None)
    return len(items)


async def ensure_command(app) -> bool:
    """Den Befehls-Helfer einmal anlegen, wenn es ihn nicht gibt. True, wenn angelegt."""
    if app.eng.states.get(COMMAND) is not None:
        return False
    await app.ha.call({"type": "input_text/create", "name": "HeatPilot Befehl", "max": 255,
                       "icon": "mdi:console-line"})
    log.info("Befehls-Helfer %s für die HeatPilot-Karten angelegt", COMMAND)
    return True


async def step(app, now: float | None = None) -> bool:
    """Im Takt von ``main.live_loop``: Helfer sicherstellen, alle ``EVERY_S`` die Sensoren setzen."""
    now = time.time() if now is None else now
    if app.eng is None or now - getattr(app, "card_ts", 0) < EVERY_S - 1:
        return False
    if not getattr(app, "card_helper", False):
        app.card_helper = True  # einmal je Start versuchen – schlägt es fehl, bleiben die Karten nur Anzeige
        try:
            await ensure_command(app)
        except Exception as err:  # noqa: BLE001
            log.warning("Befehls-Helfer %s nicht angelegt (%s) – die Karten können dann nicht bedienen", COMMAND, err)
    await publish(app)
    app.card_ts = now
    return True


def parse(value) -> dict | None:
    """Befehl aus dem Helfer – None bei leer (gelöscht) oder unlesbar."""
    if not isinstance(value, str) or not value.strip() or value in ("unknown", "unavailable"):
        return None
    try:
        cmd = json.loads(value)
    except ValueError:
        return None
    return cmd if isinstance(cmd, dict) and cmd.get("a") in CARD_ACTIONS else None


def _climates(eng, cmd: dict) -> dict:
    """Räume als Nummer (``order`` des Raum-Sensors) in ihre Entität übersetzen – ``room`` und ``rooms``."""
    found = eng.found.rooms

    def one(v):
        if not isinstance(v, int) or isinstance(v, bool):
            return v
        if not 0 <= v < len(found):
            raise control_mod.ControlError("Raum unbekannt – Seite neu laden")
        return found[v].climate
    out = dict(cmd)
    if "room" in out:
        out["room"] = one(out["room"])
    if isinstance(out.get("rooms"), list):
        out["rooms"] = [one(v) for v in out["rooms"]]
    return out


async def handle(app, value) -> dict | None:
    """Befehl ausführen, Feld leeren, Ergebnis melden und die Sensoren gleich neu setzen."""
    cmd = parse(value)
    if cmd is None or app.eng is None or app.control is None:
        return None
    try:
        res = await heat_actions.run(app, cmd["a"], _climates(app.eng, cmd))
        errs = [str(e) for e in res.get("errors") or []]
        last = {"ok": bool(res.get("ok", True)), "action": cmd["a"], "text": "; ".join(errs) or res.get("hint")}
    except control_mod.ControlError as err:
        last = {"ok": False, "action": cmd["a"], "text": str(err)}
    app.card_last = {**last, "n": cmd.get("n"), "ts": int(time.time())}
    log.info("Befehl von der Karte: %s → %s", cmd["a"], "ok" if last["ok"] else last["text"])
    await app.ha.call({"type": "call_service", "domain": "input_text", "service": "set_value",
                       "service_data": {"value": ""}, "target": {"entity_id": COMMAND}})
    await asyncio.sleep(1.5)  # Tado meldet den neuen Zustand mit kurzer Verzögerung
    await app.refresh_rooms()
    await publish(app)
    return app.card_last


def routes(app, json_response) -> list:
    """(Methode, Pfad, Handler) für ``web.make_app``."""

    async def cards(_req):
        eng = app.eng
        if eng is None:
            return json_response({"starting": True})
        names = room_entities(eng.found.rooms)
        return json_response({"helper": eng.states.get(COMMAND) is not None, "command": COMMAND, "control": BOOST,
                              "rooms": [{"entity": names[r.climate], "room": r.name} for r in eng.found.rooms],
                              "weather": eng.found.weather, "repo": REPO})

    return [("GET", "/api/cards", cards)]
