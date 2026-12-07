"""0.77.1: Kurzbericht zum Hochladen in einen Chat – klein, Text, das Wichtige (Anlass 07.12.2026: die Diagnose-Datei
mit 2,6 MB sprengte den Chat)."""

import asyncio
import logging
from datetime import datetime

from heatpilot import diag_short as ds
from heatpilot import diagnostics

from test_diagnostics import make_app

T0 = 1_796_000_000


def rec(level, logger, msg, ts):
    return {"ts": datetime.fromtimestamp(ts).astimezone().isoformat(timespec="seconds"), "level": level,
            "logger": logger, "message": msg}


def fill(app, n=720, step=30):
    """6 h 30-s-Werte: Brenner an mit Soll 90, dann HeatPilot senkt auf 55 (wie am 07.12.)."""
    st = app.eng.store
    for i in range(n):
        ts = T0 - (n - i) * step
        sel = 90.0 if i < n // 2 else 55.0
        s = {"t_out": 1.0, "flow": 30 + i * 0.05, "sel_flow": sel, "ret": 30.0, "burner_pow": 100.0,
             "burner_on": i < n // 2 + 1, "heating": True, "dhw": False, "pump_on": True, "syspress": 1.4}
        b = {"hp_ziel": 55, "hp_grund": f"heizt (ca. {n - i} min)" if i < n // 2 else "über der Grenze",
             "hp_vorlauf_entscheidung": "x"}
        st.add_live(ts, {"s": s, "r": {"climate.wz": [18.3, 20.0, 40, 50, "heat"]}, "b": b}, 10 ** 9)
    st.add_boiler_event(T0 - 600, "heat_off", None, None, "Heizen abschalten an")
    st.add_control_log(T0 - 300, "boiler", "flow", 55.0, "über der Grenze")
    st.db.commit()


def test_report_has_all_parts_and_stays_small(tmp_path, monkeypatch):
    app = make_app(tmp_path)
    fill(app)
    monkeypatch.setattr(app.cfg, "emsesp_host", "192.168.1.5")
    ring = [rec("WARNING", "heatpilot.boiler_watch", f"Kessel: Soll {v} °C verworfen", T0 - 900 + v) for v in range(50)]
    ring += [rec("INFO", "heatpilot.boiler_control", "Vorlauf-Soll → 55 °C", T0 - 100),
             rec("INFO", "heatpilot.presence", "Ingo kommt", T0 - 50)]
    monkeypatch.setattr(diagnostics.RING, "records", ring)
    out = ds.text(app, 6, now_ts=T0)
    for part in ("# HeatPilot Kurzbericht", "## Fehler und offene Probleme", "## Kessel jetzt", "## Anlagen-Protokoll",
                 "## Schreib-Protokoll", "## Räume jetzt", "## Log", "## Verlauf"):
        assert part in out, part
    assert "192.168.1.5" not in out and "emsesp_host=" not in out  # keine Adressen, auch nicht im Selbsttest
    assert "Wz: ist 18.3, soll 20.0, ventil 40" in out and "heat_off: Heizen abschalten an" in out
    assert "Wz: flow 55 (über der Grenze)" in out or "boiler: flow 55 (über der Grenze)" in out
    assert out.count("verworfen") == 1 and "(×50, zuletzt" in out  # gleiche Meldungen einmal
    assert "Vorlauf-Soll → 55 °C" in out and "Ingo kommt" not in out  # Kessel-INFO ja, andere nein
    series = out.split("## Verlauf")[1].strip().splitlines()
    assert len(series) < 100 and any(",90.0," in line for line in series) and any(",55.0," in line for line in series)
    assert any("über der Grenze" in line for line in series)  # Wechsel des Grunds steht drin
    assert len(out.encode()) <= ds.MAX_BYTES


def test_long_period_is_cut_from_the_front(tmp_path, monkeypatch):
    app = make_app(tmp_path)
    fill(app, n=5760, step=30)  # 48 h
    monkeypatch.setattr(ds, "MAX_BYTES", 6000)
    monkeypatch.setattr(ds, "GRID_S", {48: 30})  # jede Zeile – damit es zu viel wird
    out = ds.text(app, 48, now_ts=T0)
    assert len(out.encode()) <= 6000 and "ältere Zeilen weggelassen" in out
    last = out.rstrip().splitlines()[-1]
    assert last.startswith(datetime.fromtimestamp(T0 - 30).strftime("%d. %H:%M:%S"))  # das Neueste bleibt, mit Datum


def test_parts_may_fail_and_without_engine(tmp_path, monkeypatch):
    app = make_app(tmp_path)
    monkeypatch.setattr(ds, "_boiler", lambda eng: 1 / 0)
    out = ds.text(app, 1, now_ts=T0)
    assert "(nicht lesbar: ZeroDivisionError" in out and "## Log" in out
    app.eng = None
    out = ds.text(app, 1, now_ts=T0)
    assert "## Log" in out and "## Kessel" not in out


def test_route_gives_a_text_file(tmp_path):
    app = make_app(tmp_path)
    (method, path, handler), = ds.routes(app, None)
    req = type("R", (), {"query": {"hours": "999"}})()
    resp = asyncio.run(handler(req))
    assert (method, path) == ("GET", "/api/diagnostics/short") and resp.content_type == "text/plain"
    assert "-48h.txt" in resp.headers["Content-Disposition"] and resp.text.startswith("# HeatPilot Kurzbericht")


def test_log_keeps_warnings_before_info(monkeypatch):
    monkeypatch.setattr(ds, "LIMITS", {**ds.LIMITS, "log": 3})
    ring = [rec("INFO", "heatpilot.boiler_control", f"Zeile {c}", T0 - 50 + i) for i, c in enumerate("abcd")]
    ring.append(rec("ERROR", "heatpilot.engine", "kaputt", T0 - 10))
    monkeypatch.setattr(diagnostics.RING, "records", ring)
    out = ds._log(T0 - 3600)
    assert len(out) == 3 and "kaputt" in out[-1] and logging.getLevelName("ERROR") == 40
