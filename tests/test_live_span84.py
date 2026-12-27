"""0.84: Live-Ansicht bis 7 Tage – Schieberegler, 5-min-Raster über 24 h, Tagesachse, Gas je Tag."""

import json
import os
import re
import subprocess
from pathlib import Path

from heatpilot import live
from heatpilot.config import Config
from heatpilot.discovery import Discovered, Room
from heatpilot.engine import Engine
from heatpilot.store import Store

NOW = 1_790_000_100
PAGE = (Path(live.__file__).parent / "static" / "index.html").read_text(encoding="utf-8")


def engine(tmp_path):
    eng = Engine(Config(), Store(tmp_path / "w.db"), Discovered(rooms=[Room("Wz", "climate.wz")]))
    for ts in range(NOW - 8 * 86400, NOW - 99, 300):  # letzter Messpunkt vor 5 min
        eng.store.add_sample(ts, {"flow": 40.0})
        eng.store.add_room_samples([(ts, "climate.wz", 20.0, 21.0, 40.0, None)])
    eng.store.commit()
    for ts in range(NOW - 12 * 3600, NOW + 1, 30):
        eng.live.add(ts, {"flow": 41.0}, [("climate.wz", 20.5, 21.0, 10.0, 55.0)])
    return eng


def test_long_ranges_use_the_five_minute_grid(tmp_path):
    eng = engine(tmp_path)
    day, week = (live.series(eng, h, NOW)["series"] for h in (live.FINE_H, live.MAX_H))
    assert day["ts"][-1] - day["ts"][-2] == 30 and len(day["ts"]) > 1400  # bis 24 h: die letzten 12 h alle 30 s
    assert len(week["ts"]) == 7 * 288 + 10 and week["ts"] == sorted(set(week["ts"]))
    assert week["ts"][0] - (NOW - 7 * 86400) < 300 and week["ts"][-1] == NOW  # ganze Woche, trotzdem aktuell
    steps = {b - a for a, b in zip(week["ts"], week["ts"][1:])}
    assert max(steps) == 300 and week["flow"][-1] == 41.0


def test_long_range_without_database_keeps_the_buffer(tmp_path):
    eng = Engine(Config(), Store(tmp_path / "n.db"), Discovered(rooms=[Room("Wz", "climate.wz")]))
    for ts in range(NOW - 600, NOW + 1, 30):  # frisch eingerichtet: noch kein Messpunkt gespeichert
        eng.live.add(ts, {"flow": 41.0}, [])
    assert len(live.series(eng, live.MAX_H, NOW)["series"]["ts"]) == 21


def run(tmp_path, expr: str):
    """Funktionen der Seite (ohne Oberfläche) in Node auswerten."""
    def block(start: str, end: str) -> str:
        return PAGE[PAGE.index(start):PAGE.index(end, PAGE.index(start))]
    code = [re.search(r"^const WEEKDAYS = .*$", PAGE, re.M).group(), re.search(r"^const wday = .*$", PAGE, re.M).group(),
            re.search(r"^const dateOf = .*$", PAGE, re.M).group(), re.search(r"^const LIVE_SPANS = .*$", PAGE, re.M).group(),
            re.search(r"^const spanText = .*$", PAGE, re.M).group(), block("function timeTicks(", "\n// Mehrere Linien"),
            block("const isDays = ", "\n// Mitternacht als Haarlinie"), block("function gasBars(", "\n// Gas (0.43)")]
    probe = tmp_path / "probe.js"
    probe.write_text("\n".join(code) + f"\nprocess.stdout.write(JSON.stringify({expr}));", encoding="utf-8")
    res = subprocess.run(["node", str(probe)], capture_output=True, text=True, timeout=30, check=False,
                         env={**os.environ, "TZ": "Europe/Berlin"})
    assert res.returncode == 0, res.stderr
    return json.loads(res.stdout)


def test_slider_stops_match_the_api(tmp_path):
    spans, texts = run(tmp_path, "[LIVE_SPANS, LIVE_SPANS.map(spanText)]")
    assert spans == sorted(spans) and spans[-1] == live.MAX_H and {48, 72} <= set(spans)
    assert texts[4:7] == ["24 h", "2 Tage", "3 Tage"] and texts[-1] == "7 Tage"
    slider = re.search(r'<input type="range" id="live-span"[^>]*>', PAGE).group()
    assert f'max="{len(spans) - 1}"' in slider and f'value="{spans.index(12)}"' in slider and "let LIVE_H = 12;" in PAGE


def test_axis_shows_days_instead_of_overlapping_times(tmp_path):
    t = 1_797_945_000  # Di 22.12.2026, 14:10
    week, two, day = run(tmp_path, f"[dayTicks({t} - 604800, {t}), dayTicks({t} - 172800, {t}), dayTicks({t} - 86400, {t})]")
    assert [x[1] for x in week] == ["Di", "Mi", "Do", "Fr", "Sa", "So", "Mo", "Di"]
    assert [x[1] for x in two] == ["So", "Mo", "Di"] and all(":" in x[1] for x in day)


def test_gas_sums_to_calendar_days(tmp_path):
    t = 1_797_894_000  # Di 22.12.2026, 00:00
    bars = run(tmp_path, f"gasBars([[{t} - 7200, 1], [{t} - 3600, 2], [{t}, 4], [{t} + 7200, 8]], true)")
    assert bars == [[t - 7200, t, 3], [t, t + 10800, 12]]
    assert run(tmp_path, f"gasBars([[{t}, 4]], false)") == [[t, t + 3600, 4]]
