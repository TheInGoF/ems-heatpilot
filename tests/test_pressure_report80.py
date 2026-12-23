"""0.80: Druckverlauf mit Nachfüll-Liste und PDF für den Heizungsbauer (Übersicht → Wartung)."""

import re
import zlib
from datetime import datetime
from types import SimpleNamespace

from aiohttp.test_utils import TestClient, TestServer

from heatpilot import pressure_report as pr, web
from heatpilot.store import Store
from test_control34 import run

NOON = int(datetime(2026, 12, 20, 12).timestamp())
DAY = 86400


def house(tmp_path, refills=((-14, 0.4, 1.5), (-4, 0.6, 1.5))):
    """20 Tage: ab dem Nachfüllen fällt der tiefste Druck um 0,1 bar je Tag, tagsüber 0,3 bar mehr."""
    store = Store(tmp_path / "hp.db")
    for d in range(-20, 1):
        base = 1.4 - 0.1 * (d + 20 if d <= -14 else d + 13 if d <= -4 else d + 3)
        for h, extra in ((-6, 0.0), (0, 0.3)):
            store.add_sample(NOON + d * DAY + h * 3600, {"syspress": round(base + extra, 2), "flow": 35 + 50 * extra})
    known = [{"ts": NOON + d * DAY, "from": a, "to": b} for d, a, b in refills]
    return SimpleNamespace(store=store, boiler_health=SimpleNamespace(state={"refills": known}), _boiler=lambda role: "1.3")


def test_days_refills_gap_and_loss(tmp_path):
    data = pr.collect(house(tmp_path), 90, NOON + 3600)
    assert not data["hourly"] and len(data["points"]) == 21
    assert data["count"] == 2 and data["gap_days"] == 10 and data["now"] == 1.3
    newest, first = data["refills"]
    assert (newest["days"], first["days"]) == (10, None) and newest["loss"] is None  # erst drei volle Tage danach
    assert first["loss"] == {"per_day": 0.1, "days": 8, "from": 1.4, "to": 0.6}
    assert data["loss_per_day"] == 0.1


def test_short_range_shows_hours_and_keeps_the_days_since_the_last_filling(tmp_path):
    data = pr.collect(house(tmp_path), 7, NOON + 3600)
    assert data["hourly"] and len(data["points"]) == 14
    assert [r["days"] for r in data["refills"]] == [10]


def test_facts_name_the_vessel_only_with_a_clear_difference():
    def day(i, lo, hi):
        return {"day": f"2026-12-{i:02d}", "ts": 0, "lo": lo, "hi": hi, "flow": 50}

    high = [day(i, 1.2, 1.5) for i in range(1, 5)]
    low = [day(i, 0.5, 1.1) for i in range(5, 9)]
    same = [day(i, 0.7, 1.0) for i in range(5, 9)]
    assert any("Vordruck" in t for t in pr.facts(high + low, []))
    assert not any("Vordruck" in t for t in pr.facts(high + same, []))
    assert pr.facts([], []) == []
    assert "öffnen kann" in pr.facts([day(1, 1.5, 2.7)], [])[0]


def text_of(body: bytes) -> str:
    streams = [zlib.decompress(s) for s in re.findall(rb"stream\n(.*?)\nendstream", body, re.S)]
    return b"\n".join(streams).decode("cp1252")


def test_pdf_contains_list_and_no_names(tmp_path):
    body = pr.pdf(house(tmp_path), 90, NOON + 3600)
    text = text_of(body)
    assert body.startswith(b"%PDF") and "Anlagendruck der Heizung" in text
    assert "06.12.2026" in text and "0,4 bar" in text and "0,10 bar/Tag" in text and "Beobachtungen" in text


def test_pdf_without_values_and_with_many_fillings(tmp_path):
    (tmp_path / "leer").mkdir()
    empty = SimpleNamespace(store=Store(tmp_path / "leer" / "hp.db"), boiler_health=None, _boiler=lambda role: None)
    assert "keine Druckwerte" in text_of(pr.pdf(empty, 90, NOON))
    many = house(tmp_path, refills=[(-20 + i * 0.6, 0.5, 1.4) for i in range(33)])
    assert "und 9 fr" in text_of(pr.pdf(many, 90, NOON + 3600))


def test_api(tmp_path, monkeypatch):
    monkeypatch.delenv("SUPERVISOR_TOKEN", raising=False)
    eng = house(tmp_path)

    async def scenario():
        app = web.make_app(SimpleNamespace(eng=eng, cfg=None, status="läuft", configured=True))
        async with TestClient(TestServer(app)) as client:
            data = await (await client.get("/api/pressure?days=abc")).json()
            pdf = await client.get("/api/pressure/20261223_druckverlauf.pdf?days=90&inline=1")
            assert (await client.get("/api/pressure/anders.pdf")).status == 404
            return data, pdf.content_type, pdf.headers["Content-Disposition"]

    data, kind, disposition = run(scenario())
    assert data["days"] == pr.DAYS and kind == "application/pdf"
    assert re.fullmatch(r'inline; filename="\d{8}_druckverlauf\.pdf"', disposition)
