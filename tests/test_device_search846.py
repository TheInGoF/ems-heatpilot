"""0.84.6: Raum bearbeiten – Thermostate, Fenster, Türen und Raumsensoren suchen (``static/geraetewahl.js``)."""

import pytest

from test_fixed_rooms78 import picker
from test_ui_v361 import script, source
from test_ui_v43 import run_js

SETUP = """
const SET = {layout: [{devices: [{climate:"climate.flur"}], sensors: [{kind:"temperature", entity:"sensor.schon_da"}]}]};
const temp = (id, name, area, state = "21.34") => ({id, name, area, state, unit:"°C", device_class:"temperature", sensor_kinds:["temperature","air_quality"]});
const ENT = [temp("sensor.kueche_t", "Küche Temperatur", "Küche"), temp("sensor.bad_t", "Bad Temperatur", "Bad", "unavailable"),
  temp("sensor.schon_da", "Schon da", "Bad"),
  {id:"sensor.template", name:"Mittelwert Küche", state:"20", sensor_kinds:["temperature","humidity","co2","air_quality"]},
  {id:"sensor.luft", name:"CO₂ Büro", state:"721", unit:"ppm", device_class:"carbon_dioxide", sensor_kinds:["co2","air_quality"]},
  {id:"binary_sensor.f", name:"<b>Fenster</b>", state:"off", device_class:"window", sensor_kinds:["window","door"]},
  {id:"climate.flur", name:"Flur"}, {id:"climate.kueche", name:"Shelly Küche", current_temperature:19.9},
  {id:"climate.anlage", name:"Anlage", ems:true}, {id:"climate.alt", name:"Alt"}];
ROOM_SEL = "0"; ROOM_HIDE = new Set(["climate.alt"]);
const ids = (kind, query = "") => pickHits(pickDevices(kind), kind, query).map((e) => e.id);
"""
NAMES = ("ROOM_SEL", "climateEntities", "isTemp", "SENSOR_LABELS", "sensorValue", "addDevice", "sibling")


@pytest.fixture
def ask(tmp_path):
    js = script()
    extra = picker() + "\n".join(source(js, name) for name in NAMES) + "\n"
    return lambda body: run_js(tmp_path, SETUP + body, extra=extra)


def test_without_input_only_fitting_free_devices(ask):
    found = ask("""out({t:ids("temperature"), c:ids("climate"), co2:ids("co2"), w:ids("window"), d:ids("door"), html:pickList("temperature","")});""")
    assert found["t"] == ["sensor.bad_t", "sensor.kueche_t"]  # ohne den Sensor, der schon im Raum ist
    assert found["c"] == ["climate.kueche"]                   # nicht zugeordnet, nicht die Anlage, nicht ausgeblendet
    assert found["co2"] == ["sensor.luft"] and found["w"] == ["binary_sensor.f"] and found["d"] == []
    assert "2 passend · die Suche findet 1 weitere" in found["html"]


def test_search_finds_words_in_area_name_and_entity(ask):
    words = ["küche", "KUECHE", "kuche", "temperatur küche", "sensor.kueche", "  bad  ", "gibt es nicht", "elwert"]
    found = ask(f"""out({words}.map((w) => ids("temperature", w)).concat([ids("co2", "co2 buro")]));""")
    both = ["sensor.kueche_t", "sensor.template"]
    assert found == [both, both, both, ["sensor.kueche_t"], ["sensor.kueche_t"], ["sensor.bad_t"], [], ["sensor.template"], ["sensor.luft"]]


def test_list_shows_value_and_adds_with_one_tap(ask):
    found = ask("""const roomChanged = () => {};
const t = pickList("temperature", "temp"), w = pickList("window", ""), c = pickList("climate", "shelly"), none = pickList("door", "xyz");
addDevice("co2", "sensor.luft");
out({t, w, c, none, sensors:SET.layout[0].sensors, left:ids("co2")});""")
    assert "21,3 °C" in found["t"] and "nicht erreichbar" in found["t"] and "Küche · sensor.kueche_t" in found["t"]
    assert """data-id="sensor.kueche_t" onclick="addDevice('temperature',this.dataset.id)\"""" in found["t"]
    assert "geschlossen" in found["w"] and "<b>Fenster" not in found["w"] and "19,9 °C" in found["c"]
    assert "0 Treffer" in found["none"]
    assert found["sensors"][-1] == {"kind": "co2", "entity": "sensor.luft"} and found["left"] == []


def test_long_list_is_cut(ask):
    html = ask("""for (let i = 0; i < 400; i++) ENT.push(temp("sensor.x" + i, "Fühler " + i, ""));
out(pickList("temperature", "fühler"));""")
    assert html.count('class="fr-hit"') == 60 and "400 Treffer" in html and "340 weitere" in html
