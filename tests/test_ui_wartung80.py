"""0.80: Übersicht → Wartung (``static/wartung.js``): Auffüllmodus, Nachfüll-Liste, Grenzen – Texte und Einbau."""

import json
import re
import subprocess
from pathlib import Path

PKG = Path(__file__).resolve().parents[1] / "ems_heatpilot" / "heatpilot"
PAGE = (PKG / "static" / "index.html").read_text(encoding="utf-8")
STUBS = """
const fmt = (v, d = 1) => v === null || v === undefined ? "–" : Number(v).toLocaleString("de-DE", { maximumFractionDigits: d });
const esc = (s) => String(s), kpi = (l, v, u, n = "") => `[${l}: ${v} ${u} ${n}]`, more = (a, b) => a;
const seg = () => "", statusLine = (lv, t) => `{${lv}} ${t}\\n`;
"""


def show(tmp_path, expr: str) -> str:
    """Ausdruck mit den Funktionen der Seite auswerten; HTML-Marken fallen weg."""
    probe = tmp_path / "probe.js"
    probe.write_text(STUBS + (PKG / "static" / "wartung.js").read_text(encoding="utf-8")
                     + f"\nprocess.stdout.write(JSON.stringify({expr}));", encoding="utf-8")
    res = subprocess.run(["node", str(probe)], capture_output=True, text=True, timeout=30, check=False)
    assert res.returncode == 0, res.stderr
    return re.sub(r"<[^>]*>", " ", json.loads(res.stdout))


FILL = {"active": True, "left_s": 600, "minutes": 30, "press": 1.0, "press_start": 0.7, "goal": 1.5, "pump": True,
        "flow": 34, "note": None, "last": None,
        "valves": [{"name": "Flur", "current": 100, "open": True, "tries": 0, "failed": False},
                   {"name": "Küche", "current": 41, "open": False, "tries": 9, "failed": True}]}


def test_fill_card_running_and_idle(tmp_path):
    text = show(tmp_path, f"fillHtml({json.dumps(FILL)})")
    assert "Auffüllmodus läuft" in text and "Start 0,7 bar" in text and "[Pumpe: läuft" in text
    assert "{err} 1 von 2 Ventilen offen" in text and "Antwortet nicht: Küche" in text and "✓ Flur 100 %" in text
    done = {**FILL, "valves": FILL["valves"][:1], "pump": False}
    assert "{ok} Alle Ventile offen" in show(tmp_path, f"fillHtml({json.dumps(done)})")
    idle = {**FILL, "active": False, "last": {"ts": 1798015080, "start": 0, "from": 1.0, "to": 1.6}}
    text = show(tmp_path, f"fillHtml({json.dumps(idle)})")
    assert "Auffüllmodus starten (30 min)" in text and "1,0 bar → 1,6 bar" in text


def test_pressure_card_lists_refills(tmp_path):
    data = {"days": 90, "hourly": False, "points": [], "low": 1.0, "now": 1.4, "min": 0.3, "max": 1.7, "count": 1,
            "gap_days": None, "loss_per_day": 0.053, "facts": ["Höchster Druck 1,7 bar."],
            "refills": [{"ts": 1796555220, "from": 0.5, "to": 1.4, "days": None, "loss": {"per_day": 0.053, "days": 15}}]}
    text = show(tmp_path, f"pressHtml({json.dumps(data)})")
    assert "0,5 bar → 1,4 bar" in text and "0,05 bar/Tag" in text and "Für den Heizungsbauer (PDF)" in text
    assert "[Abstand: – Tage" in text and "nachfüllen unter 1,0 bar" in text


def test_pdf_name_has_the_date_first(tmp_path):
    day = PAGE[PAGE.index("const fileDay"):].split("\n", 1)[0]
    text = show(tmp_path, "(() => { let args; globalThis.$ = () => null; globalThis.pdfOpen = (...a) => { args = a; };"
                          f" {day.replace('const fileDay', 'globalThis.fileDay')} pressPdf(true); return args.join('|'); }})()")
    assert re.fullmatch(r"api/pressure/(\d{8}_druckverlauf\.pdf)\?days=90\|\1\|\|true", text), text


def test_limit_card(tmp_path):
    value = {"entity": "number.x", "current": 55, "want": 55, "orig": 90, "open": False, "tries": 0}
    limits = {"flow_max": 55, "hyst": 10, "top": 65, "blocked": None,
              "values": {"top": value, "hyst": {**value, "current": 10, "want": 5, "tries": 2}}}
    text = show(tmp_path, f"limitHtml({json.dumps({'limits': limits})})")
    assert "55 + 10 = 65 °C" in text and "{ok} Heiztemperatur am Kessel: 55 °C" in text
    assert "{warn} Ausschaltdifferenz: 10 K – soll höchstens 5 K, 2. Versuch" in text
    dial = {**limits, "values": {**limits["values"], "top": {**value, "current": 90, "tries": 3, "refused": True}}}
    text = show(tmp_path, f"limitHtml({json.dumps({'limits': dial})})")
    assert "{warn} Heiztemperatur am Kessel: 90 °C – gibt der Kessel selbst vor" in text and "auf etwa 55 °C stellen" in text
    limits["values"]["hyst"]["want"] = None
    assert "nicht begrenzt" in show(tmp_path, f"limitHtml({json.dumps({'limits': limits})})")
    assert "nicht verfügbar" in show(tmp_path, "limitHtml(null)")


def test_page_is_wired():
    assert PAGE.index('<script src="wartung.js"></script>') < PAGE.index("<script>\n")
    assert '["wartung", "Wartung"]' in PAGE and all(f'id="wt-{k}"' in PAGE for k in ("fill", "press", "limit"))
    assert 'if (OV_PAGE === "wartung") loadWartung()' in PAGE
    assert 'a.action === "fill"' in PAGE and PAGE.count("openFill()") == 2  # Meldung „Zu wenig Wasser“, Druck in Live
    assert '"boiler_hyst_max",' in PAGE and 'num("f-boiler_hyst_max"' in PAGE
    assert '"action": "fill"' in (PKG / "heat_stop.py").read_text(encoding="utf-8")
