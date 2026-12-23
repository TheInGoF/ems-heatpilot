"""Druckverlauf der Heizung zum Zeigen und Drucken (seit 0.80) – für den Heizungsbauer.

Anlass (23.12.2026): „Wo komme ich auf den Druckverlauf, damit ich meinem Anlagenbauer zeigen kann, wie oft ich
auffüllen muss?“ Übersicht → Wartung zeigt die Kurve und die Liste, ``pdf`` macht daraus eine Seite A4. Beides kommt nur
aus eigenen Messwerten (``samples.syspress``, alle 5 min) und der Nachfüll-Liste (``boiler_health.state["refills"]``);
keine Namen, Adressen oder Standortdaten.

* **Kurve:** je Tag (bis ``HOURS_UP_TO`` Tage: je Stunde) tiefster und höchster Druck, dazu die Nachfüllungen.
* **Liste:** je Nachfüllung Zeit, Druck vorher → nachher und Tage seit der vorigen.
* **Druckverlust** je Abschnitt zwischen zwei Nachfüllungen: tiefster Tagesdruck am Tag danach minus dem am Tag vor der
  nächsten, je Tag (``loss_between``) – kalt mit kalt verglichen, ab ``LOSS_MIN_DAYS`` Tagen.
* **Beobachtungen** (``facts``): höchster Druck neben der Öffnung des Sicherheitsventils und die Schwankung kalt ↔ warm,
  getrennt nach Tagen über und unter ``VESSEL_BAR`` – Messwerte mit Einordnung, kein Befund.

``routes``: ``GET api/pressure`` und ``GET api/pressure/JJJJMMTT_druckverlauf.pdf`` (beide mit ``?days=``). Der Dateiname steht
auch im Pfad: So heißt die Datei richtig, egal ob der Browser sie zeigt, teilt oder speichert.
"""

from __future__ import annotations

import logging
import time
from datetime import datetime
from statistics import mean
from typing import Callable

from . import __version__
from .boiler_health import PRESS_LOW, bar
from .certificate import GREY, LIGHT, NAVY, ORANGE, fmt
from .pdf import Page, document
from .values import local, num

log = logging.getLogger(__name__)

DAYS, DAYS_MAX = 90, 730
HOURS_UP_TO = 14        # so viele Tage zeigt die Kurve Stunden statt Tage
LOSS_MIN_DAYS = 3
VESSEL_BAR = 0.9        # darunter ist ein Ausdehnungsgefäß mit üblichem Vordruck leer
SWING_MIN_DAYS = 3
SAFETY_BAR = 2.5        # ab hier öffnen Sicherheitsventile (üblich 2,5 oder 3 bar)
PDF_ROWS = 24


def _hours(eng, since: int) -> list[dict]:
    rows = eng.store.query(
        "SELECT ts - ts % 3600 AS h, MIN(syspress) AS lo, MAX(syspress) AS hi, MAX(flow) AS flow FROM samples "
        "WHERE ts >= ? AND syspress IS NOT NULL GROUP BY h ORDER BY h", (since,))
    return [dict(r) for r in rows]


def by_day(hours: list[dict]) -> list[dict]:
    """Stunden zu Tagen (Ortszeit): {ts (Tagesmitte), day, lo, hi, flow}."""
    out: dict[str, dict] = {}
    for h in hours:
        when = local(h["h"])
        key = when.strftime("%Y-%m-%d")
        d = out.setdefault(key, {"ts": int(when.replace(hour=12, minute=0, second=0).timestamp()), "day": key,
                                 "lo": h["lo"], "hi": h["hi"], "flow": h["flow"]})
        d["lo"], d["hi"] = min(d["lo"], h["lo"]), max(d["hi"], h["hi"])
        d["flow"] = max((v for v in (d["flow"], h["flow"]) if v is not None), default=None)
    return list(out.values())


def loss_between(days: list[dict], start: int, end: int) -> dict | None:
    """Druckverlust zwischen zwei Nachfüllungen: volle Tage nach ``start`` bis vor ``end``: {per_day, days, from, to}."""
    first, last = local(start).strftime("%Y-%m-%d"), local(end).strftime("%Y-%m-%d")
    part = [d for d in days if first < d["day"] < last]
    span = round((part[-1]["ts"] - part[0]["ts"]) / 86400) if part else 0
    if span < LOSS_MIN_DAYS:
        return None
    return {"per_day": round((part[0]["lo"] - part[-1]["lo"]) / span, 3), "days": span,
            "from": part[0]["lo"], "to": part[-1]["lo"]}


def refill_rows(refills: list[dict], days: list[dict], now: int) -> list[dict]:
    """Nachfüllungen, neueste zuerst: {ts, from, to, days (seit der vorigen), loss (bis zur nächsten bzw. heute)}."""
    out = []
    for i, r in enumerate(refills):
        after = refills[i + 1]["ts"] if i + 1 < len(refills) else now
        out.append({"ts": r["ts"], "from": r["from"], "to": r["to"],
                    "days": round((r["ts"] - refills[i - 1]["ts"]) / 86400, 1) if i else None,
                    "loss": loss_between(days, r["ts"], after)})
    return out[::-1]


def facts(days: list[dict], refills: list[dict]) -> list[str]:
    """Beobachtungen in Sätzen – nur, was die Messwerte zeigen, mit vorsichtiger Einordnung."""
    if not days:
        return []
    top = max(days, key=lambda d: d["hi"])
    when = datetime.strptime(top["day"], "%Y-%m-%d").strftime("%d.%m.%Y")
    out = [f"Höchster Druck {bar(top['hi'])} am {when}" +
           (f" – ein Sicherheitsventil öffnet üblicherweise erst ab {fmt(SAFETY_BAR, 1)} bis 3 bar"
            if top["hi"] < SAFETY_BAR else " – im Bereich, in dem ein Sicherheitsventil öffnen kann") + "."]
    filled = {local(r["ts"]).strftime("%Y-%m-%d") for r in refills}
    calm = [d for d in days if d["day"] not in filled]
    high = [d["hi"] - d["lo"] for d in calm if d["lo"] >= VESSEL_BAR]
    low = [d["hi"] - d["lo"] for d in calm if d["lo"] < VESSEL_BAR]
    if len(high) >= SWING_MIN_DAYS:
        text = f"Schwankung kalt/warm je Tag: im Mittel {fmt(mean(high), 1)} bar, solange der Druck über " \
               f"{bar(VESSEL_BAR)} bleibt"
        if len(low) >= SWING_MIN_DAYS and mean(low) >= mean(high) + 0.15:
            text += (f", darunter {fmt(mean(low), 1)} bar. Das passt zu einem Ausdehnungsgefäß, das unter seinem "
                     "Vordruck leer ist (Hinweis, kein Nachweis – Vordruck bitte messen)")
        out.append(text + ".")
    return out


def collect(eng, days: int = DAYS, now: float | None = None) -> dict:
    """Alles für Karte und PDF über die letzten ``days`` Tage."""
    ts = int(time.time() if now is None else now)
    since = ts - days * 86400
    health = getattr(eng, "boiler_health", None)
    known = list((health.state.get("refills") if health is not None else None) or [])
    # Tage ab der letzten Nachfüllung vor dem Zeitraum: sonst fehlt dem ersten Abschnitt der Anfang
    before = [r["ts"] for r in known if r["ts"] < since]
    hours = _hours(eng, min(since, (before[-1] if before else since) - 86400))
    all_days = by_day(hours)
    first_day = local(since).strftime("%Y-%m-%d")
    shown = [d for d in all_days if d["day"] >= first_day]
    rows = [r for r in refill_rows(known, all_days, ts) if r["ts"] >= since]
    gaps = [r["days"] for r in rows if r["days"] is not None]
    losses = [r["loss"] for r in rows if r["loss"]]
    span = sum(x["days"] for x in losses)
    if days <= HOURS_UP_TO:
        points = [[h["h"] + 1800, h["lo"], h["hi"], h["flow"]] for h in hours if h["h"] >= since]
    else:
        points = [[d["ts"], d["lo"], d["hi"], d["flow"]] for d in shown]
    return {
        "days": days, "hourly": days <= HOURS_UP_TO, "points": points, "refills": rows, "low": PRESS_LOW,
        "from": points[0][0] if points else None, "to": points[-1][0] if points else None,
        "now": num(eng._boiler("sys_press")), "min": min((d["lo"] for d in shown), default=None),
        "max": max((d["hi"] for d in shown), default=None),
        "count": len(rows), "gap_days": round(mean(gaps), 1) if gaps else None,
        "loss_per_day": round(sum(x["per_day"] * x["days"] for x in losses) / span, 3) if span else None,
        "facts": facts(shown, known),
    }


# ------------------------------------------------------------------ PDF
def _date(ts: int, clock: bool = False) -> str:
    return local(ts).strftime("%d.%m.%Y %H:%M" if clock else "%d.%m.%Y")


def _chart(page: Page, x: float, y: float, w: float, h: float, data: dict) -> None:
    """Fläche tiefster bis höchster Druck, Linie tiefster Druck, Nachfüllungen als senkrechte Striche."""
    pts = data["points"]
    t0, t1 = pts[0][0], max(pts[-1][0], pts[0][0] + 1)
    top = max(2.0, (int(max(p[2] for p in pts) * 2) + 1) / 2)

    def at(ts: float, v: float) -> tuple[float, float]:
        return x + (min(max(ts, t0), t1) - t0) / (t1 - t0) * w, y + h - v / top * h

    for i in range(int(top * 2) + 1):
        gy = at(t0, i / 2)[1]
        page.line(x, gy, x + w, gy, "#dfe3e8", 0.6)
        page.text(x - 5, gy + 3, fmt(i / 2, 1), 7.5, color=GREY, align="right")
    for i in range(6):
        ts = t0 + (t1 - t0) * i / 5
        page.text(at(ts, 0)[0], y + h + 12, local(int(ts)).strftime("%d.%m."), 7.5, color=GREY,
                  align="left" if i == 0 else "right" if i == 5 else "center")
    band = [at(p[0], p[2]) for p in pts] + [at(p[0], p[1]) for p in reversed(pts)]
    page.polygon(band, fill="#d5e3f3")
    page.polyline([at(p[0], p[1]) for p in pts], "#2a78d6", 1.6)
    ly = at(t0, data["low"])[1]
    page.line(x, ly, x + w, ly, GREY, 0.8, dash=(3, 3))
    for r in data["refills"]:
        if t0 <= r["ts"] <= t1 + 86400:
            rx = at(r["ts"], 0)[0]
            page.line(rx, y, rx, y + h, ORANGE, 1.2)


def _legend(page: Page, x: float, y: float, unit: str) -> None:
    page.line(x, y - 3, x + 14, y - 3, "#2a78d6", 1.6)
    x += 18 + page.text(x + 18, y, f"tiefster Druck je {unit}", 8, color=GREY) + 14
    page.rect(x, y - 7, 14, 8, fill="#d5e3f3")
    x += 18 + page.text(x + 18, y, "bis höchster Druck", 8, color=GREY) + 14
    page.line(x + 4, y - 8, x + 4, y + 1, ORANGE, 1.2)
    x += 12 + page.text(x + 12, y, "nachgefüllt", 8, color=GREY) + 14
    page.line(x, y - 3, x + 14, y - 3, GREY, 0.8, dash=(3, 3))
    page.text(x + 18, y, f"nachfüllen unter {bar(PRESS_LOW)}", 8, color=GREY)


def _table(page: Page, x: float, y: float, w: float, rows: list[dict]) -> float:
    cols = [(0, "Nachgefüllt am"), (125, "Druck vorher"), (205, "nachher"), (275, "Tage seit davor"),
            (370, "Druckverlust danach")]
    page.rect(x, y - 11, w, 16, fill=LIGHT)
    for dx, name in cols:
        page.text(x + 5 + dx, y, name, 8.5, bold=True, color=NAVY)
    for r in rows[:PDF_ROWS]:
        y += 16
        loss = r["loss"]
        cells = [_date(r["ts"], clock=True), bar(r["from"]), bar(r["to"]), fmt(r["days"], 0) if r["days"] else "–",
                 f"{fmt(loss['per_day'], 2)} bar/Tag über {loss['days']} Tage" if loss else "–"]
        for (dx, _), cell in zip(cols, cells):
            page.text(x + 5 + dx, y, cell, 9)
        page.line(x, y + 5, x + w, y + 5, "#e6e9ed", 0.5)
    if len(rows) > PDF_ROWS:
        y += 15
        page.text(x + 5, y, f"… und {len(rows) - PDF_ROWS} frühere", 8.5, color=GREY)
    return y


def pdf(eng, days: int = DAYS, now: float | None = None) -> bytes:
    """Eine Seite A4: Kennzahlen, Kurve, Nachfüllungen, Beobachtungen."""
    data = collect(eng, days, now)
    page = Page()
    x, w = 42.0, page.w - 84
    page.text(x, 56, "Anlagendruck der Heizung", 20, bold=True, color=NAVY)
    if not data["points"]:
        page.text(x, 84, "In diesem Zeitraum liegen keine Druckwerte vor.", 11)
        return document([page], "Anlagendruck der Heizung", "EMS HeatPilot")
    page.text(x, 74, f"Messwerte vom {_date(data['from'])} bis {_date(data['to'])}, alle 5 Minuten vom Kessel gelesen",
              9.5, color=GREY)
    tiles = [(str(data["count"]), "mal nachgefüllt"),
             ("–" if data["gap_days"] is None else f"{fmt(data['gap_days'], 0)} Tage", "zwischen den Füllungen"),
             ("–" if data["loss_per_day"] is None else f"{fmt(data['loss_per_day'], 2)} bar", "Verlust je Tag"),
             (f"{fmt(data['min'], 1)} – {fmt(data['max'], 1)} bar", "tiefster – höchster Druck")]
    tw = (w - 24) / 4
    for i, (value, name) in enumerate(tiles):
        tx = x + i * (tw + 8)
        page.rect(tx, 92, tw, 46, fill="#f4f6f9", radius=5)
        page.text(tx + 9, 113, value, 14, bold=True, color=NAVY)
        page.text(tx + 9, 129, name, 8.5, color=GREY)
    page.text(x, 166, "Druckverlauf (bar)", 12, bold=True, color=NAVY)
    _legend(page, x + 130, 166, "Stunde" if data["hourly"] else "Tag")
    _chart(page, x + 22, 182, w - 22, 190, data)
    page.text(x, 416, "Nachfüllungen", 12, bold=True, color=NAVY)
    if data["refills"]:
        y = _table(page, x, 436, w, data["refills"])
    else:
        y = 434
        page.text(x, y, "In diesem Zeitraum keine erkannt.", 9.5)
    if data["facts"] and y < page.h - 130:
        y += 32
        page.text(x, y, "Beobachtungen", 12, bold=True, color=NAVY)
        y += 16
        for text in data["facts"]:
            page.text(x, y, "·", 9.5, bold=True)
            y = page.paragraph(x + 9, y, text, w - 9, 9.5) + 3
    page.paragraph(x, page.h - 48, "Als Nachfüllung zählt nur ein Druckanstieg, der bleibt – Aufheizen und Pumpenstart zählen nicht. Der "
                   "Druckverlust vergleicht den jeweils tiefsten Tagesdruck. Druckwerte des Kessels in Schritten von "
                   f"0,1 bar. EMS HeatPilot {__version__}, erstellt am {_date(int(now or time.time()))}.", w, 7.5, color=GREY)
    return document([page], "Anlagendruck der Heizung", "EMS HeatPilot")


# ------------------------------------------------------------------ Web
def routes(app, json_response: Callable) -> list[tuple[str, str, Callable]]:
    """(Methode, Pfad, Handler) für ``web.make_app``; ``app``: main.App."""
    from aiohttp import web

    def span(req) -> int:
        try:
            return min(max(int(req.query.get("days", DAYS)), 1), DAYS_MAX)
        except ValueError:
            return DAYS

    async def get(req):
        if app.eng is None:
            return json_response({"starting": True})
        return json_response(collect(app.eng, span(req)))

    async def get_pdf(req):
        if app.eng is None:
            return json_response({"error": f"HeatPilot startet noch ({app.status}) – bitte gleich noch einmal."},
                                 status=503)
        name = f"{local(time.time()):%Y%m%d}_druckverlauf.pdf"
        mode = "inline" if req.query.get("inline") else "attachment"
        return web.Response(body=pdf(app.eng, span(req)), content_type="application/pdf",
                            headers={"Content-Disposition": f'{mode}; filename="{name}"', "Cache-Control": "no-store"})

    return [("GET", "/api/pressure", get), ("GET", r"/api/pressure/{name:\d{8}_druckverlauf\.pdf}", get_pdf)]
