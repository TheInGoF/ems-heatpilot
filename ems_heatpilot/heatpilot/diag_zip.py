"""Diagnose-Paket (seit 0.77.1): alles zur Fehlersuche als ZIP mit einzelnen Dateien.

Anlass (07.12.2026): Eine Textdatei zählt im Chat ganz als Eingabe (Token-Grenze); eine ZIP-Datei liegt dort als
Datei und wird nur gezielt gelesen. Deshalb steht die Diagnose hier in Teilen, jede für sich durchsuchbar:

* ``00-kurzbericht.txt`` – der Kurzbericht (``diag_short``), zuerst lesen,
* ``01-inhalt.txt`` – was in welcher Datei steht,
* ``log.txt`` – das Log im Speicher (bis 3000 Meldungen), eine Zeile je Meldung; ``logdatei/`` – die Log-Dateien
  (``heatpilot.log`` und ältere, zusammen bis 12 MB),
* ``30s-werte.csv`` – die 30-s-Werte des Zeitraums (``live_log.csv_text``),
* die Tabellen als CSV (``TABLES``) und ``anlagen-protokoll.csv``,
* ``diagnose.json`` – der Rest der Diagnose-Datei (Einstellungen, Selbsttest, Modelle, Zustände …).

Adressen und Zugangsdaten aus den Einstellungen sind in allen Textdateien ersetzt (``diag_short.scrub``). Nicht
anonymisiert: Raumnamen, Entitäten und Anwesenheit stehen drin – wie in der Diagnose-Datei.
"""

from __future__ import annotations

import csv
import io
import json
import time
import zipfile
from datetime import datetime

from aiohttp import web

from . import diag_short, diagnostics, live_log

TABLES = {"samples": "messwerte.csv", "room_samples": "raeume.csv", "person_samples": "personen.csv",
          "hourly": "stundenwerte.csv", "daily": "tageswerte.csv", "burner_events": "brenner.csv",
          "control_log": "schreib-protokoll.csv", "preview_log": "trockenlauf.csv", "valve_dry_log": "ventile.csv",
          "valve_subst": "ventil-ersatz.csv"}
LOG_FILES_MAX = 12_000_000
DEFAULT_H = 48
INHALT = """Diagnose-Paket von EMS HeatPilot {version}, erstellt {created}, Zeitraum {hours} h.

Zuerst 00-kurzbericht.txt lesen (Fehler, Kessel, Protokolle, Log zusammengefasst, Verlauf bei Änderungen).
Den Rest nur gezielt durchsuchen (z. B. grep nach Uhrzeit oder Stichwort), nicht ganz lesen:

{files}
Zeiten: Ortszeit des Add-ons (Spalte ts = Unix-Sekunden). Adressen und Zugangsdaten sind ersetzt (<emsesp_host> …).
"""
ABOUT = {"log.txt": "Log im Speicher, eine Zeile je Meldung (Zeit, Stufe, Bereich, Text)",
         "30s-werte.csv": "Kessel, HeatPilot-Entscheidung (hp_…), Räume und Personen alle 30 s",
         "anlagen-protokoll.csv": "Kesselstatus, Störungen, Druck, Heizsperre",
         "diagnose.json": "Einstellungen, Selbsttest, erkannte Entitäten, Modelle, Zustände der Steuerungen",
         "messwerte.csv": "Messwerte des Hauses (Rechentakt)", "raeume.csv": "Raum-Messwerte (Rechentakt)",
         "schreib-protokoll.csv": "was HeatPilot geschrieben hat und fremde Änderungen (neueste zuerst)",
         "personen.csv": "zu Hause und Entfernung je Person", "stundenwerte.csv": "Gas, außen, innen je Stunde",
         "tageswerte.csv": "Tageswerte", "brenner.csv": "Brenner an/aus", "trockenlauf.csv": "Plan im Trockenlauf",
         "ventile.csv": "Ventil-Trockenlauf", "ventil-ersatz.csv": "Ersatzwerte für Ventile"}


def _csv(rows: list[dict]) -> str:
    if not rows:
        return "(keine Einträge im Zeitraum)\n"
    cols: list[str] = []
    for r in rows:
        cols += [k for k in r if k not in cols]
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def _log_text(records) -> str:
    lines = []
    for r in records:
        lines.append(f"{r['ts']} {r['level']} {r['logger']}: {r['message']}")
        if r.get("exception"):
            lines += ["    " + x for x in r["exception"].rstrip().splitlines()]
    return "\n".join(lines) + "\n"


def _log_files() -> list[tuple[str, bytes]]:
    """Die Log-Dateien, neueste zuerst, zusammen höchstens ``LOG_FILES_MAX``."""
    out, total = [], 0
    try:
        files = sorted(diagnostics.log_dir().glob("heatpilot.log*"), key=lambda p: p.stat().st_mtime, reverse=True)
    except OSError:
        return []
    for p in files:
        try:
            data = p.read_bytes()
        except OSError:
            continue
        if total + len(data) > LOG_FILES_MAX:
            break
        total += len(data)
        out.append((f"logdatei/{p.name}", data))
    return out


def build(app, hours: int = DEFAULT_H, now_ts: float | None = None) -> bytes:
    """Das Paket als ZIP-Bytes (im Hauptthread aufrufen: die SQLite-Verbindung ist threadgebunden)."""
    now = int(now_ts or time.time())
    def clean(text: str) -> str:
        return diag_short.scrub(app, text)

    files: dict[str, str] = {"00-kurzbericht.txt": diag_short.text(app, min(hours, 24), now)}
    data = diagnostics.bundle(app, hours, now_ts=now)
    files["log.txt"] = _log_text(data.pop("log", []))
    eng = app.eng
    if eng is not None:
        files["30s-werte.csv"] = live_log.csv_text(eng, hours, now)
        files["anlagen-protokoll.csv"] = _csv([dict(r) for r in eng.store.query(
            "SELECT ts, kind, code, value, text FROM boiler_events WHERE ts >= ? ORDER BY ts", (now - hours * 3600,))])
        for key, name in TABLES.items():
            rows = data.pop(key, None)
            if rows:
                files[name] = _csv(rows)
    files["diagnose.json"] = json.dumps(data, ensure_ascii=False, default=str, indent=1)
    logs = _log_files()
    listing = "".join(f"- {n}: {ABOUT.get(n, '')}\n" for n in files if not n.startswith("00")) + \
        "".join(f"- {n}\n" for n, _ in logs)
    files["01-inhalt.txt"] = INHALT.format(version=data.get("version"), created=data.get("created"), hours=hours,
                                           files=listing)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(files):
            z.writestr(name, clean(files[name]))
        for name, raw in logs:
            z.writestr(name, clean(raw.decode("utf-8", errors="replace")))
    return out.getvalue()


def routes(app, json_response) -> list[tuple]:
    async def package(req):
        try:
            hours = int(req.query.get("hours", DEFAULT_H))
        except ValueError:
            hours = DEFAULT_H
        hours = min(max(hours, 1), live_log.KEEP_H)
        name = f"heatpilot-diagnose-{datetime.now():%Y%m%d-%H%M}-{hours}h.zip"
        return web.Response(body=build(app, hours), content_type="application/zip",
                            headers={"Content-Disposition": f'attachment; filename="{name}"'})

    return [("GET", "/api/diagnostics/zip", package)]
