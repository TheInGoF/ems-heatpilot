"""Kurzbericht (seit 0.77.1): die Diagnose als kleine Textdatei zum Hochladen in einen Chat.

Anlass (07.12.2026): Die Diagnose-Datei hat rund 2,6 MB (Log, 48 h Messwerte je Raum, Modelle) – zu groß für den
Verlauf eines Chats. Der Kurzbericht enthält nur, was für die Fehlersuche zählt, als Text mit fester Grenze
(höchstens ``MAX_BYTES``, etwa 25 000 Tokens):

1. Kopf – Version, Zeitraum, Einstellungen (ohne Adressen und Zugangsdaten),
2. Fehler und offene Probleme – rote Meldungen (``heat_stop``), offene Meldungen, Selbsttest ohne „ok“,
3. Kessel jetzt – Werte von EMS-ESP und die Entscheidung von „Kessel über HeatPilot“,
4. Anlagen-Protokoll (``boiler_events``) und Schreib-Protokoll (``control_log``) im Zeitraum,
5. Räume jetzt – je Raum eine Zeile,
6. Log – Warnungen und Fehler, dazu die Zeilen von Kessel und Warmwasser; gleiche Meldungen (bis auf Zahlen) stehen
   einmal, mit Anzahl und letzter Zeit,
7. Verlauf – aus den 30-s-Werten nur die Zeilen, an denen sich etwas ändert (Brenner, Pumpe, Betrieb, Soll, Ziel und
   Grund von HeatPilot), sonst eine Zeile je Raster; was nicht mehr passt, fällt von vorn weg (mit Hinweis).

Nur lesen. Personen und Anwesenheit stehen nicht drin, Raumnamen schon (nicht anonymisiert).
"""

from __future__ import annotations

import csv
import io
import json
import logging
import re
import time
from datetime import datetime

from aiohttp import web

from . import __version__, diagnostics, heat_stop
from .values import local

MAX_BYTES = 80_000
HOURS = (1, 3, 6, 12, 24, 48)
DEFAULT_H = 6
LIMITS = {"events": 80, "writes": 120, "log": 200}
HIDE = ("host", "url", "token", "password", "secret", "address")  # Einstellungen, die nicht mitgehen
LOG_INFO = ("boiler", "heat_stop", "dhw_control", "emsesp")  # INFO-Zeilen dieser Logger kommen mit
GRID_S = {1: 60, 3: 120, 6: 300, 12: 600, 24: 900, 48: 1800}
SWITCHES = ("burner_on", "heating", "dhw", "pump_on")
SERIES = (("aussen", "s", "t_out"), ("vorlauf", "s", "flow"), ("soll", "s", "sel_flow"), ("ruecklauf", "s", "ret"),
          ("brenner_pct", "s", "burner_pow"), ("brenner", "s", "burner_on"), ("heizen", "s", "heating"),
          ("ww", "s", "dhw"), ("pumpe", "s", "pump_on"), ("druck", "s", "syspress"), ("hp_ziel", "b", "hp_ziel"))
NUM = re.compile(r"\d+(?:[.,]\d+)?")


def _short(value, n: int = 120) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
    return text if len(text) <= n else text[:n - 1] + "…"


def _t(ts: float) -> str:
    return local(ts).strftime("%d. %H:%M:%S")


def _cell(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return int(value)
    return round(value, 1) if isinstance(value, float) else value


def _head(app, hours: int, now: float) -> list[str]:
    raw = app.cfg.to_raw()
    keep = {k: v for k, v in raw.items() if not any(h in k for h in HIDE) and v not in ("", None, [], {})}
    return [f"# HeatPilot Kurzbericht {__version__}",
            f"Erstellt {local(now):%d.%m.%Y %H:%M}, Zeitraum {hours} h, Status: {app.status}",
            "Einstellungen: " + "; ".join(f"{k}={_short(v)}" for k, v in sorted(keep.items()))]


def _problems(app, eng) -> list[str]:
    out = [f"FEHLER {a['title']} (seit {a.get('since') or '?'}) – Ursache: {a['cause']} – Abhilfe: {a['fix']}"
           for a in heat_stop.alerts(eng)]
    notifier = getattr(eng, "notifier", None)
    out += [f"offen {k}: {_short(v, 300)}" for k, v in (notifier.open_keys() if notifier else {}).items()]
    out += [f"Selbsttest {c['level']} {c.get('area', '')}: {_short(c['message'], 300)}"
            for c in diagnostics.self_check(app) if c.get("level") != "ok"]
    return out or ["keine"]


def _boiler(eng) -> list[str]:
    b = (eng.ems or {}).get("boiler") or {}
    out = ["EMS-ESP: " + "; ".join(f"{k}={_short(v, 40)}" for k, v in b.items()
                                   if isinstance(v, (int, float, str, bool)))] if b else ["EMS-ESP: keine Werte"]
    bc = getattr(eng, "boiler_control", None)
    if bc is None:
        return out
    view = getattr(bc, "view", None) or {}
    out.append(f"Kessel über HeatPilot: {bc.mode}, pausiert: {'ja' if bc.paused() else 'nein'}, "
               f"gesperrt: {view.get('blocked') or 'nein'}")
    t = view.get("target")
    if t is not None:
        out.append(f"Ziel {t.flow} °C, Grenze {t.hi} °C, Heizbetrieb {t.heating}, Grund: {_short(t.reason, 300)}")
    if view.get("decision"):
        out.append(f"Entscheidung: {_short(view['decision'], 400)}")
    return out


def _events(eng, since: int) -> list[str]:
    rows = eng.store.query("SELECT ts, kind, code, value, text FROM boiler_events WHERE ts >= ? ORDER BY ts DESC "
                           "LIMIT ?", (since, LIMITS["events"]))
    return [f"{_t(r['ts'])} {r['kind']}{' ' + r['code'] if r['code'] else ''}: {_short(r['text'] or '', 300)}"
            for r in reversed(rows)] or ["keine Einträge"]


def _writes(eng, since: int) -> list[str]:
    names = {r.climate: r.name for r in eng.found.rooms}
    out = []
    for e in reversed(eng.store.control_log(LIMITS["writes"], since=since)):
        value = "" if e["value"] is None else f" {e['value']:g}" if isinstance(e["value"], float) else f" {e['value']}"
        out.append(f"{_t(e['ts'])} {names.get(e['room'], e['room'])}: {e['action']}{value} "
                   f"({_short(e['reason'] or '', 200)})")
    return out or ["keine Einträge"]


def _rooms(eng, rows: list) -> list[str]:
    names = {r.climate: r.name for r in eng.found.rooms}
    last = rows[-1][1].get("r", {}) if rows else {}
    out = []
    for c, v in last.items():
        v = list(v) + [None] * 5
        out.append(f"{names.get(c, c)}: ist {_cell(v[0])}, soll {_cell(v[1])}, ventil {_cell(v[2])}, "
                   f"feuchte {_cell(v[3])}, {v[4] or '–'}")
    return out or ["keine 30-s-Werte"]


def _wanted(r: dict) -> bool:
    level = logging.getLevelName(r["level"])
    return level >= logging.WARNING or (level == logging.INFO and any(n in r["logger"] for n in LOG_INFO))


def _log(since: int) -> list[str]:
    """Gleiche Meldungen (Zahlen gleichgesetzt) einmal, in der Reihenfolge ihres ersten Auftretens; zu viele: erst
    INFO, dann die ältesten weglassen."""
    groups: dict[tuple, dict] = {}
    for r in diagnostics.RING.records:
        ts = datetime.fromisoformat(r["ts"]).timestamp()
        if ts < since or not _wanted(r):
            continue
        key = (r["level"], r["logger"], NUM.sub("#", r["message"]))
        g = groups.setdefault(key, {"first": ts, "n": 0, "r": r})
        g["n"], g["last"] = g["n"] + 1, ts
    items = list(groups.values())
    n = LIMITS["log"]
    if len(items) > n:
        warn = [g for g in items if g["r"]["level"] != "INFO"][-n:]
        info = [g for g in items if g["r"]["level"] == "INFO"][-(n - len(warn)):] if len(warn) < n else []
        items = sorted(warn + info, key=lambda g: g["first"])
    out = []
    for g in items:
        r = g["r"]
        more = f" (×{g['n']}, zuletzt {_t(g['last'])})" if g["n"] > 1 else ""
        out.append(f"{_t(g['first'])} {r['level'][0]} {r['logger'].rsplit('.', 1)[-1]}: {_short(r['message'], 300)}"
                   f"{more}")
        if r.get("exception"):
            out += ["    " + line for line in r["exception"].strip().splitlines()[-3:]]
    return out or ["keine Warnungen oder Fehler"]


def _differs(a, b) -> bool:
    """Andere Aussage? Texte ohne Zahlen verglichen („heizt auf 18 °C (ca. 50 min)“ zählt nicht jede Minute neu)."""
    return NUM.sub("#", str(a or "")) != NUM.sub("#", str(b or ""))


def _changed(prev: dict, cur: dict, last: dict) -> bool:
    s0, s1, b1 = prev.get("s", {}), cur.get("s", {}), cur.get("b", {})
    if any(s0.get(k) != s1.get(k) for k in SWITCHES):
        return True
    for part, key in (("s", "sel_flow"), ("b", "hp_ziel")):
        a, b = (last.get(part) or {}).get(key), (cur.get(part) or {}).get(key)
        if (a is None) != (b is None) or (a is not None and abs(float(a) - float(b)) >= 1):
            return True
    return _differs((last.get("b") or {}).get("hp_grund"), b1.get("hp_grund"))


def _series(rows: list, hours: int, budget: int) -> list[str]:
    grid = GRID_S.get(hours, 900)
    fmt = "%d. %H:%M:%S" if hours >= 24 else "%H:%M:%S"  # über einen Tag mit Datum
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    picked, prev, last, last_ts = [], {}, {}, None
    for ts, d in rows:
        if last_ts is None or ts - last_ts >= grid or _changed(prev, d, last):
            b, lb = d.get("b") or {}, last.get("b") or {}
            why = b.get("hp_grund") if not last or _differs(b.get("hp_grund"), lb.get("hp_grund")) else ""
            dec = b.get("hp_vorlauf_entscheidung")
            dec = dec if not last or _differs(dec, lb.get("hp_vorlauf_entscheidung")) else ""
            w.writerow([local(ts).strftime(fmt), *(_cell((d.get(p) or {}).get(k)) for _, p, k in SERIES),
                        _short(dec or "", 120), _short(why or "", 160)])
            picked.append(out.getvalue())
            out.seek(0)
            out.truncate()
            last, last_ts = d, ts
        prev = d
    head = "zeit," + ",".join(n for n, _, _ in SERIES) + ",hp_entscheidung,hp_grund (leer = wie vorher)"
    size, keep = len(head) + 1, []
    for line in reversed(picked):
        size += len(line.encode())
        if size > budget:
            keep.append(f"(ältere Zeilen weggelassen – Grenze {MAX_BYTES // 1000} kB)\n")
            break
        keep.append(line)
    lines = [head] + [x.rstrip("\n") for x in reversed(keep)]
    return lines if picked else ["keine 30-s-Werte"]


def scrub(app, body: str) -> str:
    """Adressen und Zugangsdaten aus den Einstellungen auch aus Meldungen und Log entfernen (z. B. „Daten von
    192.168.…“ im Selbsttest)."""
    for key, value in app.cfg.to_raw().items():
        if any(h in key for h in HIDE) and isinstance(value, str) and len(value) >= 4:
            body = body.replace(value, f"<{key}>")
    return body


def _safe(fn, *args) -> list[str]:
    try:
        return fn(*args)
    except Exception as e:  # noqa: BLE001 – ein Teil darf scheitern, der Bericht kommt trotzdem
        return [f"(nicht lesbar: {type(e).__name__}: {e})"]


def text(app, hours: int = DEFAULT_H, now_ts: float | None = None) -> str:
    """Der Kurzbericht der letzten ``hours`` Stunden, höchstens ``MAX_BYTES`` (UTF-8)."""
    now = float(now_ts or time.time())
    since = int(now - hours * 3600)
    eng = app.eng
    parts = [("", _safe(_head, app, hours, now))]
    rows = []
    if eng is not None:
        rows = _safe(eng.store.live_rows, since)
        rows = rows if rows and isinstance(rows[0], tuple) else []
        parts += [("## Fehler und offene Probleme", _safe(_problems, app, eng)),
                  ("## Kessel jetzt", _safe(_boiler, eng)),
                  ("## Anlagen-Protokoll", _safe(_events, eng, since)),
                  ("## Schreib-Protokoll (HeatPilot, fremde Änderungen)", _safe(_writes, eng, since)),
                  ("## Räume jetzt", _safe(_rooms, eng, rows))]
    parts.append(("## Log (Warnungen, Fehler, Kessel und Warmwasser)", _safe(_log, since)))
    body = "\n\n".join("\n".join(([title] if title else []) + lines) for title, lines in parts)
    if eng is not None:
        budget = MAX_BYTES - len(body.encode()) - 200
        title = f"## Verlauf (30-s-Werte bei Änderung, sonst alle {GRID_S.get(hours, 900) // 60} min)"
        body += "\n\n" + "\n".join([title] + _safe(_series, rows, hours, max(budget, 0)))
    body = scrub(app, body)
    data = body.encode()
    if len(data) > MAX_BYTES:
        body = data[:MAX_BYTES - 60].decode(errors="ignore") + "\n(gekürzt – kürzeren Zeitraum wählen)"
    return body + "\n"


def routes(app, json_response) -> list[tuple]:
    async def short(req):
        try:
            hours = int(req.query.get("hours", DEFAULT_H))
        except ValueError:
            hours = DEFAULT_H
        hours = min(max(hours, 1), 48)
        name = f"heatpilot-kurzbericht-{datetime.now():%Y%m%d-%H%M}-{hours}h.txt"
        return web.Response(text=text(app, hours), content_type="text/plain", charset="utf-8",
                            headers={"Content-Disposition": f'attachment; filename="{name}"'})

    return [("GET", "/api/diagnostics/short", short)]
