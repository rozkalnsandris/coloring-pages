const menuButton = document.querySelector(".menu-button");
const mobileNav = document.querySelector("#mobile-nav");
const searchForm = document.querySelector("[data-search-form]");
const searchInput = document.querySelector("#site-search");
const ageFilter = document.querySelector("[data-filter-age]");
const difficultyFilter = document.querySelector("[data-filter-difficulty]");
const topicFilter = document.querySelector("[data-filter-topic]");
const surpriseButton = document.querySelector("[data-surprise-button]");
const surpriseStatus = document.querySelector("[data-surprise-status]");
const headerSearch = document.querySelector("[data-header-search]");
const gallery = document.querySelector("[data-gallery]");
const discoveryPicksRoot = document.querySelector("[data-discovery-picks]");
const discoveryPicksGallery = document.querySelector("[data-discovery-picks-gallery]");
const categoryBrowser = document.querySelector(".category-browser");
const categoriesSection = document.querySelector("#kategorien");
const galleryHeading = document.querySelector("#gallery-title");
const galleryTopicActions = document.querySelector("[data-gallery-topic-actions]");
const showCategoriesButton = document.querySelector("[data-show-categories]");
const topicField = topicFilter?.closest(".metadata-filter-field");
const popularTopicsRoot = document.querySelector("[data-popular-topics]");
const popularTopicsList = document.querySelector("[data-popular-topics-list]");
// The shared filter-panel renderer rebuilds the panel DOM before app.js
// runs, so the topic picker is built here inside the mounted topic field.
const topicPickerParts = (() => {
  if (!topicFilter || !topicField) return {};
  const button = document.createElement("button");
  button.type = "button";
  button.className = "topic-picker-button";
  button.dataset.topicPickerButton = "";
  button.setAttribute("aria-haspopup", "true");
  button.setAttribute("aria-expanded", "false");
  button.hidden = true;
  const label = document.createElement("span");
  label.dataset.topicPickerLabel = "";
  label.textContent = "Alle Themen";
  const chevron = document.createElement("span");
  chevron.className = "topic-picker-chevron";
  chevron.setAttribute("aria-hidden", "true");
  button.append(label, chevron);
  const panel = document.createElement("div");
  panel.className = "topic-picker-panel";
  panel.dataset.topicPickerPanel = "";
  panel.setAttribute("role", "dialog");
  panel.setAttribute("aria-label", "Thema wählen");
  panel.hidden = true;
  const head = document.createElement("div");
  head.className = "topic-picker-head";
  const title = document.createElement("strong");
  title.textContent = "Thema wählen";
  const close = document.createElement("button");
  close.type = "button";
  close.className = "topic-picker-close";
  close.dataset.topicPickerClose = "";
  close.setAttribute("aria-label", "Schließen");
  close.textContent = "✕ Schließen";
  head.append(title, close);
  const searchLabel = document.createElement("label");
  searchLabel.className = "topic-picker-search-label";
  const searchText = document.createElement("span");
  searchText.className = "sr-only";
  searchText.textContent = "Thema suchen";
  const search = document.createElement("input");
  search.type = "search";
  search.className = "topic-picker-search";
  search.dataset.topicPickerSearch = "";
  search.placeholder = "Thema suchen...";
  search.autocomplete = "off";
  const searchWrap = document.createElement("span");
  searchWrap.className = "topic-picker-search-wrap";
  const searchIcon = document.createElement("span");
  searchIcon.className = "topic-picker-search-icon";
  searchIcon.setAttribute("aria-hidden", "true");
  searchIcon.textContent = "🔍";
  searchWrap.append(searchIcon, search);
  searchLabel.append(searchText, searchWrap);
  const groups = document.createElement("div");
  groups.className = "topic-picker-groups";
  groups.dataset.topicPickerGroups = "";
  panel.append(head, searchLabel, groups);
  topicField.append(button);
  const fieldsWrap = topicField.closest(".metadata-filters");
  if (fieldsWrap && fieldsWrap.parentElement?.classList.contains("gallery-filter-panel")) {
    fieldsWrap.after(panel);
  } else {
    topicField.append(panel);
  }
  return { button, label, panel, search, groups, close };
})();
const topicPickerButton = topicPickerParts.button || null;
const topicPickerLabel = topicPickerParts.label || null;
const topicPickerPanel = topicPickerParts.panel || null;
const topicPickerSearch = topicPickerParts.search || null;
const topicPickerGroups = topicPickerParts.groups || null;
const topicPickerClose = topicPickerParts.close || null;
let popularTopics = [];
const categoryButtons = [...document.querySelectorAll("[data-filter], [data-collection-filter]")];
const resultCount = document.querySelector("[data-result-count]");
const totalCount = document.querySelector("[data-total-count]");
const emptyState = document.querySelector("[data-empty-state]");
const loadMoreButton = document.querySelector("[data-load-more]");
const rankingRoot = document.querySelector("[data-ranking-root]");
const rankingStatus = document.querySelector("[data-ranking-status]");
const rankingTabs = [...document.querySelectorAll("[data-ranking-tab]")];
const rankingDescription = document.querySelector("[data-ranking-description]");
const rankingSections = new Map(
  [...document.querySelectorAll("[data-ranking-section]")].map((section)=>[section.dataset.rankingSection,section])
);

const CATALOG_PAGE_SIZE = 20;
const AGE_FILTER_VALUES = new Set(["3-6", "4-8"]);
const RANKING_DESCRIPTIONS = {
  trending: "In den letzten 7 Tagen besonders oft gedruckt.",
  popular: "Nach den meisten A4-Druckaktionen.",
};

const CORE_CATEGORY_IDS = ["tiere", "fahrzeuge", "alphabet", "lernen", "figuren", "jahreszeiten"];
let runtimeCategoryIds = new Set();
const CATEGORY_LABELS = {
  tiere: "Tiere",
  fahrzeuge: "Fahrzeuge",
  alphabet: "Alphabet",
  lernen: "Lernen",
  figuren: "Figuren & Helden",
  jahreszeiten: "Jahreszeiten & Feste",
  seasonal: "Jahreszeiten & Feste",
  "essen-natur": "Essen & Natur",
};

const DISCOVERY_COLLECTION_TOPICS = {
  "essen-natur": new Set(["obst", "gemuese", "blumen", "bauernhof"]),
};

function categoryButtonId(button) {
  return normalize(button?.dataset.filter ?? button?.dataset.collectionFilter ?? "");
}

const DIFFICULTY_LABELS = {
  easy: "Einfach",
  normal: "Mittel",
  detailed: "Detailliert",
};

let activeCategory = "";
let activeTopic = "";
let categoriesExpanded = window.location.hash === "#kategorien";
let categoryRegistry = [];
let topicRegistry = [];
let catalogEntries = null;
let discoveryPickIds = new Set();
let visibleLimit = CATALOG_PAGE_SIZE;
let catalogIssueText = "";

// URL stores explicit catalogue facets plus a submitted search query. Other
// parameters (including campaign) and fragments are preserved.
function readSearchFromUrl({ preserveWhenMissing = false } = {}) {
  if (!searchInput) return;
  const q = new URLSearchParams(location.search).get("q");
  if (q !== null) searchInput.value = q;
  else if (!preserveWhenMissing) searchInput.value = "";
}

function readMetadataFiltersFromUrl() {
  if (!ageFilter && !difficultyFilter) return;
  const params = new URLSearchParams(location.search);
  const age = params.get("age");
  const difficulty = params.get("difficulty");
  if (ageFilter) ageFilter.value = AGE_FILTER_VALUES.has(age) ? age : "";
  if (difficultyFilter) difficultyFilter.value = DIFFICULTY_LABELS[difficulty] ? difficulty : "";
}

function readTopicFilterFromUrl() {
  const requested = normalize(new URLSearchParams(location.search).get("topic"));
  const known = new Set(topicRegistry.map((topic) => topic.id));
  activeTopic = known.has(requested) ? requested : "";
}

function syncCatalogFilterUrl({ clearTopicAnchor = false } = {}) {
  const url = new URL(location.href);
  const q = searchInput?.value.trim() || "";
  if (q) url.searchParams.set("q", q);
  else url.searchParams.delete("q");
  if (ageFilter?.value) url.searchParams.set("age", ageFilter.value);
  else url.searchParams.delete("age");
  if (difficultyFilter?.value) url.searchParams.set("difficulty", difficultyFilter.value);
  else url.searchParams.delete("difficulty");
  if (activeTopic) url.searchParams.set("topic", activeTopic);
  else url.searchParams.delete("topic");
  if (activeCategory && runtimeCategoryIds.has(activeCategory)) url.searchParams.set("category", activeCategory);
  else url.searchParams.delete("category");
  if (clearTopicAnchor && activeTopic) url.hash = "";
  const next = url.pathname + url.search + url.hash;
  const now = location.pathname + location.search + location.hash;
  if (next !== now) history.pushState(null, "", next);
}

function syncMetadataFilterUrl() {
  syncCatalogFilterUrl();
}

function matchesMetadata(age, difficulty) {
  return (!ageFilter?.value || age === ageFilter.value) &&
    (!difficultyFilter?.value || difficulty === difficultyFilter.value);
}


function updateSurpriseButton(message = "") {
  if (surpriseButton) surpriseButton.disabled = !Array.isArray(catalogEntries) || catalogEntries.length === 0;
  if (surpriseStatus) {
    surpriseStatus.textContent = message;
    surpriseStatus.hidden = !message;
  }
}

surpriseButton?.addEventListener("click", () => {
  // Reuse the same published entries and detail URL contract as gallery cards.
  if (!Array.isArray(catalogEntries) || !catalogEntries.length) return;
  const selected = catalogEntries[Math.floor(Math.random() * catalogEntries.length)];
  if (selected) window.location.assign(detailHref(selected.id));
});

// Keep both menus in sync on direct links, anchor navigation and browser Back/Forward.
function updateNavigation(hash = window.location.hash) {
  if (!gallery) return;
  if (activeTopic && (hash === "#kategorien" || hash === "#neu")) {
    categoriesExpanded = hash === "#kategorien";
    syncFocusedTopicView();
  }
  const section = hash === "#ueber-uns" ? "#ueber-uns"
    : ["#kategorien", "#neu"].includes(hash) ? "#kategorien" : "#hero";
  document.querySelectorAll(".desktop-nav a, .mobile-nav a").forEach((link) => {
    const active = link.getAttribute("href") === section;
    link.classList.toggle("is-active", active);
    if (active) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
}

window.addEventListener("hashchange", () => updateNavigation());
window.addEventListener("pageshow", () => updateNavigation());
document.querySelectorAll(".desktop-nav a, .mobile-nav a").forEach((link) => {
  link.addEventListener("click", () => updateNavigation(link.hash));
});
updateNavigation();

function normalize(value) {
  return String(value || "").trim().toLocaleLowerCase("de");
}

function readCategoryFilterFromUrl() {
  const requested = new URLSearchParams(location.search).get("category") || "";
  activeCategory = runtimeCategoryIds.has(requested) ? requested : "";
}

async function readJsonResource(response, unavailableMessage) {
  if (!response.ok) throw new Error(unavailableMessage);
  let bytes = null;
  if (typeof response.clone === "function") {
    const clone = response.clone();
    if (typeof clone.arrayBuffer === "function") bytes = await clone.arrayBuffer();
  }
  if (typeof response.json !== "function") throw new Error(unavailableMessage);
  const doc = await response.json();
  return { doc, bytes };
}

async function sha256Hex(bytes) {
  if (!(bytes instanceof ArrayBuffer) || !globalThis.crypto?.subtle) {
    throw new Error("exact registry bytes unavailable");
  }
  const digest = await globalThis.crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(digest)].map((value) => value.toString(16).padStart(2, "0")).join("");
}

function loadSharedCatalog() {
  if (!globalThis.__ausmalCatalogPromise) {
    globalThis.__ausmalCatalogPromise = (async () => {
      const response = await fetch("catalog.json");
      if (!response.ok) throw new Error("catalog unavailable");
      const payload = await response.json();
      if (!Array.isArray(payload)) throw new Error("invalid catalog");
      return payload;
    })().catch((error) => {
      globalThis.__ausmalCatalogPromise = null;
      throw error;
    });
  }
  return globalThis.__ausmalCatalogPromise;
}

async function loadCategoryRegistry() {
  const response = await fetch("/categories.json");
  const resource = await readJsonResource(response, "managed categories unavailable");
  const { doc } = resource;
  if (!doc || doc.schema !== "rozkalns.coloring-pages.categories.v2" ||
    !Number.isSafeInteger(doc.revision) || doc.revision < 1 ||
    !Array.isArray(doc.categories) || doc.categories.length < CORE_CATEGORY_IDS.length ||
    doc.categories.length > 64 ||
    Object.keys(doc).sort().join(",") !== "categories,revision,schema") {
    throw new Error("invalid managed category registry");
  }
  const ids = new Set();
  const labels = new Map();
  for (const item of doc.categories) {
    if (!item || Object.keys(item).sort().join(",") !== "id,label" ||
      typeof item.id !== "string" ||
      !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(item.id) || item.id.length > 48 ||
      ["essen-natur", "seasonal"].includes(item.id) ||
      typeof item.label !== "string" || item.label.length < 1 || item.label.length > 80 ||
      item.label !== item.label.trim() || item.label !== item.label.normalize("NFC") ||
      /[\x00-\x1f\x7f]/.test(item.label) || ids.has(item.id)) {
      throw new Error("invalid managed category entry");
    }
    ids.add(item.id);
    labels.set(item.id, item.label);
  }
  if (!CORE_CATEGORY_IDS.every((id, i) => doc.categories[i].id === id)) {
    throw new Error("missing structural categories");
  }
  runtimeCategoryIds = ids;
  categoryRegistry = doc.categories;
  for (const [id, label] of labels) CATEGORY_LABELS[id] = label;
  return resource;
}

function createManagedTopicItem(topic) {
  const item = document.createElement("li");
  item.dataset.managedTopic = topic.id;
  const link = document.createElement("a");
  link.href = globalThis.AusmalCategoryDiscovery.topicHref(topic.id);
  if (!globalThis.AusmalCategoryDiscovery.hasDedicatedTopicRoute(topic.id)) {
    link.dataset.browseTopic = topic.id;
  }
  if (topic.icon) {
    const icon = document.createElement("span");
    icon.className = "category-subtopic-icon";
    icon.setAttribute("aria-hidden", "true");
    icon.textContent = topic.icon;
    link.append(icon);
  }
  const label = document.createElement("span");
  label.className = "category-subtopic-label";
  label.textContent = topic.label;
  link.append(label);
  item.append(link);
  return item;
}

function topicsForCategoryIds(categoryIds, byCategory) {
  const seen = new Set();
  const topics = [];
  for (const categoryId of categoryIds) {
    for (const topic of byCategory.get(categoryId) || []) {
      if (seen.has(topic.id)) continue;
      seen.add(topic.id);
      topics.push(topic);
    }
  }
  return topics;
}

function createRuntimeCategory(item, topics) {
  if (!topics.length) {
    const link = document.createElement("a");
    link.className = "category-group category-group-vehicles category-direct";
    link.href = `index.html?category=${encodeURIComponent(item.id)}#neu`;
    link.dataset.runtimeCategory = item.id;
    link.dataset.filter = item.id;
    const copy = document.createElement("span");
    copy.className = "category-group-copy";
    const title = document.createElement("span");
    title.className = "category-group-name";
    title.textContent = item.label;
    copy.append(title);
    const arrow = document.createElement("span");
    arrow.className = "category-direct-arrow";
    arrow.setAttribute("aria-hidden", "true");
    arrow.textContent = "→";
    link.append(copy, arrow);
    categoryButtons.push(link);
    return link;
  }

  const details = document.createElement("details");
  details.className = "category-group category-group-vehicles";
  details.name = "category-browser";
  details.dataset.runtimeCategory = item.id;
  details.dataset.categoryIds = item.id;

  const summary = document.createElement("summary");
  const icon = document.createElement("span");
  icon.className = "category-group-icon";
  icon.setAttribute("aria-hidden", "true");
  icon.textContent = "🎨";
  const copy = document.createElement("span");
  copy.className = "category-group-copy";
  const title = document.createElement("span");
  title.className = "category-group-name";
  title.textContent = item.label;
  copy.append(title);
  const chevron = document.createElement("span");
  chevron.className = "category-group-chevron";
  chevron.setAttribute("aria-hidden", "true");
  summary.append(icon, copy, chevron);

  const list = document.createElement("ul");
  list.className = "category-subtopics";
  list.setAttribute("aria-label", item.label);
  const broad = document.createElement("li");
  const broadLink = document.createElement("a");
  broadLink.href = `index.html?category=${encodeURIComponent(item.id)}#neu`;
  broadLink.dataset.filter = item.id;
  const broadLabel = document.createElement("span");
  broadLabel.className = "category-subtopic-label";
  broadLabel.textContent = `Alle ${item.label}`;
  broadLink.append(broadLabel);
  broad.append(broadLink);
  list.append(broad, ...topics.map(createManagedTopicItem));
  details.append(summary, list);
  categoryButtons.push(broadLink);
  return details;
}

function categoryTopicList(group) {
  const direct = group.querySelector(":scope > .category-subtopics");
  if (direct) return direct;
  const panelId = group.querySelector(":scope > summary")?.getAttribute("aria-controls");
  const panel = panelId ? document.getElementById(panelId) : null;
  return panel?.querySelector(".category-subtopics") || null;
}

function renderCategoryDiscovery(byCategory = new Map()) {
  if (!categoryBrowser) return;

  categoryBrowser.querySelectorAll("[data-runtime-category]").forEach((item) => item.remove());
  for (let i = categoryButtons.length - 1; i >= 0; i -= 1) {
    if (!categoryButtons[i].isConnected) categoryButtons.splice(i, 1);
  }

  categoryBrowser.querySelectorAll("[data-category-ids]").forEach((group) => {
    const list = categoryTopicList(group);
    if (!list) return;
    list.querySelectorAll("[data-managed-topic]").forEach((item) => item.remove());
    const staticTopicIds = new Set(
      [...list.querySelectorAll("[data-static-topic]")].map((item) => item.dataset.staticTopic)
    );
    const categoryIds = (group.dataset.categoryIds || "").split(/\s+/).filter(Boolean);
    const topics = topicsForCategoryIds(categoryIds, byCategory)
      .filter((topic) => !staticTopicIds.has(topic.id));
    list.append(...topics.map(createManagedTopicItem));
  });

  for (const item of categoryRegistry.slice(CORE_CATEGORY_IDS.length)) {
    const topics = topicsForCategoryIds([item.id], byCategory);
    categoryBrowser.append(createRuntimeCategory(item, topics));
  }
}

async function loadCategoryTopicProjection(categoryResource, topicResource) {
  if (!globalThis.AusmalCategoryDiscovery || !topicResource) {
    throw new Error("category-topic discovery unavailable");
  }
  const [categorySha256, topicSha256] = await Promise.all([
    sha256Hex(categoryResource.bytes),
    sha256Hex(topicResource.bytes),
  ]);
  const response = await fetch("/category-topics.json");
  if (!response.ok) throw new Error("category-topic projection unavailable");
  const doc = await response.json();
  return globalThis.AusmalCategoryDiscovery.validateProjection(doc, {
    categoryRevision: categoryResource.doc.revision,
    topicRevision: topicResource.doc.revision,
    categorySha256,
    topicSha256,
    categories: categoryResource.doc.categories,
    topics: topicResource.doc.topics,
  });
}

function normalizeTopicText(value) {
  return normalize(value).normalize("NFD").replace(/[\u0300-\u036f]/g, "").replaceAll("ß", "ss");
}

function parseMonthDay(value) {
  const match = /^(\d{2})-(\d{2})$/.exec(String(value || ""));
  if (!match) return null;
  const month = Number(match[1]);
  const day = Number(match[2]);
  if (month < 1 || month > 12 || day < 1 || day > 31) return null;
  return month * 100 + day;
}

function topicIsCurrent(topic, date = new Date()) {
  const start = parseMonthDay(topic.active_from);
  const end = parseMonthDay(topic.active_to);
  if (!start || !end) return false;
  const current = (date.getMonth() + 1) * 100 + date.getDate();
  return start <= end ? current >= start && current <= end : current >= start || current <= end;
}

// Explicit membership is optional; legacy entries retain their single category.
// Invalid catalogue metadata never creates new category matches.
function entryCategoryIds(entry) {
  const primary = normalize(entry?.category);
  const assigned = entry?.categories;
  if (Array.isArray(assigned) && assigned.length > 0 && assigned[0] === primary &&
    assigned.every((id) => typeof id === "string" && runtimeCategoryIds.has(id)) &&
    new Set(assigned).size === assigned.length) return assigned;
  return runtimeCategoryIds.has(primary) ? [primary] : [];
}

function entryTopicIds(entry) {
  const known = new Set(topicRegistry.map((topic) => topic.id));
  if (Array.isArray(entry?.topics)) {
    return [...new Set(entry.topics.map((value) => normalize(value)).filter((value) => known.has(value)))];
  }

  const haystack = normalizeTopicText(`${entry?.title || ""} ${entry?.character || ""}`);
  if (!haystack) return [];
  return topicRegistry
    .filter((topic) => Array.isArray(topic.legacy_terms) && topic.legacy_terms.some((term) => haystack.includes(normalizeTopicText(term))))
    .map((topic) => topic.id);
}

function topicCounts(entries) {
  const counts = new Map();
  entries.forEach((entry) => {
    entryTopicIds(entry).forEach((topicId) => counts.set(topicId, (counts.get(topicId) || 0) + 1));
  });
  return counts;
}

function updateTopicButtons() {
  if (topicFilter) topicFilter.value = activeTopic;
  syncTopicPickerButton();
}

function syncTopicPickerButton() {
  if (topicPickerLabel) {
    const selected = topicRegistry.find((topic) => topic.id === activeTopic);
    topicPickerLabel.textContent = selected ? selected.label : "Alle Themen";
  }
  topicPickerGroups?.querySelectorAll("[data-topic-picker-value]").forEach((row) => {
    row.classList.toggle("is-active", row.dataset.topicPickerValue === activeTopic);
  });
}

// #567: a browse Topic receives the same semantic hero vocabulary as /herbst.
// Its label comes only from the validated runtime registry; editorial text and
// imagery must be explicitly reviewed in the separate local manifest.
const focusedTopicHero = document.querySelector("[data-focused-topic-hero]");
const focusedTopicTitle = document.querySelector("[data-focused-topic-title]");
const focusedTopicBreadcrumb = document.querySelector("[data-focused-topic-breadcrumb]");
const focusedTopicIntro = document.querySelector("[data-focused-topic-intro]");
const focusedTopicArt = document.querySelector("[data-focused-topic-art]");
const homeHero = document.querySelector("#hero");
const homeSearchLink = document.querySelector(".header-search");

function syncTopicLandingHero(selected) {
  const focused = Boolean(selected);
  if (homeHero) homeHero.hidden = focused;
  if (focusedTopicHero) focusedTopicHero.hidden = !focused;
  if (homeSearchLink) homeSearchLink.href = focused ? "/#hero" : "#hero";
  document.querySelectorAll('.desktop-nav a[href="#hero"], .mobile-nav a[href="#hero"]').forEach((link) => {
    link.href = focused ? "/#hero" : "#hero";
  });
  if (!focused) {
    focusedTopicArt?.replaceChildren();
    if (focusedTopicArt) focusedTopicArt.hidden = true;
    focusedTopicHero?.classList.remove("topic-landing-hero--with-art");
    return;
  }
  if (focusedTopicTitle) focusedTopicTitle.textContent = selected.label + " Ausmalbilder";
  if (focusedTopicBreadcrumb) focusedTopicBreadcrumb.textContent = selected.label;
  const entry = globalThis.AusmalTopicHero?.get(selected.id);
  if (focusedTopicIntro) {
    focusedTopicIntro.textContent = entry?.intro || "";
    focusedTopicIntro.hidden = !entry?.intro;
  }
  focusedTopicArt?.replaceChildren();
  if (focusedTopicArt) focusedTopicArt.hidden = !entry?.image;
  focusedTopicHero?.classList.toggle("topic-landing-hero--with-art", Boolean(entry?.image));
  if (entry?.image && focusedTopicArt) {
    const image = document.createElement("img");
    image.src = entry.image.src;
    image.alt = entry.image.alt;
    image.width = entry.image.width;
    image.height = entry.image.height;
    image.decoding = "async";
    image.loading = "eager";
    focusedTopicArt.append(image);
  }
}

// Progressive enhancement: retain crawlable Category links until a known
// managed Topic has loaded, then emphasize its results rather than a second grid.
function syncFocusedTopicView() {
  const selected = topicRegistry.find((topic) => topic.id === activeTopic);
  const focused = Boolean(selected);
  const hideCategories = focused && !categoriesExpanded;
  const hadCategoryFocus = categoriesSection?.contains(document.activeElement);
  if (categoriesSection) categoriesSection.hidden = hideCategories;
  if (typeof syncTopicLandingHero === "function") syncTopicLandingHero(selected);
  if (galleryTopicActions) galleryTopicActions.hidden = !focused;
  // #564: one visible native selector, not a competing selected-Topic chip.
  if (topicField) topicField.hidden = false;
  if (galleryHeading) galleryHeading.textContent = focused ? "Passende Malvorlagen entdecken" : "Malvorlagen";
  if (showCategoriesButton) showCategoriesButton.setAttribute("aria-expanded", String(focused && categoriesExpanded));
  if (hideCategories && hadCategoryFocus) galleryHeading?.focus({ preventScroll: true });
}

function selectTopic(topicId, { toggle = true, moveFocus = true } = {}) {
  activeTopic = toggle && activeTopic === topicId ? "" : topicId;
  categoriesExpanded = false;
  syncCatalogFilterUrl({ clearTopicAnchor: moveFocus && Boolean(activeTopic) });
  updateTopicButtons();
  applyFilters();
  updateNavigation(activeTopic ? "" : "#neu");
  if (moveFocus) {
    const topicTarget = activeTopic && !focusedTopicHero?.hidden ? focusedTopicHero : null;
    if (topicTarget) {
      topicTarget.scrollIntoView({ block: "start" });
      focusedTopicTitle?.focus({ preventScroll: true });
    } else {
      document.querySelector("#neu")?.scrollIntoView({ block: "start" });
      document.querySelector("#gallery-title")?.focus({ preventScroll: true });
    }
  }
}

// One native topic selector next to age and difficulty; no duplicate badge.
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

function renderTopicOptions() {
  if (!topicFilter) return;
  const all = document.createElement("option");
  all.value = "";
  all.textContent = "Alle Themen";
  const options = topicRegistry.map((topic) => {
    const option = document.createElement("option");
    option.value = topic.id;
    option.textContent = topic.label;
    return option;
  });
  topicFilter.replaceChildren(all, ...options);
  topicFilter.disabled = options.length === 0;
  updateTopicButtons();
  // Forewarn before Topics that open their own canonical page.
  const hasLandingTopic = topicRegistry.some((topic) => TOPIC_LANDING_ROUTES[topic.id]);
  let hint = topicField?.querySelector("[data-topic-nav-hint]");
  if (hasLandingTopic && topicField && !hint) {
    hint = document.createElement("p");
    hint.id = "topic-nav-hint";
    hint.dataset.topicNavHint = "";
    hint.className = "metadata-filter-hint";
    hint.textContent = "Viele Themen öffnen eigene Themenseiten.";
    topicField.append(hint);
  } else if (!hasLandingTopic) {
    hint?.remove();
  }
  if (hasLandingTopic) topicFilter.setAttribute("aria-describedby", "topic-nav-hint");
  else topicFilter.removeAttribute("aria-describedby");
}

// "Beliebte Themen" strip: ranked from the stats overview's real 30-day
// print window; without stats data the fallback ranks by catalogue size.
// The same top topics leave the category panels, whose remaining topics
// gain counts and a size order, and the native topic <select> gains a
// searchable picker that drives the very same filter state.
async function loadPopularTopics(entries, overviewPromise = null) {
  const helper = globalThis.AusmalPopularTopics;
  const counts = topicCounts(entries);
  let prints = null;
  try {
    if (helper && window.ColoringStats?.getOverview) {
      const data = overviewPromise ? await overviewPromise : await window.ColoringStats.getOverview(30);
      if (data && data.print_window_days === 30 && Array.isArray(data.pages)) {
        const topicsByPage = new Map(entries.map((entry) => [String(entry.id), entryTopicIds(entry)]));
        prints = helper.aggregateTopicPrints(data.pages, topicsByPage);
      }
    }
  } catch {
    prints = null;
  }
  popularTopics = helper ? helper.rankPopularTopics(topicRegistry, counts, prints) : [];
  renderPopularTopics();
  enhanceCategoryTopicLists();
  renderTopicPicker();
}

function renderPopularTopics() {
  if (!popularTopicsRoot || !popularTopicsList || !globalThis.AusmalCategoryDiscovery) return;
  const counts = topicCounts(catalogEntries);
  const tiles = popularTopics.map((topic) => {
    const tile = document.createElement("a");
    tile.className = "popular-topic-tile";
    tile.href = globalThis.AusmalCategoryDiscovery.topicHref(topic.id);
    if (!globalThis.AusmalCategoryDiscovery.hasDedicatedTopicRoute(topic.id)) {
      tile.dataset.browseTopic = topic.id;
    }
    if (topic.icon) {
      const icon = document.createElement("span");
      icon.className = "popular-topic-icon";
      icon.setAttribute("aria-hidden", "true");
      icon.textContent = topic.icon;
      tile.append(icon);
    }
    const label = document.createElement("span");
    label.className = "popular-topic-label";
    label.textContent = topic.label;
    const total = counts.get(topic.id) || 0;
    const count = document.createElement("span");
    count.className = "popular-topic-count";
    count.textContent = `${total} ${total === 1 ? "Malvorlage" : "Malvorlagen"}`;
    tile.append(label, count);
    return tile;
  });
  popularTopicsList.replaceChildren(...tiles);
  popularTopicsRoot.hidden = tiles.length === 0;
}

function categoryTopicItemId(item) {
  return item.dataset.managedTopic || item.dataset.staticTopic ||
    item.querySelector("a[data-browse-topic]")?.dataset.browseTopic || "";
}

// The <details> whose panel currently displays the list, or null when the
// list is not on screen. In mobile-rows mode the list lives in the shared
// row panel, whose aria-labelledby points at the open card's summary.
function openPanelOwner(list) {
  const rowPanel = list.closest(".category-row-topics");
  if (rowPanel) {
    if (rowPanel.hidden) return null;
    const summary = document.getElementById(rowPanel.getAttribute("aria-labelledby") || "");
    return summary?.closest("details") || null;
  }
  const details = list.closest("details");
  return details?.open ? details : null;
}

function enhanceCategoryTopicLists() {
  if (!categoryBrowser) return;
  const counts = topicCounts(catalogEntries);
  const popularIds = new Set(popularTopics.map((topic) => topic.id));
  categoryBrowser.querySelectorAll(".category-subtopics").forEach((list) => {
    // A list the reader is looking at inside the open panel must not change
    // under them when the catalogue/stats pass lands (counts appear, topics
    // re-sort, strip topics leave, the note arrives): that late reshuffle is
    // the visible jerk on open. Enhance that one list when its panel
    // closes instead; closed lists enhance immediately as before.
    const owner = openPanelOwner(list);
    if (owner) {
      owner.addEventListener("toggle", () => {
        if (!owner.open) enhanceCategoryTopicList(list, counts, popularIds);
      }, { once: true });
      return;
    }
    enhanceCategoryTopicList(list, counts, popularIds);
  });
}

function enhanceCategoryTopicList(list, counts, popularIds) {
  if (list.dataset.topicEnhanced) return;
  list.dataset.topicEnhanced = "1";
  {
    const items = [...list.children];
    const topicItems = items.filter((item) => categoryTopicItemId(item));
    const alleItem = items.find((item) =>
      item.querySelector("a .category-subtopic-label")?.textContent.trim().startsWith("Alle "));
    if (alleItem) alleItem.classList.add("category-subtopic-alle-item");
    const hiddenPopular = [];
    for (const item of topicItems) {
      const topicId = categoryTopicItemId(item);
      const total = counts.get(topicId) || 0;
      if (popularIds.has(topicId)) {
        item.hidden = true;
        const label = item.querySelector("a .category-subtopic-label")?.textContent.trim();
        if (label) hiddenPopular.push(label);
      } else if (total === 0) item.hidden = true;
      const link = item.querySelector("a");
      if (link && !link.querySelector(".category-subtopic-count")) {
        const badge = document.createElement("span");
        badge.className = "category-subtopic-count";
        badge.textContent = String(total);
        link.append(badge);
      }
    }
    const sorted = [...topicItems].sort((a, b) =>
      (counts.get(categoryTopicItemId(b)) || 0) - (counts.get(categoryTopicItemId(a)) || 0));
    let cursor = 0;
    list.replaceChildren(...items.map((item) => (topicItems.includes(item) ? sorted[cursor++] : item)));
    if (hiddenPopular.length) {
      const names = hiddenPopular.length > 1
        ? hiddenPopular.slice(0, -1).join(", ") + " und " + hiddenPopular[hiddenPopular.length - 1]
        : hiddenPopular[0];
      const note = document.createElement("li");
      note.className = "category-panel-note";
      note.textContent = "Sortiert nach Anzahl. " + names + (hiddenPopular.length > 1
        ? " stehen oben bei den beliebten Themen — jedes Thema erscheint nur einmal."
        : " steht oben bei den beliebten Themen — jedes Thema erscheint nur einmal.");
      list.append(note);
    }
  }
}

function topicPickerRow(topic, counts) {
  const row = document.createElement("button");
  row.type = "button";
  row.className = "topic-picker-row";
  row.dataset.topicPickerValue = topic ? topic.id : "";
  if ((topic ? topic.id : "") === activeTopic) row.classList.add("is-active");
  if (!topic) row.classList.add("topic-picker-row-all");
  if (topic?.icon) {
    const icon = document.createElement("span");
    icon.className = "topic-picker-row-icon";
    icon.setAttribute("aria-hidden", "true");
    icon.textContent = topic.icon;
    row.append(icon);
  }
  const label = document.createElement("span");
  label.className = "topic-picker-row-label";
  label.textContent = topic ? topic.label : "Alle Themen";
  row.append(label);
  if (topic) {
    const count = document.createElement("span");
    count.className = "topic-picker-row-count";
    count.textContent = String(counts.get(topic.id) || 0);
    row.append(count);
  }
  return row;
}

function topicPickerSection(title, topics, counts) {
  if (!topics.length) return null;
  const section = document.createElement("div");
  section.className = "topic-picker-section";
  section.dataset.topicPickerSection = "";
  const heading = document.createElement("h3");
  heading.textContent = title;
  const rows = document.createElement("div");
  rows.className = "topic-picker-rows";
  rows.append(...topics.map((topic) => topicPickerRow(topic, counts)));
  section.append(heading, rows);
  return section;
}

function renderTopicPicker() {
  if (!topicPickerPanel || !topicPickerGroups || !topicPickerButton) return;
  const counts = topicCounts(catalogEntries);
  const popularIds = new Set(popularTopics.map((topic) => topic.id));
  const visible = (topic) => (counts.get(topic.id) || 0) > 0;
  const byLabel = (a, b) => a.label.localeCompare(b.label, "de");
  const seasonal = topicRegistry
    .filter((topic) => topic.kind === "seasonal" && visible(topic) && !popularIds.has(topic.id))
    .sort(byLabel);
  const evergreen = topicRegistry
    .filter((topic) => topic.kind !== "seasonal" && visible(topic) && !popularIds.has(topic.id))
    .sort(byLabel);
  const sections = [
    topicPickerRow(null, counts),
    topicPickerSection("⭐ Beliebt", popularTopics, counts),
    topicPickerSection("🍂 Jahreszeiten & Feste", seasonal, counts),
    topicPickerSection("Alle Themen A–Z", evergreen, counts),
  ].filter(Boolean);
  topicPickerGroups.replaceChildren(...sections);
  topicField?.classList.add("topic-picker-enhanced");
  topicPickerButton.hidden = false;
  syncTopicPickerButton();
}

function filterTopicPickerRows(query) {
  const needle = normalizeTopicText(query || "");
  topicPickerGroups?.querySelectorAll("[data-topic-picker-value]").forEach((row) => {
    const label = row.querySelector(".topic-picker-row-label")?.textContent || "";
    row.hidden = Boolean(needle) && !normalizeTopicText(label).includes(needle);
  });
  topicPickerGroups?.querySelectorAll("[data-topic-picker-section]").forEach((section) => {
    section.hidden = ![...section.querySelectorAll("[data-topic-picker-value]")].some((row) => !row.hidden);
  });
}

function setTopicPickerOpen(open) {
  if (!topicPickerPanel || !topicPickerButton) return;
  topicPickerPanel.hidden = !open;
  topicPickerButton.setAttribute("aria-expanded", String(open));
  if (open && topicPickerSearch) {
    topicPickerSearch.value = "";
    filterTopicPickerRows("");
    topicPickerSearch.focus();
  }
}

function closeTopicPicker({ refocus = true } = {}) {
  if (!topicPickerPanel || topicPickerPanel.hidden) return;
  setTopicPickerOpen(false);
  if (refocus) topicPickerButton?.focus();
}

// Native links still work before hydration and for new-tab/modified clicks.
// Delegation also covers managed Topic links added after taxonomy hydration.
categoryBrowser?.addEventListener("click", (event) => {
  const link = event.target.closest("[data-browse-topic]");
  if (!link || !categoryBrowser.contains(link)) return;
  if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  const id = link.dataset.browseTopic;
  if (!Array.isArray(catalogEntries) || !topicRegistry.some((topic) => topic.id === id)) return;
  event.preventDefault();
  activeCategory = "";
  selectTopic(id, { toggle: false });
});

popularTopicsList?.addEventListener("click", (event) => {
  const link = event.target.closest("[data-browse-topic]");
  if (!link || !popularTopicsList.contains(link)) return;
  if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  const id = link.dataset.browseTopic;
  if (!Array.isArray(catalogEntries) || !topicRegistry.some((topic) => topic.id === id)) return;
  event.preventDefault();
  activeCategory = "";
  selectTopic(id, { toggle: false });
});

async function loadTopicRegistry() {
  try {
    const response = await fetch("/topics.json");
    const resource = await readJsonResource(response, "topic registry unavailable");
    const payload = resource.doc;
    if (payload?.schema !== "rozkalns.coloring-pages.topics.v2" ||
        !Number.isInteger(payload.revision) || payload.revision < 1 ||
        !Array.isArray(payload.topics) || payload.topics.length < 1 || payload.topics.length > 128) {
      throw new Error("invalid topic registry");
    }
    const ids = new Set();
    for (const topic of payload.topics) {
      if (!topic || typeof topic.id !== "string" || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(topic.id) ||
          ids.has(topic.id) || typeof topic.label !== "string" || !topic.label.trim() ||
          typeof topic.icon !== "string" ||
          !["seasonal", "evergreen"].includes(topic.kind) ||
          !Array.isArray(topic.legacy_terms) ||
          (topic.kind === "seasonal" && (!parseMonthDay(topic.active_from) || !parseMonthDay(topic.active_to)))) {
        throw new Error("invalid topic registry");
      }
      ids.add(topic.id);
    }
    topicRegistry = payload.topics;
    return resource;
  } catch {
    topicRegistry = [];
    renderTopicOptions();
    return null;
  }
}

function currentCards() {
  return [...document.querySelectorAll(".coloring-card")];
}

function updateCatalogCounts(entries = null) {
  const cards = Array.isArray(entries) ? [] : currentCards();
  const memberships = Array.isArray(entries)
    ? entries.map(entryCategoryIds)
    : cards.map((card) => card.dataset.categories ? card.dataset.categories.split(",") : [card.dataset.category]);
  const counts = new Map();

  memberships.forEach((categories) => {
    new Set(categories.map((value) => normalize(value))).forEach((category) => {
      if (category) counts.set(category, (counts.get(category) || 0) + 1);
    });
  });

  categoryButtons.forEach((button) => {
    const category = categoryButtonId(button);
    const value = button.querySelector("[data-category-count]");
    if (!value) return;
    const collectionTopics = DISCOVERY_COLLECTION_TOPICS[category];
    if (Array.isArray(entries) && collectionTopics) {
      value.textContent = String(entries.filter((entry) =>
        entryTopicIds(entry).some((topicId) => collectionTopics.has(topicId))
      ).length);
      return;
    }
    value.textContent = String(counts.get(category) || 0);
  });
  // Existing consumers need the nonvisual catalog total; the unified filter
  // panel displays the current number of matching results separately.
  if (totalCount) totalCount.textContent = String(Array.isArray(entries) ? entries.length : cards.length);
}

function updateCount(totalMatches) {
  if (resultCount) {
    resultCount.textContent = `${totalMatches} ${totalMatches === 1 ? "Malvorlage" : "Malvorlagen"}`;
  }
  if (emptyState) {
    emptyState.textContent = catalogIssueText || "Keine passenden Malvorlagen gefunden.";
    emptyState.hidden = totalMatches !== 0;
  }
}

function matchesFilters(titleValue, categoryValues, topicValues = [], ageValue = "", difficultyValue = "") {
  const query = searchInput?.value ?? "";
  const categories = (Array.isArray(categoryValues) ? categoryValues : [categoryValues]).map(normalize).filter(Boolean);
  const categoryTerms = categories.flatMap((id) => [id, CATEGORY_LABELS[id] || id]);
  const search = globalThis.AusmalSearch;
  const topicTerms = search?.topicTerms(topicValues, topicRegistry) || [];
  const matchesQuery = !query.trim() || (search
    ? search.matches(query, [titleValue, ...categoryTerms, ...topicTerms])
    : normalize(titleValue).includes(normalize(query)));
  const collectionTopics = DISCOVERY_COLLECTION_TOPICS[activeCategory];
  const matchesCategory = !activeCategory ||
    (collectionTopics
      ? topicValues.some((topicId) => collectionTopics.has(topicId))
      : categories.includes(activeCategory));
  const matchesTopic = !activeTopic || topicValues.includes(activeTopic);
  return matchesQuery && matchesCategory && matchesTopic && matchesMetadata(ageValue, difficultyValue);
}

function renderCatalog() {
  if (!gallery || !Array.isArray(catalogEntries)) return;

  const filtered = catalogEntries.filter((entry) => matchesFilters(entry.title, entryCategoryIds(entry), entryTopicIds(entry), entry.age, entry.difficulty));
  // The discovery picks above the gallery already show these entries; do not
  // repeat them at the top of the unfiltered gallery. With any active filter
  // the picks section is hidden, so the gallery then lists every match.
  const matches = !hasActiveCatalogFilters() && discoveryPickIds.size
    ? filtered.filter((entry) => !discoveryPickIds.has(entry.id))
    : filtered;
  const visibleEntries = matches.slice(0, visibleLimit);
  const fragment = document.createDocumentFragment();

  visibleEntries.forEach((entry) => {
    fragment.append(createCatalogCard(entry));
  });

  gallery.replaceChildren(fragment);
  updateCount(matches.length);

  if (loadMoreButton) {
    loadMoreButton.hidden = visibleEntries.length >= matches.length;
  }
}

function hasActiveCatalogFilters() {
  return Boolean(searchInput?.value.trim() || activeCategory || activeTopic ||
    ageFilter?.value || difficultyFilter?.value);
}

function updateDiscoveryPicksVisibility() {
  if (!discoveryPicksRoot) return;
  discoveryPicksRoot.hidden = !Array.isArray(catalogEntries) ||
    !discoveryPicksGallery?.childElementCount || hasActiveCatalogFilters();
}

function renderDiscoveryPicks(entries) {
  if (!discoveryPicksRoot || !discoveryPicksGallery) return;
  const picks = globalThis.AusmalDiscoveryPicks?.choose(entries, 4) || [];
  discoveryPickIds = new Set(picks.map((entry) => entry.id));
  discoveryPicksGallery.replaceChildren(...picks.map((entry) => createCatalogCard(entry)));
  updateDiscoveryPicksVisibility();
}

function applyFilters({ resetLimit = true } = {}) {
  syncFocusedTopicView();
  if (Array.isArray(catalogEntries)) {
    if (resetLimit) visibleLimit = CATALOG_PAGE_SIZE;
    renderCatalog();
    updateDiscoveryPicksVisibility();
    return;
  }

  let visible = 0;
  currentCards().forEach((card) => {
    const show = matchesFilters(card.dataset.title, card.dataset.categories ? card.dataset.categories.split(",") : [card.dataset.category], [], card.dataset.age, card.dataset.difficulty);
    card.hidden = !show;
    if (show) visible += 1;
  });

  updateCount(visible);
  updateDiscoveryPicksVisibility();
  if (loadMoreButton) loadMoreButton.hidden = true;
}

function createBadge(label, className) {
  const badge = document.createElement("span");
  badge.textContent = label;
  badge.className = className;
  return badge;
}

function entryPageCount(entry) {
  return Array.isArray(entry.pages) && entry.pages.length > 0
    ? entry.pages.length
    : 1;
}

function formatMetric(value) {
  return new Intl.NumberFormat("de-DE",{notation:"compact",maximumFractionDigits:1}).format(Number(value)||0);
}
function createMetricRow(stats) {
  const row=document.createElement("div"); row.className="card-metrics";
  const prints=document.createElement("span");
  prints.setAttribute("aria-label",`${Number(stats?.print_count||0)} Druckaktionen`);
  prints.textContent=`🖨 ${formatMetric(stats?.print_count)}`;
  row.append(prints);
  // Almost every page has zero likes; a "♥ 0" on every ranking card is noise.
  // Show the like count only when a page actually has likes.
  if (Number(stats?.like_count) > 0) {
    const likes=document.createElement("span");
    likes.setAttribute("aria-label",`${Number(stats.like_count)} Likes`);
    likes.textContent=`♥ ${formatMetric(stats.like_count)}`;
    row.prepend(likes);
  }
  return row;
}
function detailHref(pageId) {
  const params = new URLSearchParams({id:String(pageId)});
  if (new URLSearchParams(location.search).get("campaign") === "dortmund-01") {
    params.set("campaign","dortmund-01");
  }
  return `detail?${params.toString()}`;
}

function createCatalogCard(entry, stats = null) {
  const card = document.createElement("article");
  card.className = "coloring-card";
  card.dataset.title = entry.title || "";
  card.dataset.category = entry.category || "";
  card.dataset.categories = entryCategoryIds(entry).join(",");

  const previewLink = document.createElement("a");
  previewLink.className = "preview-image";
  previewLink.href = detailHref(entry.id);
  previewLink.setAttribute("aria-label", `${entry.title} ansehen`);

  const image = document.createElement("img");
  image.src = entry.thumb;
  image.alt = entry.title || "Malvorlage";
  image.loading = "lazy";
  previewLink.append(image);

  const heading = document.createElement("h3");
  const headingLink = document.createElement("a");
  headingLink.href = previewLink.href;
  headingLink.textContent = entry.title;
  heading.append(headingLink);

  const badges = document.createElement("div");
  badges.className = "badges";

  // Unknown legacy metadata is not an age recommendation or difficulty rating.
  if (AGE_FILTER_VALUES.has(entry.age)) {
    const ageClass = entry.age === "4-8" ? "age age-older" : "age";
    badges.append(createBadge(`${entry.age} Jahre`, ageClass));
  }

  const difficultyLabel = DIFFICULTY_LABELS[entry.difficulty];
  if (difficultyLabel) {
    const difficultyClass = entry.difficulty === "easy" ? "easy"
      : entry.difficulty === "detailed" ? "detailed" : "medium";
    badges.append(createBadge(difficultyLabel, difficultyClass));
  }

  const pageCount = entryPageCount(entry);
  if (pageCount > 1) {
    badges.append(createBadge(`${pageCount} Seiten`, "pages-badge"));
  }

  card.append(previewLink,heading);
  if (stats) card.append(createMetricRow(stats));
  card.append(badges);
  return card;
}

function setRankingTab(kind, {focus = false} = {}) {
  const panel = rankingSections.get(kind);
  const button = rankingTabs.find((candidate) => candidate.dataset.rankingTab === kind);
  if (!panel || !button || button.disabled) return;

  rankingTabs.forEach((candidate) => {
    const selected = candidate.dataset.rankingTab === kind;
    candidate.classList.toggle("is-active", selected);
    candidate.setAttribute("aria-selected", String(selected));
    candidate.tabIndex = selected ? 0 : -1;
  });
  rankingSections.forEach((candidate, candidateKind) => {
    candidate.hidden = candidateKind !== kind;
  });
  if (rankingDescription) {
    rankingDescription.textContent = RANKING_DESCRIPTIONS[kind] || "";
  }
  if (focus) button.focus();
}

function renderRanking(kind, entries, statsItems) {
  const section=rankingSections.get(kind);
  const target=section?.querySelector(`[data-ranking-gallery="${kind}"]`);
  if (!section || !target || !Array.isArray(statsItems)) return false;
  const byId=new Map(entries.map((entry)=>[String(entry.id),entry]));
  const cards=statsItems.map((stats)=>{
    const entry=byId.get(String(stats.page_id));
    return entry ? createCatalogCard(entry,stats) : null;
  }).filter(Boolean);
  if (!cards.length) return false;
  target.replaceChildren(...cards);
  return true;
}

rankingTabs.forEach((button) => {
  button.addEventListener("click", () => setRankingTab(button.dataset.rankingTab));
  button.addEventListener("keydown", (event) => {
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
    const available = rankingTabs.filter((candidate) => !candidate.disabled);
    if (!available.length) return;

    const currentIndex = Math.max(0, available.indexOf(button));
    let nextIndex = currentIndex;
    if (event.key === "ArrowLeft") nextIndex = (currentIndex - 1 + available.length) % available.length;
    if (event.key === "ArrowRight") nextIndex = (currentIndex + 1) % available.length;
    if (event.key === "Home") nextIndex = 0;
    if (event.key === "End") nextIndex = available.length - 1;

    event.preventDefault();
    setRankingTab(available[nextIndex].dataset.rankingTab, {focus: true});
  });
});

function rankingsUnavailable() {
  if (rankingStatus) {
    rankingStatus.textContent = "Die Ranglisten sind gerade nicht verfügbar. Entdecke weiter unten unsere Malvorlagen.";
  }
  rankingRoot?.setAttribute("aria-busy", "false");
}

async function hydrateRankings(entries) {
  if (!window.ColoringStats?.getRankings) {
    rankingsUnavailable();
    return;
  }
  try {
    const data=await window.ColoringStats.getRankings(6);
    const available = new Map([
      ["trending", renderRanking("trending",entries,data.trending)],
      ["popular", renderRanking("popular",entries,data.popular)],
    ]);
    rankingTabs.forEach((button) => {
      button.disabled = !available.get(button.dataset.rankingTab);
    });
    const initialKind = available.get("trending")
      ? "trending"
      : available.get("popular")
        ? "popular"
        : "";
    if (!initialKind) {
      rankingsUnavailable();
      return;
    }
    setRankingTab(initialKind);
    if (rankingStatus) rankingStatus.hidden = true;
    rankingRoot?.setAttribute("aria-busy", "false");
  } catch {
    rankingsUnavailable();
  }
}
async function hydrateCatalog() {
  if (!gallery) return;

  try {
    const catalogPromise = loadSharedCatalog();
    // Start the 30-day stats request alongside the catalogue download so the
    // popular-topics pass is not queued behind the gallery render;
    // loadPopularTopics consumes this promise when it gets there.
    const overviewPromise = window.ColoringStats?.getOverview
      ? window.ColoringStats.getOverview(30).catch(() => null)
      : null;
    const registriesPromise = Promise.all([
      loadCategoryRegistry(),
      loadTopicRegistry(),
    ]);
    // Category panels need only the two small registries and their
    // projection. Render them as soon as those land instead of waiting for
    // the full catalogue download, so a panel opened early already lists its
    // topics instead of growing them in about a second later.
    const discoveryPromise = registriesPromise.then(
      async ([categoryResource, topicResource]) => {
        let categoryTopics = new Map();
        if (topicResource) {
          try {
            categoryTopics = await loadCategoryTopicProjection(categoryResource, topicResource);
          } catch {
            // Invalid/missing relationships must not block gallery → detail → print.
          }
        }
        renderCategoryDiscovery(categoryTopics);
      },
      () => {},
    );
    const [[categoryResource, topicResource], catalog] = await Promise.all([
      registriesPromise,
      catalogPromise,
    ]);
    await discoveryPromise;
    readCategoryFilterFromUrl();
    readTopicFilterFromUrl();
    renderTopicOptions();
    syncFocusedTopicView();

    const seenEntryIds = new Set();
    const entries = catalog.filter((entry) => {
      if (!entry || !entry.id || !entry.title || !entry.thumb || seenEntryIds.has(entry.id)) return false;
      seenEntryIds.add(entry.id);
      return true;
    });
    catalogIssueText = entries.length ? "" : "Zurzeit sind keine Malvorlagen verfügbar.";
    catalogEntries = entries;
    updateSurpriseButton(entries.length ? "" : "Zurzeit sind keine Malvorlagen für die Zufallsauswahl verfügbar.");
    visibleLimit = CATALOG_PAGE_SIZE;
    updateCatalogCounts(catalogEntries);
    renderDiscoveryPicks(catalogEntries);
    renderCatalog();
    try {
      // Editorial feature is optional; never interrupt browse/preview/print.
      window.AusmalWeekly?.render(catalogEntries);
    } catch {
      // A missing/broken optional feature must not block the catalogue.
    }
    await loadPopularTopics(catalogEntries, overviewPromise);
    if (entries.length) await hydrateRankings(catalogEntries);
    else rankingsUnavailable();
  } catch {
    // Never present demonstration cards as real published media on a failed load.
    catalogIssueText = "Die Malvorlagen konnten nicht geladen werden. Bitte versuche es später erneut.";
    catalogEntries = [];
    updateSurpriseButton("Die Zufallsauswahl ist gerade nicht verfügbar.");
    visibleLimit = CATALOG_PAGE_SIZE;
    updateCatalogCounts(catalogEntries);
    renderDiscoveryPicks(catalogEntries);
    renderCatalog();
    rankingsUnavailable();
  }
}

if (menuButton && mobileNav) {
  function setMenuOpen(open) {
    menuButton.setAttribute("aria-expanded", String(open));
    mobileNav.hidden = !open;
    const label = menuButton.querySelector(".sr-only");
    if (label) label.textContent = open ? "Menü schließen" : "Menü öffnen";
  }

  menuButton.addEventListener("click", () => {
    const expanded = menuButton.getAttribute("aria-expanded") === "true";
    setMenuOpen(!expanded);
  });

  mobileNav.addEventListener("click", (event) => {
    const link = event.target.closest("a");
    if (link) {
      setMenuOpen(false);
      // Do not leave keyboard focus inside the now-hidden menu.
      if (link.hash && link.pathname === window.location.pathname) {
        const target = document.getElementById(link.hash.slice(1));
        target?.setAttribute("tabindex", "-1");
        target?.focus({ preventScroll: true });
      }
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !mobileNav.hidden) {
      setMenuOpen(false);
      menuButton.focus();
    }
  });
}

headerSearch?.addEventListener("click", () => {
  searchInput?.focus();
});

searchForm?.addEventListener("submit", (event) => {
  event.preventDefault();
  syncCatalogFilterUrl();
  applyFilters();
  updateNavigation("#neu");
  document.querySelector("#new-pages-gallery")?.scrollIntoView({ block: "start" });
});

searchInput?.addEventListener("input", applyFilters);

[ageFilter, difficultyFilter].forEach((control) => {
  control?.addEventListener("change", () => {
    syncMetadataFilterUrl();
    applyFilters();
  });
});
window.addEventListener("popstate", () => {
  categoriesExpanded = window.location.hash === "#kategorien";
  readSearchFromUrl();
  readMetadataFiltersFromUrl();
  readCategoryFilterFromUrl();
  readTopicFilterFromUrl();
  updateTopicButtons();
  applyFilters();
});

topicFilter?.addEventListener("change", () => {
  // /herbst and /halloween are the approved canonical Topic routes. All
  // other managed Topics stay on the existing homepage filter URL.
  const landingRoute = TOPIC_LANDING_ROUTES[topicFilter.value];
  if (landingRoute && topicRegistry.some((topic) => topic.id === topicFilter.value)) {
    const url = new URL(landingRoute, window.location.origin);
    if (AGE_FILTER_VALUES.has(ageFilter?.value)) url.searchParams.set("age", ageFilter.value);
    if (DIFFICULTY_LABELS[difficultyFilter?.value]) url.searchParams.set("difficulty", difficultyFilter.value);
    const campaign = new URLSearchParams(location.search).get("campaign");
    if (campaign) url.searchParams.set("campaign", campaign);
    window.location.assign(url.pathname + url.search);
    return;
  }
  selectTopic(topicFilter.value, { toggle: false, moveFocus: false });
});

topicPickerButton?.addEventListener("click", () => {
  setTopicPickerOpen(topicPickerPanel?.hidden !== false);
});
topicPickerClose?.addEventListener("click", () => closeTopicPicker());
topicPickerSearch?.addEventListener("input", () => filterTopicPickerRows(topicPickerSearch.value));
topicPickerGroups?.addEventListener("click", (event) => {
  const row = event.target.closest("[data-topic-picker-value]");
  if (!row || !topicFilter) return;
  const id = row.dataset.topicPickerValue;
  closeTopicPicker();
  topicFilter.value = id;
  topicFilter.dispatchEvent(new Event("change"));
  topicPickerButton?.focus();
});
if (topicPickerButton && topicPickerPanel) {
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeTopicPicker();
  });
  document.addEventListener("click", (event) => {
    if (!topicPickerPanel.hidden && topicField && !topicField.contains(event.target)) {
      closeTopicPicker({ refocus: false });
    }
  });
}

showCategoriesButton?.addEventListener("click", () => {
  categoriesExpanded = true;
  syncFocusedTopicView();
  categoriesSection?.scrollIntoView({ block: "start" });
  document.querySelector("#category-heading")?.focus({ preventScroll: true });
});

loadMoreButton?.addEventListener("click", (event) => {
  if (!Array.isArray(catalogEntries)) return;
  const previousVisibleCount = gallery?.querySelectorAll(".coloring-card").length || 0;
  const shouldMoveFocus = event.detail === 0;
  visibleLimit += CATALOG_PAGE_SIZE;
  renderCatalog();
  if (shouldMoveFocus) {
    const nextCards = [...(gallery?.querySelectorAll(".coloring-card") || [])];
    nextCards[previousVisibleCount]?.querySelector("a")?.focus({ preventScroll: true });
  }
});

categoryButtons.forEach((button) => {
  // Category destinations are ordinary crawlable links, not toggle buttons.
  if (button.tagName === "A") return;
  button.setAttribute("aria-pressed", "false");
  button.addEventListener("click", () => {
    const category = categoryButtonId(button);
    activeCategory = activeCategory === category ? "" : category;

    categoryButtons.forEach((candidate) => {
      const selected = categoryButtonId(candidate) === activeCategory;
      candidate.classList.toggle("is-active", selected);
      candidate.setAttribute("aria-pressed", String(selected));
    });

    applyFilters();
    updateNavigation("#neu");
    document.querySelector("#new-pages-gallery")?.scrollIntoView({ block: "start" });
  });
});

document.querySelectorAll("[data-reset-filters]").forEach((link) => link.addEventListener("click", () => {
  activeCategory = "";
  activeTopic = "";
  if (searchInput) searchInput.value = "";
  if (ageFilter) ageFilter.value = "";
  if (difficultyFilter) difficultyFilter.value = "";
  syncCatalogFilterUrl();
  categoryButtons.forEach((button) => {
    button.classList.remove("is-active");
    if (button.tagName !== "A") button.setAttribute("aria-pressed", "false");
  });
  updateTopicButtons();
  applyFilters();
}));

readSearchFromUrl({ preserveWhenMissing: true });
readMetadataFiltersFromUrl();

if (gallery) {
  updateCatalogCounts();
  applyFilters();
  hydrateCatalog();
}
