// Übersicht → Warmwasser, Karte „Desinfektion“ (0.85): Knopf „Jetzt desinfizieren“, laufender Stand und Spülphase
// (api/disinfect). Der nächste Termin steht in der Kachel darüber. Wird vor dem Skript in index.html geladen und nutzt
// dessen Bausteine erst beim Aufruf (getJSON, kpi, more, statusLine, clock, degC, openOverview …).
let DN = null, DN_TIMER = null, DN_ERR = "";
const dnOpen = () => OV_PAGE === "warmwasser" && !$("view-overview").hidden;

async function loadDisinfect() {
  clearTimeout(DN_TIMER);
  try { drawDisinfect(await getJSON("api/disinfect")); } catch (e) { $("dhw-dis").innerHTML = `<h2>Desinfektion</h2><p class="msg-err">${esc(e.message || e)}</p>`; }
  if (dnOpen()) DN_TIMER = setTimeout(() => { if (dnOpen()) loadDisinfect(); }, DN && DN.state !== "idle" ? 10000 : 30000);
}
function drawDisinfect(j) { DN = j; $("dhw-dis").innerHTML = disinfectNowHtml(j); }

function disinfectNowHtml(j) {
  const err = DN_ERR ? `<p class="msg-err" role="alert">${esc(DN_ERR)}</p>` : "", peak = `bis etwa ${degC(j.peak)}`;
  const tank = (note) => kpi("Speicher", j.tank === null ? "–" : fmt(j.tank, 0), "°C", note);
  if (j.state === "running") {
    return `<h2>Desinfektion läuft</h2><div class="ov-kpis">${tank(j.goal === null ? "" : `fertig ab ${degC(j.goal)}`)}` +
      `${kpi("Beginn", j.since ? clock(j.since) : "–", "Uhr", "dauert 35 bis 50 min")}</div>` +
      statusLine("warn", `Jetzt nicht duschen oder baden – das Wasser wird ${peak} heiß.`) +
      `<p class="muted">Die Räume bekommen so lange keine Wärme. Der Kessel beendet sie selbst, abbrechen geht nicht.</p>${err}`;
  }
  if (j.state === "flush") {
    return `<h2>Jetzt die Leitungen spülen</h2><div class="ov-kpis">${tank("unter 60 °C heizt der Kessel einmal nach")}` +
      `${kpi("Spülen bis", j.until ? clock(j.until) : "–", "Uhr")}</div>` +
      statusLine("warn", `Jede Zapfstelle 3 bis 5 min ganz auf heiß laufen lassen. Vorsicht, das Wasser ist ${peak} heiß.`) + err;
  }
  const l = j.last, hot = j.state === "hot" ? statusLine("ok", "Der Speicher ist heiß. Die Spülphase beginnt, sobald jemand da und wach ist.") : "";
  return `<h2>Desinfektion</h2>${hot}` + more(`Erhitzt den Speicher sofort auf ${degC(j.temp)}, danach spülst du die Leitungen.`,
    `Zum Beispiel, wenn zum Termin niemand da ist. Dauert 35 bis 50 min, so lange bekommen die Räume keine Wärme. Danach hast du 3 Stunden zum Spülen: ` +
    `jede Zapfstelle 3 bis 5 min ganz auf heiß. Ein Termin in den nächsten 3 Tagen entfällt, wenn sie gelingt.`) +
    `<div class="wt-act"><button type="button" class="btn primary big" onclick="disinfectNow()"${j.why ? " disabled" : ""}>Jetzt desinfizieren</button></div>` +
    (j.why ? statusLine("off", `Geht gerade nicht: ${esc(j.why)}`) : "") + err +
    `<p class="muted">Speicher jetzt ${degC(j.tank)}` + (l ? ` · zuletzt ${esc(l.label)}: ${esc(l.result)}${l.ok === false && l.text ? ` – ${esc(l.text)}` : ""}` : "") + "</p>";
}
const disinfectAsk = (j) => `Jetzt desinfizieren?\n\nDas Wasser wird bis etwa ${degC(j.peak)} heiß – Verbrühungsgefahr. Sag allen im Haus Bescheid.\n\n` +
  `Die Räume bekommen 35 bis 50 min keine Wärme${j.cold ? " – sie sind gerade noch zu kalt" : ""}. Abbrechen geht nicht.` +
  (j.drops ? `\n\nDer Termin ${j.drops} entfällt danach.` : "");
async function disinfectNow() {
  if (!DN || !confirm(disinfectAsk(DN))) return;
  document.querySelectorAll("#dhw-dis button").forEach((b) => { b.disabled = true; });
  DN_ERR = "";
  try { await getJSON("api/disinfect/start", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" }); } catch (e) { DN_ERR = String(e.message || e); }
  await loadDisinfect();
}
// Weg von Einstellungen → Kessel hierher
function openDisinfect() { openOverview("warmwasser", "dhw-dis"); }
