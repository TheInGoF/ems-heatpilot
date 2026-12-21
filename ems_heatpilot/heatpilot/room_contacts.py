"""Lüftungspause je festem Raum. Die Betriebsart und der Zeitplan laufen im Hintergrund weiter."""

from __future__ import annotations

import time

from . import room_lead

FROST_C = 7.0


def paused(eng, room) -> bool:
    """Ein offener Kontakt reicht. Nach einer Öffnung nur bei bestätigtem Schließen freigeben."""
    if not getattr(room, "pause_on_open", False) or not room.managed or room.ems:
        return False
    if not getattr(eng, "cfg", None) or not eng.cfg.is_managing():  # Historie hat keine laufende Regelung
        return False
    values = [(eng.states.get(s["entity"]) or {}).get("state")
              for s in room.sensors if s["kind"] in ("window", "door")]
    if "on" in values:
        return True
    if all(v == "off" for v in values):
        return False
    state = getattr(getattr(eng, "control_loop", None), "state", {})
    return bool(state.get(room.climate, {}).get("contact_open"))


def overlay(eng, room, st, normal):
    """Erst nach Zeitplan, Schimmelschutz und eigener Betriebsart das wirksame Soll bestimmen."""
    opened = paused(eng, room)
    if opened != bool(st.get("contact_open")):
        st["contact_open"] = opened
        if not room_lead.valve_led(room):
            st["contact_write"] = True
            st.pop("retry_at", None)
    if opened:
        return normal._replace(setpoint=FROST_C, reason="Lüftungspause · Fenster oder Tür offen oder unbestätigt")
    return normal


def plan_temperature(loop, room, desired, current, ts, globally_paused, pending):
    """Beim Wechsel genau einmal schreiben, auch wenn HA noch das Soll vor der Lüftung meldet."""
    key = room.climate
    st = loop.state.get(key, {})
    if not st.get("contact_write") and not st.get("contact_open"):
        return False
    if globally_paused or ts < (st.get("retry_at") or 0):
        return True
    if not st.get("contact_write") and (st.get("grace") or _settled(loop, room)):
        return True
    reason = desired.reason if st.get("contact_open") else "Lüftung beendet · " + desired.reason
    for part in loop.guide.st.values():
        part.pop(key, None)
    loop.guide.guided.discard(key)
    pending.append((key, desired.setpoint, reason))
    st.update(phase=desired.phase, tried=desired.setpoint, before=current)
    return True


def _settled(loop, room):
    """Nach der Karenz auch einen nachträglich wieder heizenden zweiten Heizkörper erkennen."""
    for eid in room.write_targets:
        state = loop.eng.states.get(eid) or {}
        if state.get("state") in (None, "off", "unknown", "unavailable"):
            continue
        target = (state.get("attributes") or {}).get("temperature")
        if isinstance(target, (float, int)) and target > FROST_C + 0.1:
            return False
    return True


async def step(app, now=None):
    """Kontaktwechsel im Live-Takt. Nur betroffene Räume neu planen, andere Thermostate in Ruhe lassen."""
    from .controlloop import KV_STATE

    eng = app.eng
    loop = getattr(eng, "control_loop", None)
    if not loop or loop.stopped or not eng.cfg.is_managing():
        return
    ts = int(time.time() if now is None else now)
    changed = set()
    for room in eng.found.rooms:
        if not room.thermostat or not room.managed or room.ems:
            continue
        st = loop.state.get(room.climate, {})
        active = paused(eng, room)
        if (active != bool(st.get("contact_open")) or (active and room.climate not in loop.rooms)
                or (st.get("contact_write") and not loop.paused(ts) and ts >= (st.get("retry_at") or 0))):
            changed.add(room.climate)
    if not changed:
        return
    sample, readings, _ = eng.snapshot()
    sample["vacation"] = int(eng.on_vacation(ts))
    held = loop.paused(ts)
    desireds = loop._desireds(ts, sample, readings, True, held, {}, only=changed)
    # Nur die überholten Aufträge dieses Raums ersetzen. Andere Räume bleiben beim regulären Takt.
    loop.pending = [p for p in loop.pending if p[0] not in changed]
    pending = []
    for key in changed:
        room = eng.found.room_of(key)
        if not room_lead.valve_led(room):
            plan_temperature(loop, room, desireds[key], loop.control.target(key), ts, held, pending)
    loop.store.put(KV_STATE, loop.state)
    if pending:
        await loop.write(pending, [], {}, ts)
