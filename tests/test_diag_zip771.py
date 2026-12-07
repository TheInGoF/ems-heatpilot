"""0.77.1: Diagnose-Paket als ZIP – einzelne Dateien statt einer großen JSON, damit ein Chat sie nur gezielt liest
(Anlass 07.12.2026: eine Textdatei zählt ganz als Eingabe, eine ZIP nicht)."""

import asyncio
import io
import zipfile

from heatpilot import diag_zip, diagnostics

from test_diag_short771 import T0, fill, rec
from test_diagnostics import make_app


def names_and_files(blob):
    z = zipfile.ZipFile(io.BytesIO(blob))
    return z.namelist(), {n: z.read(n).decode() for n in z.namelist()}


def test_package_has_short_report_first_and_parts(tmp_path, monkeypatch):
    app = make_app(tmp_path)
    fill(app, n=200)
    app.cfg.emsesp_host = "192.168.1.5"
    monkeypatch.setenv("HEATPILOT_LOG_DIR", str(tmp_path))
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "heatpilot.log").write_text("x WARNING EMS-ESP 192.168.1.5 antwortet nicht\n")
    monkeypatch.setattr(diagnostics.RING, "records", [rec("ERROR", "heatpilot.engine", "kaputt", T0)])
    names, files = names_and_files(diag_zip.build(app, 48, now_ts=T0))
    assert names[0] == "00-kurzbericht.txt" and "01-inhalt.txt" in names
    for n in ("log.txt", "30s-werte.csv", "anlagen-protokoll.csv", "schreib-protokoll.csv", "diagnose.json",
              "logdatei/heatpilot.log"):
        assert n in names, n
    assert files["00-kurzbericht.txt"].startswith("# HeatPilot Kurzbericht")
    assert "ERROR heatpilot.engine: kaputt" in files["log.txt"] and "heat_off" in files["anlagen-protokoll.csv"]
    assert "zuerst 00-kurzbericht.txt" in files["01-inhalt.txt"].lower() and "- log.txt:" in files["01-inhalt.txt"]
    assert all("192.168.1.5" not in t for t in files.values())  # Adresse überall ersetzt
    assert "<emsesp_host>" in files["logdatei/heatpilot.log"]
    assert '"log"' not in files["diagnose.json"]  # Log steht nur in log.txt


def test_log_files_limit(tmp_path, monkeypatch):
    monkeypatch.setenv("HEATPILOT_LOG_DIR", str(tmp_path))
    (tmp_path / "logs").mkdir()
    for i in range(3):
        (tmp_path / "logs" / f"heatpilot.log.{i + 1}").write_bytes(b"a" * 600)
    monkeypatch.setattr(diag_zip, "LOG_FILES_MAX", 1300)
    assert len(diag_zip._log_files()) == 2


def test_route_gives_a_zip(tmp_path):
    app = make_app(tmp_path)
    (method, path, handler), = diag_zip.routes(app, None)
    req = type("R", (), {"query": {"hours": "x"}})()
    resp = asyncio.run(handler(req))
    assert (method, path) == ("GET", "/api/diagnostics/zip") and resp.content_type == "application/zip"
    assert "-48h.zip" in resp.headers["Content-Disposition"] and resp.body[:2] == b"PK"
