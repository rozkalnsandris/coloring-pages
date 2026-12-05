const detailRoot = document.querySelector("[data-detail-root]");
const detailTitle = document.querySelector("[data-detail-title]");
const detailCategory = document.querySelector("[data-detail-category]");
const detailTopicNav = document.querySelector("[data-detail-topic-nav]");
const detailTopicLinks = document.querySelector("[data-detail-topic-links]");
const detailCharacter = document.querySelector("[data-detail-character]");
const detailAge = document.querySelector("[data-detail-age]");
const detailDifficulty = document.querySelector("[data-detail-difficulty]");
const detailPagesBadge = document.querySelector("[data-detail-pages]");
const detailDescription = document.querySelector("[data-detail-description]");
const detailPreview = document.querySelector("[data-detail-preview]");
const detailPlaceholder = document.querySelector("[data-detail-placeholder]");
const pageSwitcher = document.querySelector("[data-detail-page-switcher]");
const printLink = document.querySelector("[data-action-print]");
const printLabel = document.querySelector("[data-action-print-label]");
const pngLink = document.querySelector("[data-action-png]");
const pngLabel = document.querySelector("[data-action-png-label]");
const likeButton=document.querySelector("[data-action-like]");
const likeLabel=document.querySelector("[data-action-like-label]");
const likeCount=document.querySelector("[data-action-like-count]");
const likeStatus=document.querySelector("[data-like-status]");
const likeRetryWrap=document.querySelector("[data-like-retry-wrap]");
const likeRetryButton=document.querySelector("[data-like-retry]");
const relatedSection=document.querySelector("[data-related-section]");
const relatedGrid=document.querySelector("[data-related-grid]");
const RELATED_LIMIT=6;
const PRINT_PREP_TIMEOUT_MS=8000;
let activePrintSession=null;
let loadedEntryId="";

const DETAIL_CATEGORY_LABELS = {
  rettungshunde: "Rettungshunde",
  tiere: "Tiere",
  fahrzeuge: "Fahrzeuge",
  alphabet: "Alphabet",
  lernen: "Lernen",
  figuren: "Figuren & Helden",
  jahreszeiten: "Jahreszeiten & Feste",
  seasonal: "Jahreszeiten",
};

const DETAIL_DIFFICULTY_LABELS = {
  easy: "Einfach",
  normal: "Mittel",
  detailed: "Detailliert",
};

const DETAIL_CATEGORY_ROUTES = Object.freeze({
  tiere: "/tiere",
  fahrzeuge: "/fahrzeuge",
  alphabet: "/alphabet",
  lernen: "/lernen",
  figuren: "/figuren",
  jahreszeiten: "/jahreszeiten",
  seasonal: "/jahreszeiten",
  "essen-natur": "/essen-natur",
});

function detailCategoryHref(categoryId) {
  const id = String(categoryId || "").trim().toLocaleLowerCase("de");
  const campaign = new URLSearchParams(window.location.search).get("campaign");
  const route = DETAIL_CATEGORY_ROUTES[id];
  if (route) return campaign === "dortmund-01" ? route + "?campaign=dortmund-01" : route;
  if (/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id)) {
    const params = new URLSearchParams({ category: id });
    if (campaign === "dortmund-01") params.set("campaign", campaign);
    return "index.html?" + params.toString() + "#neu";
  }
  return "index.html#kategorien";
}

function setAction(link, href) {
  if (!link) return;
  if (href) {
    link.href = href;
    link.removeAttribute("aria-disabled");
    link.classList.remove("is-disabled");
  } else {
    link.removeAttribute("href");
    link.setAttribute("aria-disabled", "true");
    link.classList.add("is-disabled");
  }
}

function entryPages(entry) {
  if (Array.isArray(entry.pages) && entry.pages.length > 0) {
    const pages = entry.pages.map((page) => ({
      preview: typeof page?.preview === "string" ? page.preview : "",
      print: typeof page?.print === "string" ? page.print : "",
    }));
    return pages.some((page) => !page.preview && !page.print) ? [] : pages;
  }

  if (entry.preview || entry.print) {
    return [{
      preview: typeof entry.preview === "string" ? entry.preview : "",
      print: typeof entry.print === "string" ? entry.print : "",
    }];
  }
  return [];
}


function relatedTopicIds(entry) {
  if (!Array.isArray(entry?.topics)) return [];
  return [...new Set(
    entry.topics
      .map((value) => String(value || "").trim().toLocaleLowerCase("de"))
      .filter(Boolean)
  )];
}

function detailTopicHref(topicId) {
  const params = new URLSearchParams({ topic: String(topicId || "") });
  const campaign = new URLSearchParams(window.location.search).get("campaign");
  if (campaign === "dortmund-01") params.set("campaign", campaign);
  return `index.html?${params.toString()}#neu`;
}

function parseDetailTopicRegistry(payload) {
  if (payload?.schema !== "rozkalns.coloring-pages.topics.v2" ||
      !Number.isInteger(payload.revision) || payload.revision < 1 ||
      !Array.isArray(payload.topics) || payload.topics.length < 1 || payload.topics.length > 128) {
    return new Map();
  }

  const topics = new Map();
  for (const topic of payload.topics) {
    if (!topic || typeof topic.id !== "string" ||
        !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(topic.id) ||
        topics.has(topic.id) ||
        typeof topic.label !== "string" || !topic.label.trim() ||
        typeof topic.icon !== "string") {
      return new Map();
    }
    topics.set(topic.id, {
      id: topic.id,
      label: topic.label.trim(),
      icon: topic.icon,
    });
  }
  return topics;
}

async function loadDetailTopicRegistry() {
  try {
    const response = await fetch("/topics.json", { cache: "no-store" });
    if (!response.ok) return new Map();
    return parseDetailTopicRegistry(await response.json());
  } catch {
    return new Map();
  }
}

function resolvedDetailTopics(entry, registry) {
  if (!(registry instanceof Map)) return [];
  return relatedTopicIds(entry)
    .map((topicId) => registry.get(topicId))
    .filter(Boolean);
}

function createDetailTopicLink(topic) {
  const link = document.createElement("a");
  link.className = "detail-topic-link";
  link.href = detailTopicHref(topic.id);
  link.dataset.topicId = topic.id;
  link.textContent = topic.icon ? `${topic.icon} ${topic.label}` : topic.label;
  link.setAttribute("aria-label", `${topic.label} – weitere Malvorlagen anzeigen`);
  return link;
}

function renderDetailTopics(entry, registry) {
  const topics = resolvedDetailTopics(entry, registry);
  if (detailTopicLinks) detailTopicLinks.replaceChildren(...topics.map(createDetailTopicLink));
  if (detailTopicNav) detailTopicNav.hidden = topics.length === 0;
}

function relatedCandidate(entry, currentId) {
  return Boolean(
    entry &&
    entry.id &&
    String(entry.id) !== String(currentId) &&
    entry.title &&
    entry.thumb &&
    entry.hidden !== true &&
    entry.visible !== false &&
    entryPages(entry).length > 0
  );
}

function selectRelatedEntries(current, catalog, limit = RELATED_LIMIT) {
  if (!current || !Array.isArray(catalog) || limit <= 0) return [];

  const currentTopics = new Set(relatedTopicIds(current));
  const seen = new Set();
  const ranked = [];

  catalog.forEach((entry, index) => {
    if (!relatedCandidate(entry, current.id)) return;
    const id = String(entry.id);
    if (seen.has(id)) return;
    seen.add(id);

    const sharedTopics = relatedTopicIds(entry)
      .reduce((count, topicId) => count + (currentTopics.has(topicId) ? 1 : 0), 0);
    const sameCategory = Boolean(current.category && entry.category === current.category);
    if (!sharedTopics && !sameCategory) return;

    ranked.push({ entry, index, sharedTopics });
  });

  ranked.sort((a, b) => {
    const aGroup = a.sharedTopics > 0 ? 0 : 1;
    const bGroup = b.sharedTopics > 0 ? 0 : 1;
    return aGroup - bGroup ||
      b.sharedTopics - a.sharedTopics ||
      a.index - b.index ||
      String(a.entry.id).localeCompare(String(b.entry.id), "de");
  });

  return ranked.slice(0, limit).map(({ entry }) => entry);
}

function relatedDetailHref(id) {
  const params = new URLSearchParams({ id: String(id) });
  const campaign = new URLSearchParams(window.location.search).get("campaign");
  if (campaign === "dortmund-01") params.set("campaign", campaign);
  return `detail.html?${params.toString()}`;
}

function renderRelatedEntries(current, catalog) {
  if (!relatedSection || !relatedGrid) return;
  const entries = selectRelatedEntries(current, catalog);
  relatedGrid.replaceChildren();

  if (!entries.length) {
    if (relatedSection) relatedSection.hidden = true;
    return;
  }

  const fragment = document.createDocumentFragment();
  entries.forEach((entry) => {
    const card = document.createElement("article");
    card.className = "detail-related-card";

    const link = document.createElement("a");
    link.href = relatedDetailHref(entry.id);
    link.setAttribute("aria-label", `${entry.title} ansehen`);

    const image = document.createElement("img");
    image.src = entry.thumb;
    image.alt = `${entry.title} – Malvorlage`;
    image.loading = "lazy";
    image.decoding = "async";
    image.width = 320;
    image.height = 240;

    const heading = document.createElement("h3");
    heading.textContent = entry.title;

    link.append(image, heading);
    card.append(link);
    fragment.append(card);
  });

  relatedGrid.append(fragment);
  relatedSection.hidden = false;
}

function selectPage(entry, pages, pageIndex) {
  const page = pages[pageIndex];
  if (!page) return;
  detailRoot?.setAttribute("data-page-index", String(pageIndex));
  if (typeof CustomEvent === "function" && typeof document.dispatchEvent === "function") document.dispatchEvent(new CustomEvent("ausmalwiese:page-change", { detail: { index: pageIndex } }));

  const previewUrl = page.preview || page.print;
  if (detailPreview && previewUrl) {
    detailPreview.src = previewUrl;
    detailPreview.alt = pages.length > 1
      ? `Vorschau: ${entry.title}, Seite ${pageIndex + 1}`
      : `Vorschau: ${entry.title}`;
    detailPreview.hidden = false;
    if (detailPlaceholder) detailPlaceholder.hidden = true;
  }

  setAction(pngLink, page.print);
  if (pngLabel) {
    pngLabel.textContent = pages.length > 1
      ? `PNG Seite ${pageIndex + 1} herunterladen`
      : "PNG herunterladen";
  }

  pageSwitcher?.querySelectorAll("[data-page-index]").forEach((button) => {
    const selected = Number(button.dataset.pageIndex) === pageIndex;
    button.classList.toggle("is-active", selected);
    button.setAttribute("aria-pressed", String(selected));
  });
}

function renderPageSwitcher(entry, pages) {
  if (!pageSwitcher) return;
  pageSwitcher.replaceChildren();

  if (pages.length <= 1) {
    pageSwitcher.hidden = true;
    return;
  }

  pages.forEach((page, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "detail-page-thumb";
    button.dataset.pageIndex = String(index);
    button.setAttribute("aria-pressed", String(index === 0));
    button.setAttribute("aria-label", `Seite ${index + 1} anzeigen`);

    const image = document.createElement("img");
    image.src = page.preview || page.print;
    image.alt = "";
    image.loading = "lazy";

    const label = document.createElement("span");
    label.textContent = `Seite ${index + 1}`;

    button.append(image, label);
    button.addEventListener("click", () => selectPage(entry, pages, index));
    pageSwitcher.append(button);
  });

  pageSwitcher.hidden = false;
}

function setPrintBusy(busy) {
  if (!printLink) return;
  if (busy) {
    printLink.setAttribute("aria-disabled", "true");
    printLink.setAttribute("aria-busy", "true");
    printLink.classList.add("is-disabled");
    return;
  }
  printLink.removeAttribute("aria-busy");
  if (printLink.getAttribute("href")) {
    printLink.removeAttribute("aria-disabled");
    printLink.classList.remove("is-disabled");
  }
}

function setPrintFeedback(message = "", fallbackHref = "") {
  const printStatus = document.querySelector("[data-print-status]");
  const fallbackWrap = document.querySelector("[data-print-fallback-wrap]");
  const fallbackLink = document.querySelector("[data-print-fallback]");
  if (printStatus) {
    printStatus.textContent = message;
    printStatus.hidden = !message;
  }
  if (fallbackLink && fallbackHref) fallbackLink.href = fallbackHref;
  if (fallbackWrap) fallbackWrap.hidden = !fallbackHref;
}

function startHtmlPrint(href) {
  activePrintSession?.cleanup();

  const printUrl = new URL(href, window.location.href);
  printUrl.searchParams.set("embedded", "1");

  const frame = document.createElement("iframe");
  frame.title = "Druckansicht";
  frame.tabIndex = -1;
  frame.setAttribute("aria-hidden", "true");
  frame.style.position = "fixed";
  frame.style.width = "1px";
  frame.style.height = "1px";
  frame.style.right = "0";
  frame.style.bottom = "0";
  frame.style.border = "0";
  frame.style.opacity = "0";
  frame.style.pointerEvents = "none";

  let printWindow = null;
  let cleaned = false;
  let timeoutId = null;

  setPrintBusy(true);
  setPrintFeedback("Druckansicht wird vorbereitet …");

  function cleanup({ preserveFeedback = false } = {}) {
    if (cleaned) return;
    cleaned = true;
    if (timeoutId !== null) window.clearTimeout(timeoutId);
    window.removeEventListener("message", handleMessage);
    printWindow?.removeEventListener("afterprint", cleanup);
    frame.remove();
    if (activePrintSession?.frame === frame) activePrintSession = null;
    setPrintBusy(false);
    if (!preserveFeedback) setPrintFeedback();
  }

  function showFallback(message) {
    cleanup({ preserveFeedback: true });
    setPrintFeedback(message, href);
  }

  function handleMessage(event) {
    if (event.origin !== window.location.origin || event.source !== frame.contentWindow) return;
    if (!event.data || typeof event.data !== "object") return;

    if (event.data.type === "coloring-pages-print-error") {
      showFallback("Die Druckansicht konnte nicht vorbereitet werden. Öffne sie direkt oder lade die PNG-Datei herunter.");
      return;
    }

    if (event.data.type !== "coloring-pages-print-ready") return;

    printWindow = frame.contentWindow;
    if (!printWindow) {
      showFallback("Die Druckansicht konnte nicht geöffnet werden. Öffne sie direkt oder lade die PNG-Datei herunter.");
      return;
    }

    if (timeoutId !== null) window.clearTimeout(timeoutId);
    timeoutId = null;
    window.removeEventListener("message", handleMessage);
    printWindow.addEventListener("afterprint", cleanup, { once: true });
    setPrintFeedback("Druckdialog wird geöffnet …");

    try {
      printWindow.focus();
      printWindow.print();
    } catch {
      showFallback("Der Druckdialog konnte nicht geöffnet werden. Öffne die Druckansicht direkt oder lade die PNG-Datei herunter.");
    }
  }

  timeoutId = window.setTimeout(() => {
    showFallback("Die Druckansicht braucht länger als erwartet. Öffne sie direkt oder lade die PNG-Datei herunter.");
  }, PRINT_PREP_TIMEOUT_MS);

  window.addEventListener("message", handleMessage);
  frame.src = printUrl.toString();
  activePrintSession = { frame, cleanup };
  document.body.append(frame);
}

printLink?.addEventListener("click",(event)=>{
  if (!printLink.href) return;
  if (printLink.getAttribute("aria-disabled")==="true") {
    event.preventDefault();
    return;
  }
  event.preventDefault();
  try {
    if (loadedEntryId) window.ColoringStats?.trackPrint?.(loadedEntryId);
  } catch {
    // Printing is independent of telemetry, including a synchronous client error.
  }
  startHtmlPrint(printLink.href);
});
function renderLikeState(data) {
  if (!likeButton) return;
  const liked=data?.reacted===true;
  likeButton.classList.toggle("is-liked",liked);
  likeButton.setAttribute("aria-pressed",String(liked));
  if (likeLabel) likeLabel.textContent=liked ? "Danke!" : "Gefällt mir";
  if (likeCount) likeCount.textContent=String(Number(data?.like_count||0));
}
let likeAttempted=false;
async function hydrateLikeState(pageId) {
  if (!likeButton || likeAttempted) return;
  // Read only the total. A failed read can safely be retried before any reaction.
  likeButton.disabled=true;
  if (likeRetryWrap) likeRetryWrap.hidden=true;
  if (likeRetryButton) likeRetryButton.disabled=true;
  if (likeStatus) {
    likeStatus.textContent="";
    likeStatus.hidden=true;
  }
  try {
    if (!window.ColoringStats?.getPage) throw new Error("Like status unavailable");
    const data=await window.ColoringStats.getPage(pageId);
    renderLikeState({...data,reacted:false});
    likeButton.disabled=false;
    likeButton.classList.remove("is-disabled");
  } catch {
    if (likeStatus) {
      likeStatus.textContent = "Gefällt mir ist gerade nicht verfügbar.";
      likeStatus.hidden = false;
    }
    if (likeRetryWrap) likeRetryWrap.hidden=false;
    if (likeRetryButton) likeRetryButton.disabled=false;
  }
}
likeRetryButton?.addEventListener("click", () => {
  if (!loadedEntryId || likeRetryButton.disabled) return;
  return hydrateLikeState(loadedEntryId);
});
likeButton?.addEventListener("click",async()=>{
  if (!loadedEntryId || likeButton.disabled || likeAttempted || !window.ColoringStats?.addLike) return;
  likeAttempted=true;
  if (likeStatus) {
    likeStatus.textContent = "";
    likeStatus.hidden = true;
  }
  likeButton.disabled=true;
  try {
    renderLikeState(await window.ColoringStats.addLike(loadedEntryId));
  } catch {
    if (likeStatus) {
      likeStatus.textContent = "Dein Herz konnte nicht bestätigt werden.";
      likeStatus.hidden = false;
    }
  }
  // Keep disabled after success or uncertainty. Reload starts a new page view.
});

function markMissingDetailNoindex() {
  // No ID or a confirmed absent ID is excluded; a failed catalog fetch is not proof.
  let robots = document.querySelector('meta[name="robots"]');
  if (!robots) {
    robots = document.createElement("meta");
    robots.setAttribute("name", "robots");
    document.head.append(robots);
  }
  robots.setAttribute("content", "noindex");
}

function addVerifiedDetailCanonical(id) {
  // The shared HTML shell cannot know which catalogue ID it represents.
  // Only an existing, renderable activity gets a canonical URL.
  if (document.querySelector('link[rel="canonical"]')) return;
  const link = document.createElement("link");
  link.setAttribute("rel", "canonical");
  link.setAttribute("href", `https://ausmalwiese.de/detail.html?id=${encodeURIComponent(id)}`);
  document.head.append(link);
}

async function loadDetail() {
  const id = new URLSearchParams(window.location.search).get("id");

  try {
    if (!id) {
      markMissingDetailNoindex();
      throw new Error("ID unavailable");
    }
    if (!globalThis.__ausmalCatalogPromise) {
      globalThis.__ausmalCatalogPromise = (async () => {
        const response = await fetch("catalog.json", { cache: "no-store" });
        if (!response.ok) throw new Error("catalog unavailable");
        const payload = await response.json();
        if (!Array.isArray(payload)) throw new Error("invalid catalog");
        return payload;
      })().catch((error) => {
        globalThis.__ausmalCatalogPromise = null;
        throw error;
      });
    }
    const catalog = await globalThis.__ausmalCatalogPromise;

    const entry = catalog.find((item) => item && item.id === id);
    if (!entry) {
      markMissingDetailNoindex();
      throw new Error("entry unavailable");
    }

    const pages = entryPages(entry);
    if (!pages.length) throw new Error("pages unavailable");
    const categoryLabel = DETAIL_CATEGORY_LABELS[entry.category] || entry.category;
    const difficultyLabel = DETAIL_DIFFICULTY_LABELS[entry.difficulty] || entry.difficulty;

    document.title = `${entry.title} | Ausmalwiese`;
    addVerifiedDetailCanonical(entry.id);
    const metaDescription = document.querySelector('meta[name="description"]');
    if (metaDescription) {
      const summary = pages.length > 1
        ? `kostenlose Malaktivität mit ${pages.length} A4-Seiten`
        : "kostenlose A4-Malvorlage";
      metaDescription.setAttribute(
        "content",
        `${entry.title} – ${summary} für Kinder. Als PNG herunterladen oder direkt ausdrucken.`
      );
    }
    detailRoot?.setAttribute("data-loaded-id",entry.id);
    loadedEntryId=entry.id;
    try {
      window.GoatCounterSimple?.detail?.(entry.id, entry.title);
    } catch {
      // Optional GoatCounter integration is isolated from detail rendering.
    }
    try {
      window.ColoringStats?.trackView?.(entry.id);
    } catch {
      // Optional view telemetry must never block the preview or A4 printing.
    }
    if (detailTitle) detailTitle.textContent = entry.title;
    const detailBadges = document.querySelector(".detail-badges");
    if (detailBadges) detailBadges.hidden = false;
    if (detailCategory) detailCategory.textContent = categoryLabel;
    if (detailCharacter) {
      const character = typeof entry.character === "string" ? entry.character.trim() : "";
      // Do not repeat a character label that already appears in the title.
      const repeatsTitle = Boolean(character) &&
        entry.title.toLocaleLowerCase("de").includes(character.toLocaleLowerCase("de"));
      detailCharacter.textContent = character;
      detailCharacter.hidden = !character || repeatsTitle;
    }
    if (detailAge) {
      detailAge.textContent = `${entry.age} Jahre`;
      detailAge.classList.toggle("age-older", entry.age === "4-8");
    }
    if (detailDifficulty) {
      detailDifficulty.textContent = difficultyLabel;
      detailDifficulty.className = entry.difficulty === "easy" ? "easy" : entry.difficulty === "detailed" ? "detailed" : "medium";
    }
    if (detailPagesBadge) {
      detailPagesBadge.textContent = `${pages.length} Seiten`;
      detailPagesBadge.hidden = pages.length <= 1;
    }
    if (detailDescription) {
      detailDescription.textContent = pages.length > 1
        ? `Diese Aktivität „${entry.title}“ besteht aus ${pages.length} A4-Seiten. Mit A4 drucken werden alle Seiten in einem Druckvorgang geöffnet; PNG kannst du seitenweise herunterladen.`
        : `Diese Malvorlage „${entry.title}“ ist für den A4-Druck vorbereitet und kann direkt gedruckt oder als PNG heruntergeladen werden.`;
    }

    const breadcrumbCurrent = document.querySelector("[data-breadcrumb-current]");
    if (breadcrumbCurrent) breadcrumbCurrent.textContent = entry.title;

    const breadcrumbCategory = document.querySelector("[data-breadcrumb-category]");
    if (breadcrumbCategory) {
      breadcrumbCategory.textContent = categoryLabel;
      breadcrumbCategory.href = detailCategoryHref(entry.category);
    }

    void loadDetailTopicRegistry().then((registry) => renderDetailTopics(entry, registry));

    const requestedPage = new URLSearchParams(window.location.search).get("page");
    const requestedNumber = /^\d{1,2}$/.test(requestedPage || "") ? Number(requestedPage) : 0;
    const initialIndex = requestedNumber >= 1 && requestedNumber <= pages.length ? requestedNumber - 1 : 0;
    renderPageSwitcher(entry, pages);
    if (pages.length) selectPage(entry, pages, initialIndex);

    const allPrintable = pages.length > 0 && pages.every((page) => page.print);
    setAction(printLink, allPrintable ? `print.html?id=${encodeURIComponent(entry.id)}` : "");
    if (printLabel) {
      printLabel.textContent=pages.length>1 ? `A4 drucken (${pages.length} Seiten)` : "A4 drucken";
    }
    try {
      if (typeof relatedSection !== "undefined" && typeof relatedGrid !== "undefined") {
        renderRelatedEntries(entry, catalog);
      }
    } catch {
      if (typeof relatedSection !== "undefined" && relatedSection) relatedSection.hidden = true;
    }
    if (typeof CustomEvent === "function" && typeof document.dispatchEvent === "function") document.dispatchEvent(new CustomEvent("ausmalwiese:detail-loaded", { detail: { id: entry.id } }));
    await hydrateLikeState(entry.id);
  } catch {
    const message = "Diese Malvorlage ist gerade nicht verfügbar. Bitte versuche es später erneut oder wähle ein anderes Motiv aus der Übersicht.";
    if (detailTitle) detailTitle.textContent = "Malvorlage nicht verfügbar";
    if (detailDescription) detailDescription.textContent = message;
    const status = document.querySelector("[data-detail-status]");
    if (status) status.textContent = message;
  }
}

loadDetail();
