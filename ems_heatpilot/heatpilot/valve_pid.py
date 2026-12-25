"""PID je Raum über die Ventilöffnung (seit 0.51) – reine Funktionen, der Ablauf steht in ``valve_pid_control``.

Für ventilgeführte Räume (``room_lead``, z. B. Shelly BLU TRV) stellt HeatPilot die Öffnung in Prozent selbst,
statt ein Soll zu schreiben – das Thermostat kann dann nicht mehr zu spät schließen (Überschwingen beim Vorheizen).

* **Vorsteuerung** aus dem Raummodell (``feedforward``): die Öffnung, die das Soll beim aktuellen Vorlauf dauerhaft
  hält – ``(b·(Soll − außen) − c) / (a·(Vorlauf − Soll))``. Der PI-Teil korrigiert nur noch den Rest.
* **PI mit Anti-Windup** (``step``): P = ``KP``·Verstärkung·Fehler, I wächst mit ``KP/TI_S``; läuft die Summe aus
  0…Deckel hinaus, hält der I-Anteil (kein Aufziehen in der Sättigung). Bis 0.77.1 wurde er dann zurückgerechnet:
  sättigte die Vorsteuerung (Vorlauf des ruhenden Kessels knapp über dem Soll), lief er weit ins Minus, und mit Wärme
  stand das Ventil fast zu (Flur 06./07.12.2026: 99 % bei kaltem Kessel, 5–12 % beim Heizen, Raum 1 K unter Soll –
  I-023). Seit 0.74 ist das Ventil
  ``OVER_K`` über dem Soll zu – die Vorsteuerung hielt es sonst einen Spalt offen, der Raum forderte weiter Wärme an
  und hielt den Kessel am Laufen (Flur, 31.10./01.11.: 151 min über Soll). Seit 0.78.5 läuft I beim
  erzwungenen Schließen nicht weiter ins Minus. Erst unter Soll wieder öffnen. Dort darf I höchstens
  die Vorsteuerung aufheben.
* **Lernen je Raum** (in ``step``): Pendelt der Raum (mindestens ``OSC_N`` Vorzeichenwechsel des Fehlers über
  ±``OSC_BAND`` in 2 h), sinkt die Verstärkung um 20 % (bis ``GAIN_MIN``); bleibt er trotz Luft nach oben
  ``SLOW_S`` lang (bei belegtem Stillstand 45 min) mehr als ``SLOW_K`` unter dem Soll, steigt sie um 15 % (bis ``GAIN_MAX``).
* **Schreibregeln** (``decide``): nur bei Änderung ab ``DEAD_PCT``, höchstens ein Schreiben je ``GAP_S`` – ein großer
  Sprung ab ``JUMP_PCT`` sofort (wer Wärme braucht, bekommt sie sofort), ganz zu immer; eine fremde Hand hält bis
  ``hold_until``. Seit 0.74 ``DEAD_PCT`` = 5: kleinere Schritte führt ein Shelly BLU nicht aus bzw. meldet sie nicht.

Der Zustand je Raum ist ein JSON-fähiges dict {i, ts, out, gain, xs, sign, slow_since, closed_over, v} und läuft über
``valve_pid_control`` (kv) weiter.
"""

from __future__ import annotations

from .dhw_rule import Decision
from .room_measurements import STALE_S

KP = 25.0           # P-Anteil: Prozent Öffnung je K Fehler (× gelernte Verstärkung)
TI_S = 5400.0       # Nachstellzeit des I-Anteils (90 min)
DEAD_PCT = 5        # schreiben nur bei Änderung ab so vielen Prozentpunkten (schont Motor und Batterie; 0.74: 3 → 5)
OVER_K = 0.2        # 0.74: so weit über dem Soll ist das Ventil zu
JUMP_PCT = 15       # ab so viel Änderung sofort schreiben, ohne den Abstand abzuwarten
GAP_S = 300         # sonst höchstens ein Schreiben je so viele Sekunden
OSC_BAND = 0.15     # Pendeln: Fehler wechselt das Vorzeichen über ±so viel K hinaus …
OSC_N = 4           # … so oft …
OSC_WINDOW_S = 7200  # … innerhalb von 2 h → Verstärkung runter
SLOW_K = 0.3        # träge: so weit unter Soll ohne Sättigung …
SLOW_S = 5400       # … so lange → Verstärkung hoch
GAIN_MIN, GAIN_MAX = 0.3, 3.0
GAIN_DOWN, GAIN_UP = 0.8, 1.15
FALLBACK_PCT = 40   # Raumtemperatur länger unbekannt: einmal auf diesen sicheren Wert (kein Frost, kein Überheizen)
BLIND_S = 1800      # … nach so langer Zeit ohne Messwert
COOL_KH = 0.3       # so schnell kühlt ein Raum ohne Heizung höchstens aus (gemessen 0,04–0,08 K/h bei 8 °C außen)


def without_reading(sp: float, seen: dict | None, ts: int) -> tuple[int, str]:
    """Sicherer Stellwert ohne Raumtemperatur (0.80.6): zu, solange der Raum nach dem letzten Messwert ``seen`` {t, ts} auch
    bei schnellem Auskühlen noch über dem Soll liegt, sonst ``FALLBACK_PCT``. Bis 0.80.5 immer ``FALLBACK_PCT``: Am 24.12.2026
    lief deshalb der Kessel an, obwohl der Raum 2,6 K über dem Soll lag. ``seen`` kann beim Merken schon ``STALE_S`` alt
    gewesen sein – das zählt mit."""
    if seen and seen["t"] - COOL_KH * (ts - seen["ts"] + STALE_S) / 3600 >= sp:
        return 0, f"zuletzt {seen['t']:g} °C, sicher noch über {sp:g} °C: Ventil zu"
    return FALLBACK_PCT, f"sicherer Wert {FALLBACK_PCT} %"


def feedforward(model, sp: float, flow: float | None, t_out: float | None) -> float | None:
    """Öffnung in %, die das Soll beim Vorlauf ``flow`` dauerhaft hält – None, wenn nicht rechenbar (kein Vorlauf
    über dem Soll); 0, wenn Fremdwärme reicht."""
    if model is None or flow is None or t_out is None or flow <= sp + 1.0:
        return None
    need = model.b * (sp - t_out) - model.c  # nötige Heizleistung in K/h (wie ``preview._need``)
    if need <= 0:
        return 0.0
    return max(0.0, min(model.valve_for(need, flow, sp) * 100.0, 100.0))  # 0.53: Form des Raummodells


def over_setpoint(sp: float, temp: float) -> bool:
    """Ab der dokumentierten Grenze schließen, auch bei 21,2 − 21 = 0,199999…"""
    return temp - sp >= OVER_K - 1e-9


def close_reason(st: dict, sp: float, temp: float) -> str | None:
    """Nach dem Schließen wegen Übertemperatur erst unter Soll wieder öffnen (Hysterese).

    Bis 0.78.4 konnte I im geschlossenen Zustand weit unter −100 fallen. Eine reguläre negative
    Korrektur ist kleiner als die volle Öffnung (Vorsteuerung ≤ 100, P < 0). Auch beim Übernehmen
    eines solchen Altstands darf die Vorsteuerung einen noch warmen Raum nicht sofort aufheizen.
    """
    if over_setpoint(sp, temp):
        return "over"
    old = st.get("v") == 2 and float(st.get("i", 0.0)) <= -100.0
    return "waiting" if temp >= sp and (st.get("closed_over") or old) else None


def step(st: dict, sp: float, temp: float, flow: float | None, t_out: float | None, model, ts: int,
         hi: float = 100.0, *, trace: dict | None = None, anticipate_k=0.0, sluggish=False) -> float:
    """Ein PID-Schritt: neuer Wunsch in % (0…``hi``). ``st`` wird fortgeschrieben (I-Anteil, Lernen)."""
    if st.get("v") != 2:  # 0.77.2: I-Anteil und Verstärkung stammen aus der alten Rückrechnung (I-023) – einmal neu
        st.update(i=0.0, gain=1.0, v=2)
    err = sp - temp
    gain = float(st.get("gain", 1.0))
    dt = min(max(ts - st["ts"], 0), 300) if st.get("ts") is not None else 0
    ff = feedforward(model, sp, flow, t_out)
    inc, i = KP / TI_S * gain * err * dt, float(st.get("i", 0.0))
    p = KP * gain * err
    close = close_reason(st, sp, temp)
    lead = 0.0 if close else min(0.25, max(0, anticipate_k))
    brake = min(15.0, KP * gain * lead)
    if lead:
        inc = min(inc, 0)  # das erwartete Nachheizen nicht gleichzeitig wegintegrieren
    if i <= -100.0:
        i = 0.0  # nur den übergelaufenen I-Anteil verwerfen, gelernte Verstärkung behalten
    if close:
        st["closed_over"] = True
        st["i"], out = min(i, 0.0), 0.0
    else:
        st.pop("closed_over", None)
        base = (ff or 0.0) + p - brake
        if err > 0:
            # Auch nach einem Vorlaufsprung oder einem kürzeren Absenken muss P wirksam bleiben.
            i = max(i, -(ff or 0.0))
        # Anti-Windup (0.77.2): I läuft höchstens bis an den Rand der Sättigung – zurückgerechnet wird er nie
        st["i"] = min(i + inc, max(i, hi - base)) if inc > 0 else max(i + inc, min(i, -base))
        out = max(0.0, min(base + st["i"], hi))
    st["ts"], st["out"] = ts, round(out, 1)
    if trace is not None:
        # Dieselben Beiträge wie für den Stellwert, vor der Anpassung der Verstärkung für den nächsten Takt.
        if brake:
            trace.update(brake=round(brake, 3), anticipate_k=lead)
        if sluggish:
            trace["slow_min"] = 45
        raw = (ff or 0.0) + p + st["i"] - brake
        limit = "cap" if raw > hi else "zero" if raw < 0 else None
        trace.update(setpoint=sp, temperature=temp, error_k=round(err, 3), flow=flow, outdoor=t_out,
                     feedforward=None if ff is None else round(ff, 3), p=round(p, 3), i=round(st["i"], 3),
                     gain=gain, raw=round(raw, 3), cap=hi, limit=close or limit, target=int(round(out)))
    _learn(st, err, out, hi, ts, 2700 if sluggish else SLOW_S)
    return out


def _learn(st: dict, err: float, out: float, hi: float, ts: int, slow_s=SLOW_S) -> None:
    """Verstärkung je Raum anpassen (siehe Modulbeschreibung) – Teil von ``step``."""
    gain = float(st.get("gain", 1.0))
    sign = 1 if err > OSC_BAND else -1 if err < -OSC_BAND else 0
    if sign and sign != st.get("sign", 0):
        if st.get("sign", 0):
            xs = [t for t in st.get("xs", []) if t > ts - OSC_WINDOW_S] + [ts]
            if len(xs) >= OSC_N:
                gain, xs = max(gain * GAIN_DOWN, GAIN_MIN), []
            st["xs"] = xs
        st["sign"] = sign
    if err > SLOW_K and out < hi - 1.0:
        since = st.setdefault("slow_since", ts)
        if ts - since >= slow_s:
            gain = min(gain * GAIN_UP, GAIN_MAX)
            st["slow_since"] = ts
    else:
        st.pop("slow_since", None)
    st["gain"] = round(gain, 3)


def decide(target: float, current: float | None, ts: int, last_ts: int | None,
           hold_until: int | None = None, last_value: int | None = None) -> Decision:
    """Schreiben? Nur bei Änderung ab ``DEAD_PCT``, höchstens eins je ``GAP_S`` – Sprünge ab ``JUMP_PCT`` sofort, ganz
    zu immer (einmal: steht ``last_value`` schon auf 0, passt ein Rest); eine fremde Hand (``hold_until``) hält auf."""
    value = int(round(target))
    if hold_until is not None and ts < hold_until:
        return Decision(False, value, f"Möglicherweise von Hand verstellt – HeatPilot wartet noch "
                                      f"{max(1, int(hold_until - ts) // 60)} min", until=int(hold_until))
    if current is None:
        return Decision(True, value, f"Ventil unbekannt → {value} %")
    diff = abs(value - current)
    if diff < DEAD_PCT and not (value == 0 and current > 0.5 and last_value != 0):  # ganz zu geht immer (0.74)
        return Decision(False, value, f"Ventil {current:.0f} % passt")
    if value != 0 and diff < JUMP_PCT and last_ts is not None and ts < last_ts + GAP_S:
        return Decision(False, value, f"höchstens ein Schreiben je {GAP_S // 60} min", until=int(last_ts + GAP_S))
    return Decision(True, value, f"{current:.0f} → {value} %")
