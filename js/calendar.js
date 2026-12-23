"use strict";

const panels = [...document.querySelectorAll("[data-calendar-month]")];
const monthButtons = [...document.querySelectorAll("[data-calendar-select]")];
const menuButton = document.querySelector(".menu-button");
const mobileNav = document.querySelector("#mobile-nav");
const ID_PATTERN = /^[a-z0-9][a-z0-9_-]{0,79}$/i;
const STRICT_EXPLICIT_TOPICS = new Set([
  "fasching", "ostern", "muttertag", "sankt-martin", "advent", "nikolaus", "weihnachten"
]);
const MONTH_NAMES = [
  "", "Januar", "Februar", "März", "April", "Mai", "Juni",
  "Juli", "August", "September", "Oktober", "November", "Dezember"
];
const PREVIEW_LIMIT = 6;
const REPEATED_TOPICS = new Set(["winter", "fruehling", "sommer", "herbst", "meerestiere"]);
const FESTIVE_TOPICS = new Set(["weihnachten", "advent", "nikolaus"]);
const FESTIVE_TITLE_PATTERN = /weihnacht|tannenbaum|lebkuchen|rentier|glocke|nikolaus|advent/;
const SEASONS = [
  { months: [12, 1, 2], name: "Winter", topic: "winter" },
  { months: [3, 4, 5], name: "Frühling", topic: "fruehling" },
  { months: [6, 7, 8], name: "Sommer", topic: "sommer" },
  { months: [9, 10, 11], name: "Herbst", topic: "herbst" }
];

function reducedMotion() {
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function berlinYearMonth(instant = new Date()) {
  const parts = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Europe/Berlin", year: "numeric", month: "numeric"
  }).formatToParts(instant);
  return {
    year: Number(parts.find((part) => part.type === "year").value),
    month: Number(parts.find((part) => part.type === "month").value)
  };
}

function berlinToday(instant = new Date()) {
  const parts = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Europe/Berlin", year: "numeric", month: "numeric", day: "numeric"
  }).formatToParts(instant);
  const value = (type) => Number(parts.find((part) => part.type === type).value);
  return { year: value("year"), month: value("month"), day: value("day") };
}

function easterUtc(year) {
  const a = year % 19, b = Math.floor(year / 100), c = year % 100;
  const d = Math.floor(b / 4), e = b % 4, f = Math.floor((b + 8) / 25);
  const g = Math.floor((b - f + 1) / 3);
  const h = (19 * a + b - d - g + 15) % 30;
  const i = Math.floor(c / 4), k = c % 4;
  const l = (32 + 2 * e + 2 * i - h - k) % 7;
  const m = Math.floor((a + 11 * h + 22 * l) / 451);
  const month = Math.floor((h + l - 7 * m + 114) / 31);
  const day = (h + l - 7 * m + 114) % 31 + 1;
  return new Date(Date.UTC(year, month - 1, day));
}

function movableMonth(year, daysBeforeEaster) {
  const date = easterUtc(year);
  date.setUTCDate(date.getUTCDate() - daysBeforeEaster);
  return date.getUTCMonth() + 1;
}

function utcMidnight(year, month, day) {
  return new Date(Date.UTC(year, month - 1, day));
}

function addUtcDays(date, days) {
  const next = new Date(date);
  next.setUTCDate(next.getUTCDate() + days);
  return next;
}

function nthSundayOfMonth(year, month, n) {
  const first = utcMidnight(year, month, 1);
  const offset = (7 - first.getUTCDay()) % 7;
  return addUtcDays(first, offset + (n - 1) * 7);
}

function firstAdvent(year) {
  const start = utcMidnight(year, 11, 27);
  return addUtcDays(start, (7 - start.getUTCDay()) % 7);
}

const ADVENT_NAMES = ["1. Advent", "2. Advent", "3. Advent", "4. Advent"];

function occasionsForYear(year) {
  const easter = easterUtc(year);
  const advent = firstAdvent(year);
  const list = [
    { name: "Neujahr", topic: "winter", date: utcMidnight(year, 1, 1) },
    { name: "Valentinstag", topic: "blumen", date: utcMidnight(year, 2, 14) },
    { name: "Rosenmontag", topic: "fasching", date: addUtcDays(easter, -48) },
    { name: "Karfreitag", topic: "ostern", date: addUtcDays(easter, -2) },
    { name: "Ostern", topic: "ostern", date: easter },
    { name: "Ostermontag", topic: "ostern", date: addUtcDays(easter, 1) },
    { name: "Muttertag", topic: "muttertag", date: nthSundayOfMonth(year, 5, 2) },
    { name: "Christi Himmelfahrt", topic: "fruehling", date: addUtcDays(easter, 39) },
    { name: "Pfingsten", topic: "fruehling", date: addUtcDays(easter, 49) },
    { name: "Kindertag", topic: "sommer", date: utcMidnight(year, 6, 1) },
    { name: "Erntedankfest", topic: "herbst", date: nthSundayOfMonth(year, 10, 1) },
    { name: "Halloween", topic: "halloween", date: utcMidnight(year, 10, 31) },
    { name: "St. Martin", topic: "sankt-martin", date: utcMidnight(year, 11, 11) },
    { name: "Nikolaus", topic: "nikolaus", date: utcMidnight(year, 12, 6) },
    { name: "Weihnachten", topic: "weihnachten", date: utcMidnight(year, 12, 24) },
    { name: "Silvester", topic: "winter", date: utcMidnight(year, 12, 31) }
  ];
  for (let i = 0; i < 4; i += 1) {
    list.push({ name: ADVENT_NAMES[i], topic: "advent", date: addUtcDays(advent, i * 7) });
  }
  return list;
}

function relativeLabel(diffDays) {
  if (diffDays === 0) return "heute";
  if (diffDays === 1) return "morgen";
  return "in " + diffDays + " Tagen";
}

function renderNow() {
  const list = document.querySelector("[data-calendar-now-events]");
  if (!list) return;
  const now = berlinToday();
  const todayUtc = utcMidnight(now.year, now.month, now.day);
  const season = SEASONS.find((item) => item.months.includes(now.month));
  const seasonLink = document.querySelector("[data-calendar-now-season]");
  if (seasonLink && season) {
    seasonLink.textContent = season.name;
    seasonLink.href = "index.html?topic=" + encodeURIComponent(season.topic) + "#neu";
  }
  const locale = document.documentElement.lang === "en" ? "en-GB" : "de-DE";
  const format = new Intl.DateTimeFormat(locale, { day: "numeric", month: "long", timeZone: "UTC" });
  const upcoming = [...occasionsForYear(now.year), ...occasionsForYear(now.year + 1)]
    .map((item) => ({ ...item, diff: Math.round((item.date - todayUtc) / 86400000) }))
    .filter((item) => item.diff >= 0)
    .sort((a, b) => a.diff - b.diff)
    .slice(0, 3);
  list.replaceChildren(...upcoming.map((item) => {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "calendar-now-card";
    const name = document.createElement("span");
    name.className = "calendar-now-name";
    name.textContent = item.name;
    const date = document.createElement("span");
    date.className = "calendar-now-date";
    date.textContent = format.format(item.date);
    const rel = document.createElement("span");
    rel.className = "calendar-now-rel";
    rel.textContent = relativeLabel(item.diff);
    card.append(name, date, rel);
    card.addEventListener("click", () => {
      selectMonth(item.date.getUTCMonth() + 1);
      document.querySelector(".calendar-browser")
        ?.scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth", block: "start" });
    });
    return card;
  }));
}

function createTopicSection(title, topic) {
  const row = document.createElement("article");
  row.className = "calendar-topic";
  row.dataset.calendarTopic = topic;

  const heading = document.createElement("div");
  heading.className = "calendar-topic-heading";

  const icon = document.createElement("span");
  icon.className = "calendar-topic-icon";
  icon.dataset.calendarIcon = "";
  icon.setAttribute("aria-hidden", "true");

  const copy = document.createElement("div");
  const name = document.createElement("h3");
  name.textContent = title;
  const count = document.createElement("p");
  count.dataset.calendarCount = "";
  count.textContent = "Malvorlagen werden geladen …";
  copy.append(name, count);

  const all = document.createElement("a");
  all.className = "outline-link";
  all.dataset.calendarAll = "";
  all.hidden = true;
  all.href = "index.html?topic=" + encodeURIComponent(topic) + "#neu";
  all.append(document.createTextNode("Alle " + title + "-Ausmalbilder "), document.createTextNode("→"));

  const results = document.createElement("div");
  results.className = "calendar-preview-strip";
  results.dataset.calendarResults = "";
  results.setAttribute("aria-label", title + " Malvorlagen");

  const empty = document.createElement("p");
  empty.className = "calendar-topic-empty";
  empty.dataset.calendarEmpty = "";
  empty.hidden = true;
  empty.textContent = "Noch keine passenden Malvorlagen veröffentlicht.";

  heading.append(icon, copy, all);
  row.append(heading, results, createRepeatNote(row, title), empty);
  return row;
}

function createRepeatNote(row, knownTitle) {
  const topic = row.dataset.calendarTopic;
  const title = knownTitle || row.querySelector("h3")?.textContent || topic;
  const note = document.createElement("p");
  note.className = "calendar-topic-note";
  note.dataset.calendarRepeatNote = "";
  note.hidden = true;
  const link = document.createElement("a");
  link.href = "index.html?topic=" + encodeURIComponent(topic) + "#neu";
  link.append(document.createTextNode("Alle " + title + "-Ausmalbilder "), document.createTextNode("→"));
  note.append(
    document.createTextNode("Diese Motive findest du schon beim ersten Monat dieser Jahreszeit."),
    document.createTextNode(" "),
    link
  );
  return note;
}

function ensureRepeatNotes() {
  document.querySelectorAll("[data-calendar-topic]").forEach((row) => {
    if (row.querySelector("[data-calendar-repeat-note]")) return;
    const results = row.querySelector("[data-calendar-results]");
    if (results) results.after(createRepeatNote(row));
  });
}

function addMovableTheme(month, title, topic) {
  const panel = panels.find((item) => Number(item.dataset.calendarMonth) === month);
  if (!panel || panel.querySelector('[data-calendar-topic="' + topic + '"]')) return;
  panel.querySelector(".calendar-topic-list")?.append(createTopicSection(title, topic));
}

function markRepeatedTopics() {
  const seen = new Set();
  panels.forEach((panel) => {
    panel.querySelectorAll("[data-calendar-topic]").forEach((row) => {
      const topic = row.dataset.calendarTopic;
      if (!REPEATED_TOPICS.has(topic)) return;
      if (seen.has(topic)) row.classList.add("is-repeat");
      else seen.add(topic);
    });
  });
}

function normalize(text) {
  return String(text || "").toLocaleLowerCase("de-DE").normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "").replaceAll("ß", "ss").trim();
}

function entryIsUsable(entry) {
  return Boolean(entry && ID_PATTERN.test(String(entry.id || "")) &&
    typeof entry.title === "string" && entry.title.trim() && entry.thumb);
}

function legacyTopicMatch(entry, topic, registryTopic) {
  if (STRICT_EXPLICIT_TOPICS.has(topic) || !Array.isArray(registryTopic?.legacy_terms)) return false;
  const haystack = normalize(String(entry.title || "") + " " + String(entry.character || ""));
  return registryTopic.legacy_terms
    .filter((term) => typeof term === "string")
    .map(normalize)
    .filter(Boolean)
    .some((term) => haystack.includes(term));
}

function matchingEntries(entries, topic, registryTopic) {
  return entries.filter((entry) => {
    if (!entryIsUsable(entry)) return false;
    if (Array.isArray(entry.topics)) return entry.topics.includes(topic);
    return legacyTopicMatch(entry, topic, registryTopic);
  });
}

function uniquePreviews(entries) {
  const seenIds = new Set();
  const seenMotifs = new Set();
  return entries.filter((entry) => {
    const id = String(entry.id || "");
    const motif = normalize(entry.title) + "|" + String(entry.thumb || "");
    if (seenIds.has(id) || seenMotifs.has(motif)) return false;
    seenIds.add(id);
    seenMotifs.add(motif);
    return true;
  });
}

function isFestiveEntry(entry) {
  if (Array.isArray(entry.topics) && entry.topics.some((topic) => FESTIVE_TOPICS.has(topic))) {
    return true;
  }
  const text = normalize(entry.title) + " " + normalize(entry.character);
  return FESTIVE_TITLE_PATTERN.test(text);
}

function orderPreviews(matches, topic, month) {
  const unique = uniquePreviews(matches);
  if (topic !== "winter" || (month !== 1 && month !== 2)) return unique;
  const plain = unique.filter((entry) => !isFestiveEntry(entry));
  const festive = unique.filter((entry) => isFestiveEntry(entry));
  return [...plain, ...festive];
}

function createPreviewCard(entry) {
  const card = document.createElement("article");
  card.className = "calendar-preview-card";

  const imageLink = document.createElement("a");
  imageLink.className = "calendar-preview-image";
  imageLink.href = "detail.html?id=" + encodeURIComponent(String(entry.id));
  imageLink.setAttribute("aria-label", entry.title + " ansehen");

  const image = document.createElement("img");
  image.src = entry.thumb;
  image.alt = entry.title;
  image.loading = "lazy";
  image.decoding = "async";
  imageLink.append(image);

  const titleLink = document.createElement("a");
  titleLink.className = "calendar-preview-title";
  titleLink.href = imageLink.href;
  titleLink.textContent = entry.title;

  card.append(imageLink, titleLink);
  return card;
}

function renderTopic(row, entries, topics) {
  const topic = row.dataset.calendarTopic;
  const registryTopic = topics.get(topic);
  const allMatches = matchingEntries(entries, topic, registryTopic);
  const month = Number(row.closest("[data-calendar-month]")?.dataset.calendarMonth || 0);
  const matches = orderPreviews(allMatches, topic, month);
  const count = row.querySelector("[data-calendar-count]");
  const results = row.querySelector("[data-calendar-results]");
  const empty = row.querySelector("[data-calendar-empty]");
  const note = row.querySelector("[data-calendar-repeat-note]");
  const all = row.querySelector("[data-calendar-all]");
  const icon = row.querySelector("[data-calendar-icon]");

  if (icon) icon.textContent = registryTopic?.icon || "✦";
  if (count) count.textContent = allMatches.length + (allMatches.length === 1 ? " Malvorlage" : " Malvorlagen");
  if (results) {
    if (row.classList.contains("is-repeat")) results.replaceChildren();
    else results.replaceChildren(...matches.slice(0, PREVIEW_LIMIT).map(createPreviewCard));
  }
  if (note) note.hidden = !(row.classList.contains("is-repeat") && allMatches.length > 0);
  if (empty) empty.hidden = allMatches.length !== 0;
  if (all) all.hidden = allMatches.length === 0;
  row.classList.remove("is-unavailable");
}

function renderUnavailable(row) {
  const count = row.querySelector("[data-calendar-count]");
  const results = row.querySelector("[data-calendar-results]");
  const empty = row.querySelector("[data-calendar-empty]");
  const note = row.querySelector("[data-calendar-repeat-note]");
  const all = row.querySelector("[data-calendar-all]");
  if (count) count.textContent = "Katalog gerade nicht verfügbar.";
  if (results) results.replaceChildren();
  if (empty) empty.hidden = true;
  if (note) note.hidden = true;
  if (all) all.hidden = true;
  row.classList.add("is-unavailable");
}

let catalogState = null;
let selectedMonth = null;
const renderedMonths = new Set();

function renderMonth(month) {
  if (!catalogState || renderedMonths.has(month)) return;
  const panel = panels.find((item) => Number(item.dataset.calendarMonth) === month);
  if (!panel) return;
  renderedMonths.add(month);
  panel.querySelectorAll("[data-calendar-topic]").forEach((row) => {
    if (catalogState.failed) renderUnavailable(row);
    else renderTopic(row, catalogState.entries, catalogState.topics);
  });
}

async function populateCalendar() {
  try {
    const [catalogResponse, topicsResponse] = await Promise.all([
      fetch("catalog.json", { cache: "no-store" }),
      fetch("/topics.json", { cache: "no-store" }).catch(() => null)
    ]);
    if (!catalogResponse.ok) throw new Error("catalog unavailable");
    const entries = await catalogResponse.json();
    if (!Array.isArray(entries)) throw new Error("invalid catalog");

    let topics = new Map();
    if (topicsResponse?.ok) {
      const registry = await topicsResponse.json().catch(() => null);
      try {
        await import("/js/topic-registry.js");
        if (!globalThis.AusmalTopicRegistry) throw new Error("topic registry parser unavailable");
        topics = globalThis.AusmalTopicRegistry.toMap(registry);
      } catch {
        topics = new Map();
      }
    }

    catalogState = { entries, topics };
  } catch {
    catalogState = { failed: true };
  }
  if (selectedMonth !== null) renderMonth(selectedMonth);
}

function selectMonth(month, { focus = false } = {}) {
  selectedMonth = month;
  panels.forEach((panel) => {
    const selected = Number(panel.dataset.calendarMonth) === month;
    panel.classList.toggle("is-selected", selected);
    panel.hidden = !selected;
  });

  monthButtons.forEach((button) => {
    const selected = Number(button.dataset.calendarSelect) === month;
    button.setAttribute("aria-selected", String(selected));
    button.tabIndex = selected ? 0 : -1;
    if (selected && focus) button.focus();
  });
  renderMonth(month);
}

function scrollTabIntoView(month) {
  monthButtons.find((button) => Number(button.dataset.calendarSelect) === month)
    ?.scrollIntoView({ inline: "center", block: "nearest", behavior: reducedMotion() ? "auto" : "smooth" });
}

function initMonthNavigation(currentMonth) {
  monthButtons.forEach((button) => {
    const month = Number(button.dataset.calendarSelect);
    button.classList.toggle("is-current", month === currentMonth);
    if (month === currentMonth) button.setAttribute("aria-current", "date");
    button.addEventListener("click", () => selectMonth(month));
    button.addEventListener("keydown", (event) => {
      if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
      const index = monthButtons.indexOf(button);
      let next = index;
      if (event.key === "ArrowLeft") next = (index - 1 + monthButtons.length) % monthButtons.length;
      if (event.key === "ArrowRight") next = (index + 1) % monthButtons.length;
      if (event.key === "Home") next = 0;
      if (event.key === "End") next = monthButtons.length - 1;
      event.preventDefault();
      selectMonth(Number(monthButtons[next].dataset.calendarSelect), { focus: true });
    });
  });
  selectMonth(currentMonth);
  scrollTabIntoView(currentMonth);
}

function initTodayButton(currentMonth) {
  const button = document.querySelector("[data-calendar-today]");
  if (!button) return;
  button.addEventListener("click", () => {
    selectMonth(currentMonth);
    scrollTabIntoView(currentMonth);
  });
}

function initMenu() {
  if (!menuButton || !mobileNav) return;
  const setOpen = (open) => {
    mobileNav.hidden = !open;
    menuButton.setAttribute("aria-expanded", String(open));
    const label = menuButton.querySelector(".sr-only");
    if (label) label.textContent = open ? "Menü schließen" : "Menü öffnen";
  };
  menuButton.addEventListener("click", () => setOpen(mobileNav.hidden));
  mobileNav.addEventListener("click", (event) => {
    if (event.target.closest("a")) setOpen(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !mobileNav.hidden) {
      setOpen(false);
      menuButton.focus();
    }
  });
}

const today = berlinYearMonth();
const yearLabel = document.querySelector("[data-calendar-year]");
const currentLabel = document.querySelector("[data-calendar-current-label]");
if (yearLabel) yearLabel.textContent = "Themen für " + today.year;
if (currentLabel) currentLabel.textContent = "Aktuell: " + MONTH_NAMES[today.month];

addMovableTheme(movableMonth(today.year, 48), "Fasching", "fasching");
addMovableTheme(movableMonth(today.year, 0), "Ostern", "ostern");
ensureRepeatNotes();
markRepeatedTopics();
renderNow();
initMonthNavigation(today.month);
initTodayButton(today.month);
initMenu();
populateCalendar();
