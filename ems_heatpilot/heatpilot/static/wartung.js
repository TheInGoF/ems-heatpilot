// Übersicht → Wartung (0.80): Auffüllmodus, Druckverlauf mit Nachfüll-Liste und die Grenzen des Heizwassers.
// Eigene Datei, wird vor dem Skript in index.html geladen und nutzt dessen Bausteine erst beim Aufruf
// (getJSON, kpi, more, seg, statusLine, frame, scrub, showTip, pdfOpen, openSettings …).
let WT_DAYS = 90, WT_FILL = null, WT_TIMER = null, WT_TICK = null, WT_ERR = "";
const WT_RANGES = [["7", "7 Tage"], ["30", "30 Tage"], ["90", "90 Tage"], ["365", "1 Jahr"]];
const wtNum = (v, digits = 1) => Number(v).toLocaleString("de-DE", { minimumFractionDigits: digits, maximumFractionDigits: digits });  // 1,0 statt 1
const wtBar = (v, digits = 1) => v === null || v === undefined ? "–" : `${wtNum(v, digits)} bar`;
const wtDay = (ts, clock) => new Date(ts * 1000).toLocaleString("de-DE", clock
  ? { day: "2-digit", month: "2-digit", year: "2-digit", hour: "2-digit", minute: "2-digit" } : { day: "2-digit", month: "2-digit", year: "2-digit" });
const wtOpen = () => OV_PAGE === "wartung" && !$("view-overview").hidden;

async function loadWartung() {
  await Promise.all([loadFill(), loadPressure(), loadLimits()]);
}

// ------------------------------------------------------------------ Auffüllmodus
async function loadFill() {
  clearTimeout(WT_TIMER);
  try { drawFill(await getJSON("api/fill")); } catch (e) { $("wt-fill").innerHTML = `<h2>Auffüllmodus</h2><p class="msg-err">${esc(e.message || e)}</p>`; }
  if (wtOpen()) WT_TIMER = setTimeout(() => { if (wtOpen()) loadFill(); }, WT_FILL && WT_FILL.active ? 10000 : 30000);
}
function drawFill(j) {
  WT_FILL = { ...j, until: Date.now() + (j.left_s || 0) * 1000 };
  $("wt-fill").innerHTML = fillHtml(j);
  clearInterval(WT_TICK);
  if (j.active) WT_TICK = setInterval(fillTick, 1000);
}
// Restzeit im Sekundentakt; am Ende der Stand vom Server
function fillTick() {
  const el = $("wt-left"), s = Math.max(0, Math.round((WT_FILL.until - Date.now()) / 1000));
  if (el) el.textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  if (!s) { clearInterval(WT_TICK); if (wtOpen()) loadFill(); }
}
function fillHtml(j) {
  const err = WT_ERR ? `<p class="msg-err" role="alert">${esc(WT_ERR)}</p>` : "";
  if (!j.active) {
    const l = j.last;
    return `<h2>Auffüllmodus</h2>` + more(`Zum Nachfüllen: ${j.minutes} min lang alle Ventile auf 100 % und die Heizungspumpe an.`,
      "Das ersetzt „alle Räume auf 25 °C“. Der Vorlauf bleibt dabei niedrig (35 °C), weil warmes Wasser den Druck hebt und man sonst zu wenig nachfüllt. " +
      `Kalt bis etwa ${wtBar(j.goal)} füllen. Danach stellt HeatPilot Ventile und Kessel von selbst wieder zurück.`) +
      `<div class="wt-act"><button type="button" class="btn primary big" onclick="fillStart()">Auffüllmodus starten (${j.minutes} min)</button></div>${err}` +
      `<p class="muted">Druck jetzt ${wtBar(j.press)}` + (l ? ` · zuletzt am ${wtDay(l.ts, true)}: ${wtBar(l.from)} → ${wtBar(l.to)}` : "") + "</p>";
  }
  const open = j.valves.filter((v) => v.open).length, all = open === j.valves.length;
  const name = (v) => `<span class="wt-v${v.open ? " on" : ""}">${v.open ? "✓" : "…"} ${esc(v.name)} ${v.current === null ? "–" : fmt(v.current, 0) + " %"}</span>`;
  const late = j.valves.filter((v) => v.failed).map((v) => v.name);
  return `<h2>Auffüllmodus läuft</h2><div class="ov-kpis k3">` +
    kpi("Restzeit", '<span id="wt-left">–</span>', "") +
    kpi("Druck", j.press === null ? "–" : wtNum(j.press), "bar", `Start ${wtBar(j.press_start)} · Ziel ca. ${wtBar(j.goal)}`) +
    kpi("Pumpe", j.pump === null ? "–" : j.pump ? "läuft" : "steht", "", j.flow === null ? "" : `Vorlauf ${fmt(j.flow, 0)} °C`) + "</div>" +
    (j.note ? statusLine("warn", esc(j.note)) : "") +
    statusLine(all ? "ok" : late.length ? "err" : "warn", all ? "Alle Ventile offen – jetzt nachfüllen."
      : `${open} von ${j.valves.length} Ventilen offen – HeatPilot wiederholt den Befehl, bis jedes Ventil 100 % zeigt.` +
        (late.length ? ` Antwortet nicht: ${late.map(esc).join(", ")} (Batterie, Funk?).` : "")) +
    `<div class="wt-valves">${j.valves.map(name).join("")}</div>` +
    `<div class="wt-act"><button type="button" class="btn big" onclick="fillStop()">Beenden</button><button type="button" class="btn" onclick="fillStart()">Wieder ${j.minutes} min</button></div>${err}`;
}
async function fillPost(what) {
  document.querySelectorAll("#wt-fill button").forEach((b) => { b.disabled = true; });
  WT_ERR = "";
  try {
    drawFill(await getJSON(`api/fill/${what}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" }));
  } catch (e) { WT_ERR = String(e.message || e); }
  await loadFill();
  if (what === "stop") loadPressure();
}
const fillStart = () => fillPost("start");
const fillStop = () => fillPost("stop");
// Knopf an der Meldung „Zu wenig Wasser“ und am Druck in Live
function openFill() { openOverview("wartung", "wt-fill"); }

// ------------------------------------------------------------------ Druckverlauf
function pressRange(d) { WT_DAYS = +d; loadPressure(); }
async function loadPressure() {
  const box = $("wt-press");
  let j;
  try { j = await getJSON(`api/pressure?days=${WT_DAYS}`); } catch (e) { box.innerHTML = `<h2>Druckverlauf</h2><p class="msg-err">${esc(e.message || e)}</p>`; return; }
  if (j.starting) { box.innerHTML = '<h2>Druckverlauf</h2><p class="muted">HeatPilot startet noch …</p>'; return; }
  box.innerHTML = pressHtml(j);
  if (wtOpen()) pressChart($("wt-chart"), j);
}
function pressHtml(j) {
  const row = (r) => `<tr><td data-l="Nachgefüllt">${wtDay(r.ts, true)}</td><td data-l="Druck">${wtBar(r.from)} → ${wtBar(r.to)}</td>` +
    `<td data-l="Seit davor">${r.days === null ? "–" : `${fmt(r.days, 0)} Tage`}</td>` +
    `<td data-l="Verlust danach">${r.loss ? `${fmt(r.loss.per_day, 2)} bar/Tag` : "–"}</td></tr>`;
  return `<h2>Druckverlauf</h2><div class="ov-kpis">` +
    kpi("Druck jetzt", j.now === null ? "–" : wtNum(j.now), "bar", j.min === null ? "" : `${wtNum(j.min)}–${wtNum(j.max)} bar im Zeitraum`) +
    kpi("Nachgefüllt", String(j.count), "mal", `in ${j.days === 365 ? "1 Jahr" : j.days + " Tagen"}`) +
    kpi("Abstand", j.gap_days === null ? "–" : fmt(j.gap_days, 0), "Tage", "im Mittel") +
    kpi("Verlust", j.loss_per_day === null ? "–" : fmt(j.loss_per_day, 2), "bar/Tag", "tiefster Tagesdruck") + "</div>" +
    seg(WT_RANGES, String(j.days), "pressRange", 'aria-label="Zeitraum"') +
    `<div class="legend"><span><i style="background:var(--series-1)"></i>tiefster Druck je ${j.hourly ? "Stunde" : "Tag"}</span>` +
    `<span><i style="background:var(--series-1);opacity:.25"></i>bis höchster Druck</span><span><i class="lk" style="border-top-color:var(--series-2)"></i>nachgefüllt</span>` +
    `<span><i class="lk dash" style="border-top-color:var(--text-muted)"></i>nachfüllen unter ${wtBar(j.low)}</span></div>` +
    `<div id="wt-chart"></div>` +
    (j.refills.length ? `<table class="tbl stack" id="wt-refills"><tr><th>Nachgefüllt</th><th>Druck</th><th>Seit davor</th><th>Verlust danach</th></tr>${j.refills.map(row).join("")}</table>`
      : '<p class="muted">In diesem Zeitraum keine Nachfüllung erkannt.</p>') +
    (j.facts.length ? `<h3 class="st-h">Beobachtungen</h3><ul class="wt-facts">${j.facts.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>` : "") +
    `<div class="wt-act"><button type="button" class="btn primary" onclick="pressPdf(true)">Für den Heizungsbauer (PDF)</button>` +
    `<button type="button" class="btn" onclick="pressPdf(false)">Herunterladen</button></div><p class="muted" id="wt-pdf-msg"></p>`;
}
function pressPdf(inline) {
  const file = `${fileDay()}_druckverlauf.pdf`;
  pdfOpen(`api/pressure/${file}?days=${WT_DAYS}`, file, $("wt-pdf-msg"), inline);
}
// Fläche vom tiefsten zum höchsten Druck, Linie = tiefster Druck, senkrechte Striche = Nachfüllungen, gestrichelt = Mindestdruck
function pressChart(box, j) {
  const p = j.points;
  if (p.length < 2) return empty(box, "Noch zu wenige Druckwerte in diesem Zeitraum.");
  const f = frame(box, p.map((x) => x[0]), p.map((x) => x[2]), { yMin: 0, yMax: 2, xTicks: dateTicks, height: 220, label: "Anlagendruck: tiefster und höchster Wert, mit Nachfüllungen" });
  const pt = (x, i) => `${f.sx(x[0])},${f.sy(x[i])}`;
  el("path", { d: `M${p.map((x) => pt(x, 2)).join("L")}L${[...p].reverse().map((x) => pt(x, 1)).join("L")}Z`, fill: "var(--series-1)", "fill-opacity": .18 }, f.svg);
  el("line", { x1: f.m.l, x2: f.W - f.m.r, y1: f.sy(j.low), y2: f.sy(j.low), stroke: "var(--text-muted)", "stroke-width": 1, "stroke-dasharray": "4 4" }, f.svg);
  const inside = j.refills.filter((r) => r.ts >= f.x0 - 43200 && r.ts <= f.x1 + 86400);
  const rx = (r) => f.sx(Math.min(Math.max(r.ts, f.x0), f.x1));
  for (const r of inside) el("line", { x1: rx(r), x2: rx(r), y1: f.m.t, y2: f.H - f.m.b, stroke: "var(--series-2)", "stroke-width": 2 }, f.svg);
  el("path", { d: `M${p.map((x) => pt(x, 1)).join("L")}`, fill: "none", stroke: "var(--series-1)", "stroke-width": 2, "stroke-linejoin": "round" }, f.svg);
  const cross = el("line", { y1: f.m.t, y2: f.H - f.m.b, stroke: "var(--text-muted)", "stroke-width": 1, visibility: "hidden" }, f.svg);
  const hit = el("rect", { x: f.m.l, y: f.m.t, width: f.W - f.m.l - f.m.r, height: f.H - f.m.t - f.m.b, fill: "transparent" }, f.svg);
  scrub(f.svg, hit, (e, rel) => {
    const x = rel * f.W, best = p.reduce((a, b) => Math.abs(f.sx(b[0]) - x) < Math.abs(f.sx(a[0]) - x) ? b : a);
    const near = inside.filter((r) => Math.abs(rx(r) - x) < 8);
    cross.setAttribute("x1", f.sx(best[0])); cross.setAttribute("x2", f.sx(best[0])); cross.setAttribute("visibility", "visible");
    showTip(e, `${wtDay(best[0], j.hourly)}<br><b>${wtNum(best[1])}–${wtNum(best[2])} bar</b>` + (best[3] ? `<br>Vorlauf bis ${fmt(best[3], 0)} °C` : "") +
      near.map((r) => `<br>nachgefüllt ${wtDay(r.ts, true)}: ${wtBar(r.from)} → ${wtBar(r.to)}`).join(""), () => cross.setAttribute("visibility", "hidden"));
  });
}

// ------------------------------------------------------------------ Grenzen des Heizwassers
async function loadLimits() {
  try { $("wt-limit").innerHTML = `<h2>Heizwasser begrenzen</h2>${limitHtml((await getJSON("api/boiler")).boiler)}` +
    `<div class="wt-act"><button type="button" class="btn" onclick="openSettings('kessel', 'f-max_flow_temp')">Grenzen einstellen</button></div>`; }
  catch (e) { $("wt-limit").innerHTML = `<h2>Heizwasser begrenzen</h2><p class="msg-err">${esc(e.message || e)}</p>`; }
}
// Stand der Grenzen – hier und in den Einstellungen → Kessel (boiler_limits.as_dict)
function limitHtml(b) {
  const l = b && b.limits;
  if (!l) return '<p class="muted">Stand noch nicht verfügbar.</p>';
  const line = (what, name, unit) => {
    const v = l.values[what];
    if (v.current === null) return statusLine("off", `${name}: vom Kessel nicht gemeldet`);
    const now = `${name}: ${fmt(v.current, 0)} ${unit}`;
    if (v.want === null) return statusLine("off", `${now} (Wert des Kessels, nicht begrenzt)`);
    if (v.current > v.want && v.fixed && what === "hyst") return statusLine("warn", `${now} – gibt der Kessel selbst vor, HeatPilot kann sie nicht senken`);
    if (v.current > v.want && v.fixed) return statusLine("off", `${now} – gibt der Kessel selbst vor, HeatPilot ändert sie nicht`) +
      more(`HeatPilot fordert trotzdem höchstens ${v.want} °C an.`, "Diesen Wert gibt meist der Drehregler am Kessel vor („Auto“ = 90 °C). HeatPilot und EMS-ESP können ihn nicht ändern. Er ist die Rückfallebene: Fällt HeatPilot oder EMS-ESP aus, heizt der Kessel höchstens so heiß. Nach dem Verstellen prüfen, ob die gewählte Vorlauftemperatur in EMS-ESP HeatPilot weiter folgt.");
    if (v.current > v.want) return statusLine("warn", `${now} – soll höchstens ${v.want} ${unit}` + (l.blocked ? `, gesperrt: ${esc(l.blocked)}` : v.tries > 1 ? `, ${v.tries}. Versuch` : ", wird gesetzt"));
    return statusLine("ok", `${now} – höchstens ${v.want} ${unit}`);
  };
  return (l.top === null ? "" : `<p>Beim Heizen höchstens <b>${l.flow_max} + ${fmt(l.hyst, 0)} = ${l.top} °C</b>.</p>`) +
    line("top", "Heiztemperatur am Kessel", "°C") + line("hyst", "Ausschaltdifferenz", "K") +
    more("Beim Laden des Warmwassers wird das Wasser im Kessel heißer.", "Den Speicher lädt der Kessel mit seinem eigenen Soll (Warmwasser-Soll + Zuschlag). Dieses Wasser läuft nicht durch die Heizkörper; diese Grenze gilt dafür nicht.");
}
