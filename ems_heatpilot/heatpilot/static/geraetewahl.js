// Einstellungen → Räume → Raum: Thermostate, Fenster, Türen und Raumsensoren suchen und hinzufügen (0.84.6).
// Eigene Datei, wird vor dem Skript in index.html geladen und nutzt dessen Bausteine erst beim Aufruf
// (ENT, SET, ROOM_SEL, climateEntities, sensorValue, isTemp, addDevice …).
const PICK_MAX = 60;  // so viele Treffer zeigt die Liste höchstens
const pickFold = (s) => String(s ?? "").toLowerCase().replace(/ß/g, "ss").normalize("NFKD").replace(/[\u0300-\u036f]/g, "");
const pickPlain = (s) => s.replace(/([aou])e/g, "$1");  // „kueche“ in der Entität, „Küche“ im Namen

// Passt die Geräteklasse oder Einheit? Alles andere (z. B. HA-Templates ohne Einheit) findet nur die Suche.
function pickFits(kind, e) {
  if (kind === "climate") return true;
  return { temperature: isTemp(e), humidity: e.device_class === "humidity" || e.unit === "%",
    window: ["window", "opening"].includes(e.device_class), door: ["door", "garage_door", "opening"].includes(e.device_class),
    co2: e.device_class === "carbon_dioxide" || e.unit === "ppm",
    air_quality: ["aqi", "pm25", "pm10", "volatile_organic_compounds"].includes(e.device_class) }[kind];
}
// Freie Geräte einer Art, passende zuerst
function pickDevices(kind) {
  const assigned = new Set(SET.layout.flatMap((r) => r.devices.map((d) => d.climate)));
  const sensors = new Set(SET.layout[ROOM_SEL].sensors.map((s) => s.entity));
  if (kind === "climate") return climateEntities().filter((e) => !assigned.has(e.id) && !e.ems && !e.ac && (ROOM_SHOW_HIDDEN || !ROOM_HIDE.has(e.id)));
  return ENT.filter((e) => !sensors.has(e.id) && e.sensor_kinds?.includes(kind))
    .sort((a, b) => Number(pickFits(kind, b)) - Number(pickFits(kind, a)) || a.name.localeCompare(b.name, "de"));
}
// Alle Wörter müssen in Bereich, Name oder Entität vorkommen, egal in welcher Reihenfolge
function pickHits(devices, kind, query) {
  const words = pickFold(query).split(/\s+/).filter(Boolean);
  if (!words.length) return devices.filter((e) => pickFits(kind, e));
  return devices.filter((e) => {
    const text = pickFold([e.area, e.name, e.id].filter(Boolean).join(" ")), plain = pickPlain(text);
    return words.every((w) => text.includes(w) || plain.includes(pickPlain(w)));
  });
}
function pickValue(kind, e) {
  if (e.stale) return "veraltet";
  const v = kind === "climate" ? e.current_temperature : e.state;
  return sensorValue(kind, v != null && v !== "" && !isNaN(v) ? fmt(Number(v)) : v, kind === "climate" ? "°C" : e.unit);
}
function pickList(kind, query) {
  const devices = pickDevices(kind), hits = pickHits(devices, kind, query), asked = !!query.trim(), more = devices.length - hits.length;
  const count = asked ? `${hits.length} Treffer` : `${hits.length} passend${more ? ` · die Suche findet ${more} weitere` : ""}`;
  return `<div class="fr-pick-head"><span role="status">${devices.length ? count : "Keine freien Geräte"}</span>` +
    `<button type="button" class="lnk" onclick="pickClose()">Schließen</button></div>` +
    hits.slice(0, PICK_MAX).map((e) => {
      const name = e.name || e.id;
      return `<button type="button" class="fr-hit" data-id="${esc(e.id)}" onclick="addDevice('${kind}',this.dataset.id)">` +
        `<span>${esc(name)}<small>${esc([e.area, name === e.id ? "" : e.id].filter(Boolean).join(" · "))}</small></span><b>${esc(pickValue(kind, e))}</b></button>`;
    }).join("") + (hits.length > PICK_MAX ? `<p class="fr-note">${hits.length - PICK_MAX} weitere. Gib mehr ein, um die Liste zu kürzen.</p>` : "");
}

const PICK_NAMES = { climate: "Thermostat", window: "Fensterkontakt", door: "Türkontakt" };
const pickField = (kind) => `<input type="search" class="fr-search" data-kind="${kind}" aria-label="${PICK_NAMES[kind] || "Sensor"} suchen und hinzufügen" ` +
  `placeholder="${PICK_NAMES[kind] || "Sensor"} suchen …" autocomplete="off" onfocus="pickOpen(this)" oninput="pickDraw(this)">`;
// Zeile mit Suchfeld; „before“ steht davor (Beschriftung bzw. Sensortyp), die Trefferliste öffnet sich darunter
const pickRow = (kind, before = "") =>
  `<div class="fr-pick" onkeydown="pickKey(event)"><div class="fr-line">${before}${pickField(kind)}</div><div class="fr-hits" hidden></div></div>`;

const pickBox = (el) => el.closest(".fr-pick");
function pickClose() {
  for (const el of document.querySelectorAll(".fr-hits")) { el.hidden = true; el.innerHTML = ""; }
}
function pickDraw(input) {
  const list = pickBox(input).querySelector(".fr-hits");
  list.innerHTML = pickList(input.dataset.kind, input.value); list.hidden = false; list.scrollTop = 0;
}
function pickOpen(input) {
  if (!pickBox(input).querySelector(".fr-hits").hidden) return;
  pickClose(); pickDraw(input);
  // Am Handy nach oben rücken, sonst liegt die Liste unter der Tastatur
  pickBox(input).scrollIntoView({ block: matchMedia("(pointer: coarse)").matches ? "start" : "nearest" });
}
// Sensortyp gewechselt: Liste schließen und mit leerer Suche neu anfangen
function pickKind(select) {
  const input = pickBox(select).querySelector(".fr-search");
  input.dataset.kind = select.value; input.value = ""; pickClose();
}
function pickKey(event) {
  const box = event.currentTarget, items = [box.querySelector(".fr-search"), ...box.querySelectorAll(".fr-hit")];
  const at = items.indexOf(event.target), step = { ArrowDown: 1, ArrowUp: -1 }[event.key];
  if (event.key === "Escape") { items[0].focus(); pickClose(); }
  else if (step && at >= 0) { event.preventDefault(); items[at + step]?.focus(); }
}
