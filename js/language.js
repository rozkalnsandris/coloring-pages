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
