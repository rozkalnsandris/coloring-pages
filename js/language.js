// The link works without JS on static pages. Use the current URL at activation
// because filters use replaceState and the detail page can change in place.
(() => {
  const link = document.querySelector("[data-language-link]");
  if (!link) return;
  const target = new URL(link.href);
  function update() {
    target.search = location.search;
    target.hash = location.hash;
    const index = document.querySelector("[data-loaded-id]")?.dataset.pageIndex;
    if (index && document.querySelector(".detail-page-thumb")) {
      target.searchParams.set("page", String(Number(index) + 1));
    }
    link.href = target.href;
  }
  update();
  for (const name of ["pointerdown", "focus", "click", "contextmenu"]) {
    link.addEventListener(name, update);
  }
  document.addEventListener("ausmalwiese:page-change", update);
  window.addEventListener("hashchange", update);
  window.addEventListener("popstate", update);

  // Category topics are local filters. Carry one selection across a language
  // switch in this tab without adding a facet to the canonical URL.
  if (!document.body?.dataset.categoryPage) return;
  const key = "ausmalwiese:language-topic:";
  link.addEventListener("click", event => {
    if (event.defaultPrevented || event.button !== 0 || event.ctrlKey || event.metaKey ||
        event.shiftKey || event.altKey) return;
    const topic = document.querySelector("[data-filter-topic]")?.value;
    if (!topic) return;
    try {
      sessionStorage.setItem(key + target.pathname, topic);
    } catch { /* Navigation still works when storage is disabled. */ }
  });

  let topic;
  try {
    topic = sessionStorage.getItem(key + location.pathname);
    if (!topic) return;
    sessionStorage.removeItem(key + location.pathname);
  } catch { return; }

  document.addEventListener("DOMContentLoaded", () => {
    const select = document.querySelector("[data-filter-topic]");
    if (!select) return;
    function restore() {
      if (select.disabled || ![...select.options].some(option => option.value === topic)) return;
      select.value = topic;
      select.dispatchEvent(new Event("change", { bubbles: true }));
    }
    // The catalogue can finish loading before or after DOMContentLoaded.
    if (!select.disabled) return restore();
    const observer = new MutationObserver(() => {
      observer.disconnect();
      restore();
    });
    observer.observe(select, { childList: true });
  }, { once: true });
})();

// Advertise only complete pairs. A missing translation is still reachable
// through the manual switch, but never advertised as a localized result.
document.addEventListener("ausmalwiese:detail-loaded", async ({ detail }) => {
  const catalog = await globalThis.__ausmalCatalogPromise;
  const matches = catalog?.filter(row => row?.id === detail.id);
  if (matches?.length !== 1) return;
  if (document.documentElement.lang === "de" && !globalThis.AusmalEnglish?.localize(matches[0])) return;
  for (const locale of ["de", "en"]) {
    const link = document.createElement("link");
    link.rel = "alternate";
    link.hreflang = locale;
    const prefix = locale === "en" ? "/en" : "";
    link.href = "https://ausmalwiese.de" + prefix + "/detail.html?id=" + encodeURIComponent(detail.id);
    document.head.append(link);
  }
}, { once: true });
