const page = document.body;
const topicId = String(page?.dataset.topicPage || "");
const topicLabel = String(page?.dataset.topicLabel || "");
const gallery = document.querySelector("[data-topic-gallery]");
const status = document.querySelector("[data-topic-status]");
const total = document.querySelector("[data-topic-total]");
const menuButton = document.querySelector(".menu-button");
const mobileNav = document.querySelector("#mobile-nav");
let topicEntries = [];
let filterPanel = null;
let activeAge = "";
let activeDifficulty = "";

const DIFFICULTY_LABELS = { easy: "Einfach", normal: "Mittel", detailed: "Detailliert" };

// Canonical routes for Topics with their own approved landing page.
const TOPIC_LANDING_ROUTES = Object.freeze({
  herbst: "/herbst",
  halloween: "/halloween",
  weihnachten: "/weihnachten",
  winter: "/winter",
  advent: "/advent",
  sommer: "/sommer",
  fruehling: "/fruehling",
  ostern: "/ostern",
  blumen: "/blumen",
  sport: "/sport",
  einhoerner: "/einhoerner",
  dinosaurier: "/dinosaurier",
  bauernhof: "/bauernhof",
  obst: "/obst",
  gemuese: "/gemuese",
  meerestiere: "/meerestiere",
  weltraum: "/weltraum",
  "zahlen-lernen": "/zahlen-lernen",
  wildtiere: "/wildtiere",
  buchstaben: "/buchstaben",
  "sankt-martin": "/sankt-martin",
  menschen: "/menschen",
  haustiere: "/haustiere",
  blockwelt: "/blockwelt",
  berufe: "/berufe",
  ausschneiden: "/ausschneiden",
  tanzen: "/tanzen",
  autos: "/autos",
  drachen: "/drachen",
  baufahrzeuge: "/baufahrzeuge",
  deutschland: "/deutschland",
  babys: "/babys",
  maerchen: "/maerchen",
  wetter: "/wetter",
  einsatzfahrzeuge: "/einsatzfahrzeuge",
  verkehrsmittel: "/verkehrsmittel",
  nikolaus: "/nikolaus",
  "kuchen-suesses": "/kuchen-suesses",
  lesen: "/lesen",
  schulanfang: "/schulanfang",
});

function entryTopicIds(entry) {
  if (!Array.isArray(entry?.topics)) return [];
  return [...new Set(entry.topics
    .map((value) => String(value || "").trim().toLocaleLowerCase("de"))
    .filter((value) => /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(value)))];
}

async function requireManagedTopic() {
  const response = await fetch("/topics.json");
  if (!response.ok) throw new Error("topic registry unavailable");
  const payload = await response.json();
  if (!["rozkalns.coloring-pages.topics.v1", "rozkalns.coloring-pages.topics.v2"].includes(payload?.schema) || !Array.isArray(payload?.topics)) {
    throw new Error("invalid topic registry");
  }
  // Build choices only from a valid managed registry; never invent routes.
  const seen = new Set();
  for (const candidate of payload.topics) {
    if (!candidate || typeof candidate.id !== "string" ||
        !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(candidate.id) || seen.has(candidate.id) ||
        typeof candidate.label !== "string" || !candidate.label.trim()) {
      throw new Error("invalid topic entry");
    }
    seen.add(candidate.id);
  }
  if (!seen.has(topicId)) throw new Error("topic unavailable");
  return payload.topics;
}

function createBadge(label, className) {
  const badge = document.createElement("span");
  badge.textContent = label;
  badge.className = className;
  return badge;
}

function createCard(entry) {
  const card = document.createElement("article");
  card.className = "coloring-card";
  const href = `/detail.html?id=${encodeURIComponent(String(entry.id))}`;

  const previewLink = document.createElement("a");
  previewLink.className = "preview-image";
  previewLink.href = href;
  previewLink.setAttribute("aria-label", `${entry.title} ansehen`);
  const image = document.createElement("img");
  image.src = entry.thumb;
  image.alt = entry.title || "Malvorlage";
  image.loading = "lazy";
  previewLink.append(image);

  const heading = document.createElement("h3");
  const headingLink = document.createElement("a");
  headingLink.href = href;
  headingLink.textContent = entry.title;
  heading.append(headingLink);

  const badges = document.createElement("div");
  badges.className = "badges";
  if (entry.age === "3-6" || entry.age === "4-8") {
    badges.append(createBadge(`${entry.age} Jahre`, entry.age === "4-8" ? "age age-older" : "age"));
  }
  if (DIFFICULTY_LABELS[entry.difficulty]) {
    const className = entry.difficulty === "easy" ? "easy" : entry.difficulty === "detailed" ? "detailed" : "medium";
    badges.append(createBadge(DIFFICULTY_LABELS[entry.difficulty], className));
  }
  if (Array.isArray(entry.pages) && entry.pages.length > 1) {
    badges.append(createBadge(`${entry.pages.length} Seiten`, "pages-badge"));
  }

  card.append(previewLink, heading);
  if (badges.childElementCount) card.append(badges);
  return card;
}

function metadataFilters() {
  return { age: activeAge, difficulty: activeDifficulty };
}
function readMetadataFiltersFromUrl() {
  const parsed = globalThis.AusmalCategoryMetadataFilters?.read(location.search) ||
    { age: "", difficulty: "" };
  activeAge = parsed.age;
  activeDifficulty = parsed.difficulty;
  filterPanel?.setValues({ age: activeAge, difficulty: activeDifficulty });
}
function syncMetadataFilterUrl() {
  const api = globalThis.AusmalCategoryMetadataFilters;
  if (!api) return;
  const url = api.applyToUrl(new URL(location.href), metadataFilters());
  const next = url.pathname + url.search + url.hash;
  if (next !== location.pathname + location.search + location.hash) {
    history.pushState(null, "", next);
  }
}
function renderTopicEntries() {
  const helper = globalThis.AusmalCategoryMetadataFilters;
  const filtered = helper
    ? topicEntries.filter((entry) => helper.matches(entry, metadataFilters()))
    : topicEntries;
  const fragment = document.createDocumentFragment();
  filtered.forEach((entry) => fragment.append(createCard(entry)));
  gallery.replaceChildren(fragment);
  if (total) total.textContent = String(filtered.length);
  filterPanel?.setCount(filtered.length);
  filterPanel?.setResetVisible(Boolean(helper?.hasActive(metadataFilters())));
  if (status) {
    status.textContent = filtered.length
      ? `Alle aktuell veröffentlichten ${topicLabel || "Themen"}-Malvorlagen werden angezeigt.`
      : topicEntries.length
        ? "Keine Malvorlagen passen zu diesen Filtern. Setze die Filter zurück."
        : `Zurzeit sind keine veröffentlichten ${topicLabel || "Themen"}-Malvorlagen verfügbar.`;
    status.hidden = filtered.length > 0;
  }
}
async function hydrateTopicLanding() {
  if (!topicId || !gallery) return;
  try {
    const managedTopics = await requireManagedTopic();
    const response = await fetch("/catalog.json");
    if (!response.ok) throw new Error("catalog unavailable");
    const catalog = await response.json();
    if (!Array.isArray(catalog)) throw new Error("invalid catalog");
    topicEntries = catalog.filter((entry) =>
      entry && entry.id && entry.title && entry.thumb && entryTopicIds(entry).includes(topicId)
    );
    const heading = document.querySelector(".category-results .section-heading");
    if (!heading || !globalThis.AusmalGalleryFilterPanel ||
        !globalThis.AusmalCategoryMetadataFilters) {
      throw new Error("shared gallery filters unavailable");
    }
    const root = document.createElement("div");
    heading.after(root);
    filterPanel = globalThis.AusmalGalleryFilterPanel.mount(root, {
      idPrefix: "topic-filter",
    });
    // One accessible Topic selector across every browse view. An explicit
    // note warns that a change opens the chosen Topic overview.
    filterPanel.setTopics(managedTopics, topicId);
    const note = document.createElement("p");
    note.id = "topic-nav-hint";
    note.className = "metadata-filter-hint";
    note.textContent = "Die Themenauswahl öffnet die gewählte Übersicht.";
    filterPanel.topic.closest(".metadata-filter-field")?.append(note);
    filterPanel.topic.setAttribute("aria-describedby", note.id);
    filterPanel.topic.addEventListener("change", () => {
      const selected = filterPanel.topic.value;
      if ((selected && !managedTopics.some((topic) => topic.id === selected)) ||
          selected === topicId) return;
      const destination = new URL(TOPIC_LANDING_ROUTES[selected] || "/", window.location.origin);
      if (selected && !TOPIC_LANDING_ROUTES[selected]) destination.searchParams.set("topic", selected);
      if (activeAge) destination.searchParams.set("age", activeAge);
      if (activeDifficulty) destination.searchParams.set("difficulty", activeDifficulty);
      const campaign = new URLSearchParams(location.search).get("campaign");
      if (campaign) destination.searchParams.set("campaign", campaign);
      if (destination.pathname === "/") destination.hash = "#neu";
      window.location.assign(destination.pathname + destination.search + destination.hash);
    });
    heading.querySelector(".catalog-total")?.remove();
    readMetadataFiltersFromUrl();
    filterPanel.age.addEventListener("change", () => {
      activeAge = filterPanel.age.value;
      syncMetadataFilterUrl();
      renderTopicEntries();
    });
    filterPanel.difficulty.addEventListener("change", () => {
      activeDifficulty = filterPanel.difficulty.value;
      syncMetadataFilterUrl();
      renderTopicEntries();
    });
    filterPanel.reset.addEventListener("click", () => {
      activeAge = "";
      activeDifficulty = "";
      filterPanel.setValues({ age: "", difficulty: "" });
      syncMetadataFilterUrl();
      renderTopicEntries();
    });
    renderTopicEntries();
  } catch {
    if (status) {
      status.textContent = `Die vollständige ${topicLabel || "Themen"}-Auswahl konnte gerade nicht geladen werden. Die direkt angezeigten Motive bleiben verfügbar.`;
      status.hidden = false;
    }
  }
}

function setMenuOpen(open) {
  if (!menuButton || !mobileNav) return;
  menuButton.setAttribute("aria-expanded", String(open));
  mobileNav.hidden = !open;
  const label = menuButton.querySelector(".sr-only");
  if (label) label.textContent = open ? "Menü schließen" : "Menü öffnen";
}
menuButton?.addEventListener("click", () => setMenuOpen(menuButton.getAttribute("aria-expanded") !== "true"));
mobileNav?.addEventListener("click", (event) => { if (event.target.closest("a")) setMenuOpen(false); });
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && mobileNav && !mobileNav.hidden) {
    setMenuOpen(false);
    menuButton?.focus();
  }
});

window.addEventListener("popstate", () => {
  if (!filterPanel) return;
  filterPanel.topic.value = topicId;
  readMetadataFiltersFromUrl();
  renderTopicEntries();
});

// Browser Back may restore the page from bfcache with the old selection.
window.addEventListener("pageshow", () => {
  if (!filterPanel) return;
  filterPanel.topic.value = topicId;
  readMetadataFiltersFromUrl();
  renderTopicEntries();
});

hydrateTopicLanding();
