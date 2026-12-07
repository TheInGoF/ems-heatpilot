"""0.77: roter Block oben (Heizsperre, Störung …) und Kessel-Punkt – die Anzeige-Funktionen in Node mit Beispieldaten.

Der Block steht über allen Reitern (``#alerts``), mit Ursache, Abhilfe und – nur bei der Heizsperre – dem Knopf
„Heizen einschalten“. Nach dem Drücken wartet die Seite höchstens ``HEAT_ON_WAIT_MS`` auf den neuen Stand.
"""

from test_ui_v41 import js_run

OFF = {"key": "heat_off", "title": "Heizen ist abgeschaltet – kein Raum wird warm", "cause": "In EMS-ESP <an>",
       "fix": "„Heizen einschalten“ drücken", "action": "heat_on", "since": "2026-12-07T04:10:00+01:00"}
WATER = {"key": "water", "title": "Wassermangel", "cause": "0,1 bar", "fix": "Nachfüllen", "action": None, "since": None}


def run(tmp_path, body):
    return js_run(tmp_path, f"const A = {OFF!r}, W = {WATER!r};\n".replace("None", "null") + body)


def test_block_with_cause_fix_and_button(tmp_path):
    out = run(tmp_path, """
renderAlerts([A, W]);
const box = $("alerts");
out({ html: box.innerHTML, hidden: box.hidden, off: heatOffNow(), plain: alertHtml(W) });
""")
    html = out["html"]
    assert not out["hidden"] and out["off"] and html.count('class="alert"') == 2
    assert html.index("alert-heat_off") < html.index("alert-water")  # Reihenfolge wie vom Backend
    assert "Ursache:</span> In EMS-ESP &lt;an>" in html and "seit " in html  # Text maskiert
    assert html.count("Heizen einschalten</button>") == 1 and 'onclick="heatOn()"' in html
    assert "heat-on" not in out["plain"] and "seit" not in out["plain"]  # Wassermangel: kein Knopf


def test_after_the_button_waits_then_shows_again(tmp_path):
    out = run(tmp_path, """
HEAT_ON_TS = Date.now();
renderAlerts([A]);
const during = { html: $("alerts").innerHTML, off: heatOffNow() };
HEAT_ON_TS = Date.now() - HEAT_ON_WAIT_MS - 1;
renderAlerts();
const after = { html: $("alerts").innerHTML, off: heatOffNow() };
renderAlerts([]);
out({ during, after, empty: $("alerts").hidden });
""")
    assert "wird ausgeschaltet" in out["during"]["html"] and "alert-heat_off" not in out["during"]["html"]
    assert not out["during"]["off"]  # Kessel-Punkt in der Wartezeit nicht rot
    assert "alert-heat_off" in out["after"]["html"] and out["after"]["off"]  # noch an: wieder rot
    assert out["empty"]


def test_boiler_dot_red_while_heating_is_off(tmp_path):
    out = run(tmp_path, """
const b = { mode: "heatpilot", writing: true, warnings: [], hints: [] };
const before = boilerDot(b);
ALERTS = [A];
out({ before, off: boilerDot(b), aus: boilerDot({ ...b, mode: "aus" }) });
""")
    assert out["off"] == "dot-err" and out["before"] != "dot-err" and out["aus"] != "dot-err"
