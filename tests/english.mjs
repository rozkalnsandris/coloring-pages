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
const titleOnly = localize({ ...single, translations: { en: { title: "Apple" } } });
assert.equal(titleOnly.title, "Apple");
assert.equal(titleOnly.thumb, single.thumb);
assert.equal(titleOnly.preview, single.preview);
assert.equal(titleOnly.print, single.print);
const variant = { title: "Apple", thumb: en.thumb, preview: base + "preview-" + hash + ".webp", print: base + "print-" + hash + ".png" };
assert.equal(localize({ ...single, translations: { en: variant } }).print, variant.print);
const titleOnlyPages = localize({ ...source, translations: { en: { title: "Count the apples", character: "Apples" } } });
assert.equal(titleOnlyPages.title, "Count the apples");
assert.equal(titleOnlyPages.character, "Apples");
assert.equal(titleOnlyPages.thumb, source.thumb);
assert.deepEqual([...titleOnlyPages.pages.map(p => p.print)], [...source.pages.map(p => p.print)]);
assert.deepEqual([...titleOnlyPages.pages.map(p => p.preview)], [...source.pages.map(p => p.preview)]);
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
async function run(path, rows, activityId = id) {
  const elements = new Map();
  const element = key => {
    if (!elements.has(key)) elements.set(key, node());
    return elements.get(key);
  };
  const location = new URL("/en/" + path + ".html?id=" + activityId + "&page=2", origin);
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
  const from = prefix ? "" : "/en";
  const location = new URL(origin + from + "/detail.html?id=2554983&page=1&topic=blockwelt#neu");
  runInNewContext(file("js/language.js"), {
    URL, location, window: node(), document: { ...node(),
      querySelector: key => key === "[data-language-link]" ? link : { dataset: { pageIndex: "4" } },
    },
  });
  location.searchParams.set("age", "3-6");
  link.click();
  assert.equal(link.href, origin + prefix + "/detail.html?id=2554983&page=5&topic=blockwelt&age=3-6#neu");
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

// Use public path shapes without fetching images. Only reviewed activities may
// reuse the German worksheet or the complete set of pages.
function fixture(id, category, count = 1, topics = []) {
  const dir = "/media/" + id + "/";
  const sheets = Array.from({ length: count }, (_, i) => {
    const suffix = count === 1 ? "" : "-" + (i + 1);
    return {
      preview: dir + "preview" + suffix + ".webp",
      print: dir + "print" + suffix + "-a4-safe-" + hash + ".png",
    };
  });
  const row = { id, title: "Test", category, topics, thumb: dir + "thumb.webp", ...sheets[0] };
  return count === 1 ? row : { ...row, pages: sheets };
}

const leaves = fixture("8611574", "jahreszeiten", 1, ["zahlen-lernen"]);
assert.equal(localize(leaves).title, "Count the leaves");
assert.equal(localize({ ...leaves, topics: [] }), null);
assert.equal(localize({ ...leaves, category: "alphabet" }), null);
assert.equal(localize({ ...leaves, preview: leaves.preview.replace(".webp", "-" + hash + ".webp") }), null);
assert.equal(localize({ ...leaves, translations: { en: null } }), null);
assert.equal(localize({ ...leaves, translations: { en: { title: "Leaves", artwork: "shared" } } }).title, "Leaves");
assert.equal(localize(fixture("9372381", "alphabet")).title, "C is for clown and computer");
assert.equal(localize(fixture("6338788", "alphabet")).title, "Y is for yak and yo-yo");
assert.equal(localize(fixture("cp-000008", "alphabet")).title, "German alphabet: A");
const zahl2 = fixture("6828876", "lernen", 3, ["zahlen-lernen"]);
assert.equal(localize(zahl2).title, "Number two: write, count and practice");
const zahl2Hashed = { ...zahl2, pages: zahl2.pages.map((page, i) => i === 2 ? {
  preview: "/media/6828876/preview-3-" + hash + ".webp",
  print: "/media/6828876/print-3-" + hash + ".png",
} : page) };
assert.equal(localize(zahl2Hashed).title, "Number two: write, count and practice");
assert.equal(localize({ ...zahl2Hashed, pages: zahl2Hashed.pages.map((page, i) =>
  i === 0 ? { ...page, preview: "/media/6828876/preview-1-" + hash + ".webp" } : page) })?.title,
  "Number two: write, count and practice");
const lapsa = { id: "lapsa-003", title: "Spielzeug-Fuchs beim Huepfen", category: "tiere",
  topics: ["wildtiere"], thumb: "/media/lapsa-003/thumb.webp",
  preview: "/media/lapsa-003/preview.webp",
  print: "/media/lapsa-003/print-a4-" + hash + ".png" };
assert.equal(localize(lapsa).title, "Jumping toy fox");
assert.equal(localize({ ...lapsa, print: "/media/lapsa-003/print-a4-abc.png" }), null);
assert.equal(localize({ ...lapsa, print: "/media/lapsa-003/print-a4-" + "g".repeat(64) + ".png" }), null);

for (const [activityId, category, size, title] of [
  ["9876845", "tiere", 2, "Cut and paste an owl"],
  ["2554983", "figuren", 5, "Block world adventures – 5 coloring pages"],
  ["kuerbis-gesicht-001", "lernen", 2, "Cut and paste a pumpkin face"],
]) {
  const row = fixture(activityId, category, size);
  const collection = await read(response([row]));
  assert.equal(collection[0].title, title);
  const urls = row.pages.map(p => p.print);
  assert.deepEqual(basket.expandBasketForExport([activityId], collection).map(p => p.printUrl), urls);
  const page = await run("detail", [row], activityId);
  assert.equal(page.element("[data-detail-preview]").src, row.pages[1].preview);
  assert.equal(page.element("[data-detail-preview]").alt, "Preview of " + title + ", page 2");
  assert.equal(page.element("[data-action-png]").href, urls[1]);
  const printed = await run("print", [row], activityId);
  assert.deepEqual(printed.loaded.filter(url => url.endsWith(".png")), urls);
  assert.equal(localize(fixture(activityId, category)), null);
  assert.equal(localize(fixture(activityId, category, size + 1)), null);
  assert.equal(localize({ ...row, pages: row.pages.slice(1) }), null);
  assert.equal(localize({ ...row, pages: [...row.pages].reverse() }), null);
  const overlaid = localize({ ...row, translations: { en: { title } } });
  assert.equal(overlaid.title, title);
  assert.deepEqual([...overlaid.pages.map(p => p.print)], [...urls]);
  assert.equal(localize({ ...row, translations: { en: null } }), null);
}

const autumnRows = await read(response([
  fixture("7297970", "jahreszeiten"), leaves, fixture("4089571", "lernen"),
  fixture("1481910", "alphabet"), fixture("2472924", "lernen"),
]));
const pack = resolveKitaPackage(autumn, autumnRows);
assert.equal(pack.complete, false);
assert.deepEqual(pack.activities.map(a => a.position), [1, 2, 3, 5]);
assert.deepEqual(pack.missingIds, ["1481910"]);
