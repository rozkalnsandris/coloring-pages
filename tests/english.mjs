import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";

const file = path => readFileSync(path, "utf8");
const id = "1234567";
const base = "/media/" + id + "/";
const hash = "b".repeat(64);
const pages = suffix => [1, 2].map(n => ({
  preview: base + "preview-" + n + suffix + ".webp",
  print: base + "print-" + n + suffix + ".png",
}));
const en = { title: "Count the apples", thumb: base + "thumb-" + hash + ".webp", pages: pages("-" + hash) };
const source = { id, category: "essen-natur", title: "Äpfel zählen", thumb: base + "thumb.webp", pages: pages(""), translations: { en } };
const early = JSON.stringify(source);
const single = { id, title: "Apfel", thumb: base + "thumb.webp", preview: base + "preview.webp", print: base + "print.png" };
const origin = "https://ausmalwiese.de";
const response = data => ({ ok: true, url: origin + "/catalog.json", json: async () => data });
const ctx = { URL, URLSearchParams, console };
for (const name of ["activity-media", "english-titles", "english"]) runInNewContext(file("js/" + name + ".js"), ctx);
const { localize, read } = ctx.AusmalEnglish;
assert.equal(localize(single), null);
assert.equal(localize({ ...single, translations: { en: { title: "Apple", artwork: "shared" } } }).print, single.print);
assert.equal(localize({ ...single, translations: { en: { title: "Apple" } } }), null);
const variant = { title: "Apple", thumb: en.thumb, preview: base + "preview-" + hash + ".webp", print: base + "print-" + hash + ".png" };
assert.equal(localize({ ...single, translations: { en: variant } }).print, variant.print);
for (const bad of [null, { ...en, thumb: source.thumb }, { ...en, pages: [en.pages[0]] },
  { ...en, pages: [...en.pages].reverse() }, { ...en, pages: source.pages },
  { ...en, thumb: "https://invalid.example/thumb.webp" }]) {
  assert.equal(localize({ ...source, translations: { en: bad } }), null);
}
assert.equal((await read(response([source, source]))).length, 0);
const localized = await read(response([source]));
const basket = await import(pathToFileURL(resolve("en/js/print-basket-selection.mjs")));
assert.deepEqual(basket.expandBasketForExport([id], localized).map(p => p.printUrl), en.pages.map(p => p.print));
assert.equal(JSON.stringify(source), early);
assert.equal(ctx.AusmalEnglishTitles["0254850"], "Dachshund");

// Exercise the actual built detail + print scripts against an in-memory DOM.
function node() {
  return {
    children: [], dataset: {}, classList: { add() {}, remove() {}, toggle() {} },
    setAttribute(k, v) { this[k] = v; }, removeAttribute(k) { delete this[k]; },
    addEventListener(k, fn) { this[k] = fn; }, append(...items) { this.children.push(...items); },
    replaceChildren(...items) { this.children = items; }, querySelectorAll() { return this.children; },
    getContext() { return { clearRect() {}, drawImage() {} }; },
  };
}
async function run(path, rows) {
  const elements = new Map();
  const element = key => {
    if (!elements.has(key)) elements.set(key, node());
    return elements.get(key);
  };
  const location = new URL("/en/" + path + ".html?id=" + id + "&page=2", origin);
  const loaded = [];
  const context = {
    ...ctx, location, window: { location }, document: {
      querySelector: key => ['link[rel="canonical"]', 'meta[name="robots"]'].includes(key) ? null : element(key),
      createElement: node, head: node(),
    },
    Image: class {
      set src(url) { loaded.push(url); this.naturalWidth = 2480; this.naturalHeight = 3508; this.onload(); }
    },
    fetch: async url => {
      assert.equal(url, "/catalog.json");
      return response(rows);
    },
  };
  runInNewContext(file("en/js/" + path + ".js"), context);
  await new Promise(resolve => setImmediate(resolve));
  return { element, loaded, context };
}
const detail = await run("detail", [source]);
assert.equal(detail.element("[data-detail-title]").textContent, en.title);
assert.equal(detail.element("[data-detail-category]").textContent, "Food & nature");
assert.equal(detail.element("[data-detail-preview]").src, en.pages[1].preview);
assert.equal(detail.element("[data-action-png]").href, en.pages[1].print);
assert.equal(detail.element("[data-action-print]").href, "print.html?id=" + id);
assert.equal(detail.context.document.head.children[0].href, origin + "/en/detail.html?id=" + id);
const missing = await run("detail", [single]);
assert.equal(missing.element("[data-action-png]").href, undefined);
assert.equal(missing.context.document.head.children[0].content, "noindex");
const print = await run("print", [source]);
assert.deepEqual(print.loaded.filter(url => url.endsWith(".png")), en.pages.map(p => p.print));
assert.equal(print.element("[data-print-pages]").children.length, 2);
assert.equal((await run("print", [single])).loaded.length, 0);

for (const prefix of ["", "/en"]) {
  const link = node();
  link.href = origin + prefix + "/detail.html";
  const location = new URL(origin + "/detail.html?id=1234567&page=1&topic=herbst#neu");
  runInNewContext(file("js/language.js"), {
    URL, location, window: node(), document: { ...node(),
      querySelector: key => key === "[data-language-link]" ? link : { dataset: { pageIndex: "1" } },
    },
  });
  location.searchParams.set("age", "3-6");
  link.click();
  assert.equal(link.href, origin + prefix + "/detail.html?id=1234567&page=2&topic=herbst&age=3-6#neu");
}

// Translating only part of a pack must not renumber the remaining worksheets.
const { getKitaPackage, resolveKitaPackage } = await import(pathToFileURL(resolve("en/js/kita-packages.mjs")));
const autumn = getKitaPackage("herbst");
const acornId = autumn.activityIds[4];
const partial = resolveKitaPackage(autumn, [{
  id: acornId, title: "Acorn", print: "/media/" + acornId + "/print.png",
}]);
assert.equal(partial.complete, false);
assert.equal(partial.activities[0].position, 5);
assert.match(partial.activities[0].instruction, /assemble the acorn/);

const categories = await read({
  url: origin + "/categories.json",
  json: async () => ({ categories: [{ id: "essen-natur", label: "Essen & Natur" }] }),
});
assert.equal(categories.categories[0].label, "Food & nature");

// Only a matching, complete translation may replace an initial title.
const shared = { ...single, id: "0254850", thumb: "/media/0254850/thumb.webp",
  preview: "/media/0254850/preview.webp", print: "/media/0254850/print.png" };
assert.equal(localize(shared).title, "Dachshund");
assert.equal(localize({ ...shared, translations: { en: null } }), null);
assert.equal(localize({ ...shared, category: "lernen" }), null);
assert.equal(localize({ ...shared, topics: ["zahlen-lernen"] }), null);
