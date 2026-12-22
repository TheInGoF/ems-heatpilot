"""Laufende Lernkontrolle und Nachwärme – vom erhaltenen Altmodell bis zum Stellbefehl."""

import asyncio
import copy
import time
from types import SimpleNamespace as NS

import pytest

from heatpilot import room_learning as learning, thermal_response as response, valve_pid
from heatpilot.room_model import RoomModel
from test_boiler41 import T0
from test_control34 import climate
from test_fixed_rooms78 import LEGACY, OLD, setup, state
from test_valve_device781 import COUCH, FENSTER, T1, TEMPS, VALVE1, VALVE2, connect, ZigbeeHome
from test_valve_pid51 import ENT, vhouse

KEY = "climate.wz"
SAMPLE = {"t_out": 4.0, "flow": 44.0, "pump_mod": 80, "dhw": 0, "wind": 0.0}


def mature(floor=False):
    model = RoomModel("Wohnzimmer", floor=floor)
    for r in model.rlss:
        r.updates = 11917
        r.err_sq_ewma = 0.01
        for i, row in enumerate(r.P):
            row[i] *= 0.0001
    model.excitation = 100
    return model


@pytest.mark.parametrize("floor", [True, False])
def test_keep_learned_models_across_upgrade_device_change_and_restart(tmp_path, monkeypatch, floor):
    async def scenario():
        raw = copy.deepcopy(LEGACY)
        if not floor:
            for field in ("floor_type", "floor_max_flow"):
                raw["rooms"][0].pop(field)
        app = setup(tmp_path, monkeypatch, raw)
        app.ha = ZigbeeHome()
        await app.build(False)
        eng = app.eng
        eng.rooms[OLD] = mature(floor)
        eng.store.add_room_samples([(T0, OLD, 19.2, 21, 33, 41)])
        eng.save()
        eng.store.db.execute("DELETE FROM kv WHERE key=?", (learning.KV,))
        eng.store.commit()
        snapshot = eng.store.get("model.room." + OLD)
        eng.store.db.close()
        app = type(app)()
        app.ha = ZigbeeHome()
        await app.build(False)
        assert app.eng.rooms[OLD].to_dict() == snapshot
        await connect(app, sensors=TEMPS[:1], temperature_mode="min", temperature_sources=[T1, COUCH, FENSTER])
        eng = app.eng
        assert eng.rooms[OLD].to_dict() == snapshot
        now = int(time.time())
        assert learning.summary(eng, OLD, now)["fast"] == (not floor)
        eng.states[VALVE1]["state"] = "80"
        eng.states[VALVE2]["state"] = "20"
        eng.control_loop.rooms[OLD] = {"desired": 21}
        for i in range(7):
            learning.observe(eng, now + 300 * i, SAMPLE, eng.snapshot()[1])
        st = learning.summary(eng, OLD, now + 1800)
        assert [x["curve"]["cold"]["mean"] for x in st["devices"]] == [80, 20]
        assert st["forecast"][0]["n"] == 1
        await app.build(False)
        assert app.eng.rooms[OLD].to_dict() == snapshot
        assert learning.summary(app.eng, OLD, now + 1800) == st
        assert app.eng.store.query("SELECT temp FROM room_samples WHERE ts=?", (T0,))[0]["temp"] == 19.2
        assert not app.ha.calls
    asyncio.run(scenario())


@pytest.mark.parametrize("fresh,steps", [(True, 3), (False, 8)])
@pytest.mark.parametrize("error,sign", [(0.1, 1), (-0.1, -1)])
def test_only_gain_accelerates_and_stops_when_stable(fresh, steps, error, sign):
    model = mature()
    before = copy.deepcopy(model.to_dict())
    s = {"source": [KEY], "cut": T0 if fresh else 0}
    eng = NS(learning={"rooms": {KEY: s}})

    def advance(i, err):
        s["ts"] = T0 + i * 1800
        learning.calibrate(eng, KEY, model, s["ts"] - 1800, s["ts"], err, .1, None)

    for i in range(1, steps):
        advance(i, error)
    assert model.to_dict() == before
    advance(steps, error)
    for r, old in zip(model.rlss, before["rlss"]):
        assert r.theta[0] == pytest.approx(old["theta"][0] * (1 + sign * (0.02 if fresh else 0.01)))
        assert r.theta[1:] == old["theta"][1:] and r.P == old["P"] and r.updates == 11917
    for i in range(steps + 1, 100):
        advance(i, error)
    assert 0.8 <= s["factor"] <= 1.25
    stable = model.to_dict()
    for i in range(100, 150):
        advance(i, .01)
    assert model.to_dict() == stable


def test_live_ticks_learn_but_do_not_repeat_or_count_open_windows(tmp_path):
    eng, _, loop, _ = vhouse(tmp_path)
    eng.rooms[KEY] = mature()
    room = eng.found.rooms[0]
    room.sensors = [{"kind": "window", "entity": "binary_sensor.window"}]
    eng.on_state("binary_sensor.window", state("binary_sensor.window", "off"))
    eng.found.boiler["heating_pump"] = "binary_sensor.pump"
    eng.on_state("binary_sensor.pump", state("binary_sensor.pump", "on"))
    eng.states[ENT]["state"] = "100"
    st = eng.learning["rooms"][KEY]
    st["cut"] = T0
    for i in range(19):
        climate(eng, KEY, 18 + i * 0.045, 21)
        eng.tick(T0 + i * 300)
    assert st["heated"] == 3 and st["factor"] > 1
    seen = copy.deepcopy(st)
    eng.tick(T0 + 18 * 300)
    assert st == seen
    n = eng.rooms[KEY].rls.updates
    eng.on_state("binary_sensor.window", state("binary_sensor.window", "on"))
    for i in range(19, 25):
        eng.tick(T0 + i * 300)
    assert "pending" not in st and "point" not in st and eng.rooms[KEY].rls.updates == n


def test_scoring_frozen_predictions_all_horizons_and_expiry():
    st = {"pending": [[T0, 20, {"30": 20.25, "60": 21, "120": 22.25}]]}
    for h, measured in [(30, 20.5), (60, 21), (120, 22)]:
        response.compare(st, T0 + h * 60, measured, 300)
        response.compare(st, T0 + h * 60, measured, 300)
    rows = response.scores(st, T0 + 7200)
    assert [row["n"] for row in rows] == [1, 1, 1]
    assert [row["mae"] for row in rows] == [.25, 0, .25]
    assert [row["bias"] for row in rows] == [-.25, 0, .25]
    assert [row["baseline"] for row in rows] == [.5, 1, 2]
    assert not st["pending"]
    assert not any(row["n"] for row in response.scores(st, T0 + 15 * 86400))


def test_forecast_does_not_change_model_handles_dhw_and_gaps():
    model = mature()
    before = copy.deepcopy(model.to_dict())
    hot = response.forecast(model, 20, SAMPLE, 100)
    cold = response.forecast(model, 20, {**SAMPLE, "dhw": 1}, 100)
    assert hot["120"] > hot["60"] > hot["30"] > 20 > cold["30"] > cold["60"] > cold["120"]
    assert model.to_dict() == before
    assert not response.forecast(model, 20, {}, 100)
    st = {"pending": [[T0, 20, hot]]}
    response.compare(st, T0 + 1800 + 151, 22, 300)
    assert "scores" not in st and len(st["pending"][0][2]) == 2


def test_sensor_switch_cancels_pending_and_mixed_windows(tmp_path):
    eng, _, _, _ = vhouse(tmp_path)
    room = eng.found.rooms[0]
    room.sensors = TEMPS[:1]
    eng.on_state(T1, state(T1, 18.5, device_class="temperature"))
    eng.rooms[KEY] = mature()
    for i in range(6):
        learning.observe(eng, T0 + i * 300, SAMPLE, eng.snapshot()[1])
    st = eng.learning["rooms"][KEY]
    assert len(st["pending"]) == 6
    eng.on_state(T1, None)
    learning.observe(eng, T0 + 1800, SAMPLE, eng.snapshot()[1])
    assert not st.get("scores") and len(st["pending"]) == 1 and st["source"] == [KEY]
    assert learning.mixed(eng, KEY, T0, T0 + 1800)
    assert learning.anticipation(eng, room, T0 + 1800, 20, 21) == (0, False)


def test_tail_requires_three_closures_then_brakes_only_on_rise(tmp_path):
    eng, _, loop, vp = vhouse(tmp_path, temp=21)
    loop.rooms[KEY] = {"desired": 21}
    st = eng.learning["rooms"][KEY]
    st.update(ts=T0, source=[KEY])
    for n in range(3):
        t = T0 - (3 - n) * 3600
        response.observe_tail(st, t, 20.9, 60, True)
        for i in range(4):
            response.observe_tail(st, t + (i + 1) * 300, 21 + i * 0.08, 0, False)
        if n < 2:
            assert response.residual(st) is None
    assert response.residual(st) == .24
    for i in range(5):
        response.observe_tail(st, T0 - (4 - i) * 300, 20.6 + i * .1, 40, True)
    vp.plan(T0)
    trace = vp.calculations[KEY]
    assert trace["brake"] == 6 and trace["target"] == round(trace["feedforward"] - 6)
    assert response.lead(st, T0, 20.6, 21, 300) == 0
    assert response.lead(st, T0 + 900, 21, 21, 300) == 0
    assert valve_pid.step({}, 21, 21.2, 45, 5, mature(), T0, anticipate_k=.25) == 0
    st["trend"] = [[T0 - 1200, 21.1], [T0, 21]]
    vp.plan(T0 + 30)
    assert "brake" not in vp.calculations[KEY]


def test_faster_adjustment_only_with_evidence_of_stagnation(tmp_path):
    eng, _, loop, vp = vhouse(tmp_path, temp=20)
    loop.rooms[KEY] = {"desired": 21}
    eng.rooms[KEY] = mature()
    for i in range(10):
        ts = T0 + i * 300
        learning.observe(eng, ts, SAMPLE, eng.snapshot()[1])
        vp.plan(ts)
    assert vp.calculations[KEY]["slow_min"] == 45
    assert vp.as_dict()["rooms"][KEY]["gain"] == 1.15
    assert not learning.anticipation(eng, eng.found.rooms[0], ts, 20.3, 21)[1]
    assert not learning.anticipation(eng, eng.found.rooms[0], ts, 20, 22)[1]


def test_remaining_heat_and_model_quality(tmp_path):
    eng, _, _, _ = vhouse(tmp_path)
    st = {"closing": [T0, 21], "tail": [.25, .2, .22]}
    assert response.remaining(st, T0) == .22
    assert response.remaining(st, T0 + 450) == .11
    assert response.remaining(st, T0 + 900) == 0
    eng.rooms[KEY] = RoomModel("Wz")
    assert learning.summary(eng, KEY, T0)["gain_pct"] is None
    eng.rooms[KEY] = mature()
    detail = learning.summary(eng, KEY, T0)
    assert detail["loss_pct"] is not None and detail["gain_pct"] is not None


def test_learning_details_and_escaped_device_names(tmp_path):
    from test_ui_v361 import script, source
    from test_ui_v43 import run_js
    extra = "\n".join(source(script(), n) for n in ("learningPanel", "curvePanel")) + "\n"
    body = """
    const forecast = [{minutes: 60, n: 50, forecast: 20.25, mae: .23, baseline: .24},
                      {minutes: 120, n: 25, forecast: null, mae: .4, baseline: .2}];
    const devices = [{name: "<Couch>", curve: {near: {hours: 2, mean: 38}}}];
    const learning = {forecast, devices, fast: true, heated: 2, tail_n: 1, sun: [true,false,false], gain_pct: 8};
    out([learningPanel({learning,check:{ok:true}}), curvePanel({active:2,bands:[{lower:-5,trim:2,hours:1}]})]);
    """
    room, curve = run_js(tmp_path, body, extra)
    assert all(t in room for t in ("2 von 48", "geringerer Fehler", "kein Vorteil", "38 %", "±8", "&lt;Couch"))
    assert "<Couch>" not in room and "NaN" not in room
    assert "2 K niedriger" in curve and "−2 K" in curve


def test_humidity_change_keeps_temperature_history_and_boiler_trial(tmp_path):
    eng, _, _, _ = vhouse(tmp_path)
    eng.rooms[KEY] = mature()
    room = eng.found.rooms[0]
    for i in range(7):
        learning.observe(eng, T0 + i * 300, SAMPLE, eng.snapshot()[1])
    eng.learning["curve"] = {"bands": {"0": {"trim": 1}}}
    eng.save()
    room.sensors = [{"kind": "humidity", "entity": "sensor.rh"}]
    room.since = T0 + 1810
    eng.on_state("sensor.rh", state("sensor.rh", 50, device_class="humidity"))
    eng.learning = learning.load(eng)
    learning.observe(eng, T0 + 2100, SAMPLE, eng.snapshot()[1])
    assert learning.summary(eng, KEY, T0 + 2100)["forecast"][0]["n"] == 2
    assert eng.learning["curve"]["bands"]["0"]["trim"] == 1
    room.temperature_mode = "max"
    eng.learning = learning.load(eng)
    learning.observe(eng, T0 + 2400, SAMPLE, eng.snapshot()[1])
    assert learning.summary(eng, KEY, T0 + 2400)["forecast"][0]["n"] == 0
    assert not eng.learning["curve"]
