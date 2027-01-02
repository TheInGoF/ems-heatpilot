"""0.85: Knopf „Jetzt desinfizieren“ – sofort starten, danach spülen, der Termin in den nächsten 3 Tagen entfällt."""

import asyncio
import json
import re
import subprocess
import time
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest
from aiohttp.test_utils import TestClient, TestServer

from heatpilot import dhw_disinfect, disinfect_now, disinfect_status, fill_mode, web
from heatpilot import disinfect_rule as rule
from heatpilot.values import local
from test_dhw_away82 import empty_house
from test_disinfect42 import SUN, SW, TANK, actions, berlin, house, notes, shows, step, switches, ts_of, view, wire
from test_rooms_first847 import rooms

__all__ = ["berlin"]  # Fixture
PAGE = (web.STATIC / "index.html").read_text(encoding="utf-8")
SAT = SUN - timedelta(hours=28)  # Samstag 13:30, der Termin ist Sonntag 17:30
TWO = Path(disinfect_now.__file__).parent


def armed(eng, dc, ts):
    """HeatPilot läuft schon: Termine ab ``ts`` zählen."""
    step(eng, dc, ts)


def press(eng, ts):
    """Den Knopf drücken, wie ``POST api/disinfect/start`` zur Zeit ``ts``."""
    with mock.patch("time.time", return_value=float(ts)):
        eng.ems_ts = float(ts)
        asyncio.run(disinfect_now.start(eng, ts))
        asyncio.run(eng.notifier.flush())


def card(eng, ts):
    with mock.patch("time.time", return_value=float(ts)):
        eng.ems_ts = float(ts)
        return disinfect_now.as_dict(eng, ts)


def done(tmp_path, before=timedelta(hours=28), tank=69):
    """Gedrückt ``before`` vor dem Termin und (mit ``tank``) fertig geworden."""
    eng, ha, dc = house(tmp_path)
    t = ts_of(SUN - before)
    armed(eng, dc, t - 3600)
    press(eng, t)
    shows(eng, switch="on", tank=tank)
    step(eng, dc, t + 2400)
    shows(eng, switch="off", tank=55)
    return eng, ha, dc, t


@pytest.mark.usefixtures("berlin")
def test_starts_at_once_then_flush_and_the_sunday_date_drops(tmp_path):
    eng, ha, dc = house(tmp_path)
    eng.dhw_rec = {"away": False}  # jemand ist da und wach
    t = ts_of(SAT)
    armed(eng, dc, t - 3600)
    c = card(eng, t)
    assert (c["state"], c["why"], c["drops"], c["peak"]) == ("idle", None, "So 18.10. 17:30", 76.0)
    press(eng, t)
    assert switches(ha) == [("turn_on", SW)] and dc.active()
    assert "Sa 13:30 (Knopf) läuft" in notes(ha)[0] and "bis etwa 76 °C heiß" in notes(ha)[0]
    shows(eng, switch="on", tank=58)
    step(eng, dc, t + 1200)
    c = card(eng, t + 1200)
    assert (c["state"], c["tank"], c["goal"]) == ("running", 58.0, 67.0)
    assert view(eng, dc, t + 1200)["run"]["text"].startswith("läuft seit Sa 13:30 (Knopf) – Speicher 58 °C")
    shows(eng, tank=68)
    step(eng, dc, t + 2400)
    c = card(eng, t + 2400)
    assert c["state"] == "flush" and c["last"]["result"] == "gelungen" and "jetzt die Leitungen spülen" in notes(ha)[-1]
    # der Termin am Sonntag entfällt: schon vorher in der Anzeige, dann ohne zu schalten
    v = view(eng, dc, t + 2400)
    assert v["label"] == "So 25.10. 17:30"
    assert v["skip"] == "Termin So 18.10. 17:30 entfällt – letzte Desinfektion Sa 13:30 (Knopf)"
    shows(eng, switch="off", tank=55)
    for minutes in (0, 1, 60, 600, 1000):
        assert not step(eng, dc, ts_of(SUN + timedelta(minutes=minutes)))
    assert len(switches(ha)) == 1 and actions(eng).count(disinfect_status.ACT_SKIP) == 1
    assert not [n for n in notes(ha) if "verpasst" in n]
    assert step(eng, dc, ts_of(SUN + timedelta(days=7)))  # eine Woche später wie immer


@pytest.mark.usefixtures("berlin")
@pytest.mark.parametrize("before, runs", [(timedelta(days=2, hours=23), False), (timedelta(days=3, hours=1), True)])
def test_only_a_date_within_three_days_drops(tmp_path, before, runs):
    eng, _, dc, _ = done(tmp_path, before)
    assert (dc.skips(ts_of(SUN) - 60) is None) is runs
    assert step(eng, dc, ts_of(SUN)) is runs


@pytest.mark.usefixtures("berlin")
def test_failed_run_keeps_the_date(tmp_path):
    eng, ha, dc, t = done(tmp_path, tank=60)
    shows(eng, tank=60)
    step(eng, dc, t + 4 * 3600)
    assert dc.state["last"]["ok"] is False and "flush" not in dc.state
    assert view(eng, dc, t + 4 * 3600)["skip"] is None
    assert step(eng, dc, ts_of(SUN)) and len(switches(ha)) == 2


@pytest.mark.usefixtures("berlin")
def test_dropped_date_counts_nowhere_and_survives_a_restart(tmp_path):
    eng, _, dc, t = done(tmp_path)
    now, sun = local(t + 3000), local(ts_of(SUN))
    assert eng.cfg.next_disinfection(now) == local(ts_of(SUN + timedelta(days=7)))  # auch über die Zeitumstellung
    assert eng.cfg.disinfections(now, sun) == [sun] and eng.cfg.kept_disinfections(now, sun) == []
    assert dhw_disinfect.planned_for(eng.dhw, eng.cfg, sun - timedelta(hours=1), 3.0, 1.0) == []
    assert "disinfect_skip" not in eng.cfg.to_raw()
    eng, ha, dc = wire(eng)  # neue Instanz, Stand aus der Datenbank
    assert dc.skips(t + 3600) == ts_of(SUN)
    assert not step(eng, dc, ts_of(SUN)) and switches(ha) == []


@pytest.mark.usefixtures("berlin")
def test_waiting_date_is_settled_by_the_button(tmp_path):
    """Der Termin wartet auf warme Räume: Der Knopf wartet nicht, danach kommt keine zweite."""
    eng, ha, dc = house(tmp_path)
    rooms(eng, 17.0)
    t = ts_of(SUN)
    armed(eng, dc, t - 3600)
    step(eng, dc, t + 30)
    assert dc.state["waiting"]["rooms"] and switches(ha) == [] and card(eng, t + 60)["cold"]
    press(eng, t + 60)
    assert switches(ha) == [("turn_on", SW)] and "waiting" not in dc.state
    shows(eng, switch="on", tank=69)
    step(eng, dc, t + 2400)
    shows(eng, switch="off", tank=55)
    rooms(eng, 21.0)
    for h in (1, 2, 5, 13):
        step(eng, dc, t + h * 3600)
    assert len(switches(ha)) == 1


@pytest.mark.usefixtures("berlin")
def test_owed_date_is_dropped_too(tmp_path):
    eng, ha, dc, t = empty_house(tmp_path)
    step(eng, dc, t + 30)
    assert dc.state["owed"]
    press(eng, t + 600)
    shows(eng, switch="on", tank=69)
    step(eng, dc, t + 3000)
    assert card(eng, t + 3000)["state"] == "hot"  # niemand da: die Spülphase wartet
    shows(eng, switch="off", tank=55)
    step(eng, dc, t + 7200)
    assert "owed" not in dc.state and len(switches(ha)) == 1


@pytest.mark.usefixtures("berlin")
def test_refuses_with_a_reason(tmp_path):
    t = ts_of(SAT)
    for name, kw, why in (("regler", {"regulator": True}, "Regler"), ("dry", {"mode": "trocken"}, "HeatPilot setzt"),
                          ("aus", {"day": ""}, "kein Desinfektionstermin")):
        eng, ha, _ = house(tmp_path / name, **kw)
        with pytest.raises(ValueError, match=why):
            press(eng, t)
        assert switches(ha) == [] and why in card(eng, t)["why"]
    eng, ha, dc = house(tmp_path / "x")
    armed(eng, dc, t - 3600)
    with mock.patch.object(fill_mode, "active", return_value=True), pytest.raises(ValueError, match="Auffüllmodus"):
        press(eng, t)
    press(eng, t)
    with pytest.raises(ValueError, match="läuft schon"):
        press(eng, t + 5)
    assert len(switches(ha)) == 1


@pytest.mark.usefixtures("berlin")
def test_home_assistant_refuses(tmp_path):
    eng, _, dc = house(tmp_path)
    t = ts_of(SAT)
    armed(eng, dc, t - 3600)
    with mock.patch.object(dc.control, "start_disinfect", side_effect=RuntimeError("kaputt")), \
            pytest.raises(ValueError, match="nicht gestartet .kaputt."):
        press(eng, t)
    assert not dc.active() and not dc.busy and dc.state["last"]["ok"] is False
    assert step(eng, dc, ts_of(SUN))


@pytest.mark.usefixtures("berlin")
def test_button_and_date_at_the_same_moment_switch_once(tmp_path):
    eng, ha, dc = house(tmp_path)
    t = ts_of(SUN)
    armed(eng, dc, t - 3600)
    real = dc.control.start_disinfect

    async def slow(reason):
        await asyncio.sleep(0.01)
        await real(reason)

    async def both():
        press_ = asyncio.create_task(disinfect_now.start(eng, t))
        await asyncio.sleep(0)
        assert disinfect_now.as_dict(eng, t)["state"] == "running"
        dc.plan(t + 1)
        assert not await dc.apply()
        await press_

    with mock.patch("time.time", return_value=float(t)), mock.patch.object(dc.control, "start_disinfect", slow):
        eng.ems_ts = float(t)
        asyncio.run(both())
    assert len(switches(ha)) == 1 and dc.state["run"]["hand"]


def test_rule_needs_success():
    t = SUN.astimezone()
    on = {"ts": t.timestamp() - 2 * 86400, "due": "a"}
    assert rule.too_soon(t, on, {"due": "a", "ok": True}) and not rule.too_soon(t, on, {"due": "a", "ok": None})


def test_api(tmp_path):
    eng, ha, dc = house(tmp_path)
    armed(eng, dc, int(time.time()) - 60)

    async def go():
        app = SimpleNamespace(eng=eng, status="läuft")
        client = TestClient(TestServer(web.make_app(app)))
        await client.start_server()
        try:
            first = await (await client.get("/api/disinfect")).json()
            ok = await client.post("/api/disinfect/start")
            again = await client.post("/api/disinfect/start")
            script = await (await client.get("/desinfektion.js")).text()
            out = first["state"], ok.status, (await ok.json()).get("state"), again.status, (await again.json())["error"], script
            app.eng = None
            return *out, (await client.get("/api/disinfect")).status
        finally:
            await client.close()

    first, ok, state, again, error, script, empty = asyncio.run(go())
    assert (first, ok, state, again, error, empty) == ("idle", 200, "running", 409, "Die Desinfektion läuft schon", 503)
    assert "function loadDisinfect" in script and len(switches(ha)) == 1 and eng.states[TANK]


# ------------------------------------------------------------------ Oberfläche
STUBS = """
const fmt = (v, d = 1) => Number(v).toLocaleString("de-DE", { maximumFractionDigits: d }), esc = (s) => String(s);
const degC = (v) => v === null ? "–" : `${fmt(v, 0)} °C`, clock = (iso) => iso.slice(11, 16), more = (a, b) => `${a} ${b}`;
const kpi = (l, v, u, n = "") => `[${l}: ${v} ${u} ${n}]`, statusLine = (lv, t) => `{${lv}} ${t}`;
"""
IDLE = {"state": "idle", "why": None, "tank": 48.2, "temp": 70, "peak": 76, "goal": None, "since": None, "until": None,
        "cold": True, "drops": "So 18.10. 17:30", "last": None}


def show(tmp_path, expr):
    probe = tmp_path / "probe.js"
    probe.write_text(STUBS + (web.STATIC / "desinfektion.js").read_text(encoding="utf-8")
                     + f"\nprocess.stdout.write(JSON.stringify({expr}));", encoding="utf-8")
    res = subprocess.run(["node", str(probe)], capture_output=True, text=True, timeout=30, check=False)
    assert res.returncode == 0, res.stderr
    return json.loads(res.stdout)


def test_card(tmp_path):
    def html(**kw):
        return show(tmp_path, f"disinfectNowHtml({json.dumps({**IDLE, **kw})})")

    idle = html()
    assert 'onclick="disinfectNow()">Jetzt desinfizieren' in idle and "Speicher jetzt 48 °C" in idle
    off = html(why="Regler am Bus")
    assert 'disabled>Jetzt desinfizieren' in off and "Geht gerade nicht: Regler am Bus" in off
    run = html(state="running", goal=67, since="2026-10-17T13:30:00+02:00")
    assert "nicht duschen" in run and "fertig ab 67 °C" in run and "13:30" in run and "<button" not in run
    flush = html(state="flush", until="2026-10-17T17:10:00+02:00")
    assert "Jetzt die Leitungen spülen" in flush and "17:10" in flush and "<button" not in flush
    ask = show(tmp_path, f"disinfectAsk({json.dumps(IDLE)})")
    assert "76 °C" in ask and "noch zu kalt" in ask and "Der Termin So 18.10. 17:30 entfällt danach" in ask
    assert "Termin" not in show(tmp_path, f"disinfectAsk({json.dumps({**IDLE, 'drops': None})})")


def test_page_wires_the_card():
    assert PAGE.index('<script src="desinfektion.js"></script>') < PAGE.index("<script>\n")
    assert 'if (OV_PAGE === "warmwasser") loadDisinfect()' in PAGE and 'onclick="openDisinfect();' in PAGE
    water = PAGE[PAGE.index('id="ov-warmwasser"'):PAGE.index('id="ov-wartung"')]
    assert re.search(r'class="card" id="dhw-dis"', water)
    assert "/desinfektion.js" in (TWO / "web_guest.py").read_text(encoding="utf-8")
