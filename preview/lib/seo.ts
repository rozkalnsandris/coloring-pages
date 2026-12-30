import { readFileSync as read, readdirSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import type { Lang } from "./catalog.ts";

// SEO copy for group (category and topic) pages is reused verbatim from the
// live site's canonical sources instead of being copied into the preview:
// the German landing pages at the repository root carry the page title, the
// keyword H1, the meta description, the hero intro and the editorial guide
// section, and tools/en.json — the same dictionary tools/build_english.py
// renders the English live pages with — carries every English string.
// If a live page or a translation disappears, the preview falls back to its
// generic group heading for that page rather than inventing copy.

export interface SeoText {
  title: string;
  h1: string;
  description: string;
  intro: string;
  guide?: { heading: string; paragraphs: string[] };
}

interface GermanText extends SeoText {
  fullTitle: string;
}

const root = fileURLToPath(new URL("../../", import.meta.url));

// Root pages that are not group landing pages (utility, legal and the
// separately rendered calendar and preschool pages) never contribute copy.
const skip = new Set([
  "detail",
  "print",
  "name",
  "stats",
  "traffic",
  "impressum",
  "datenschutz",
  "index",
  "kalender",
  "kita",
  "kita-herbst",
  "kita-winter",
]);

const entities: Record<string, string> = {
  amp: "&",
  lt: "<",
  gt: ">",
  quot: '"',
  apos: "'",
  nbsp: " ",
  auml: "ä",
  ouml: "ö",
  uuml: "ü",
  Auml: "Ä",
  Ouml: "Ö",
  Uuml: "Ü",
  szlig: "ß",
  ndash: "–",
  mdash: "—",
  hellip: "…",
  laquo: "«",
  raquo: "»",
  bdquo: "„",
  ldquo: "“",
  rdquo: "”",
  sbquo: "‚",
  lsquo: "‘",
  rsquo: "’",
  copy: "©",
  reg: "®",
};

function clean(raw: string | undefined): string | undefined {
  if (!raw) return undefined;
  const text = raw
    .replace(/<[^>]+>/g, " ")
    .replace(/&#x([0-9a-fA-F]+);/g, (_, hex) => String.fromCodePoint(parseInt(hex, 16)))
    .replace(/&#(\d+);/g, (_, dec) => String.fromCodePoint(parseInt(dec, 10)))
    .replace(/&([a-zA-Z]+);/g, (match, name) => entities[name] ?? match)
    .replace(/\s+/g, " ")
    .trim();
  return text || undefined;
}

function extract(html: string): GermanText | undefined {
  const fullTitle = clean(html.match(/<title>([\s\S]*?)<\/title>/)?.[1]);
  const h1 = clean(html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/)?.[1]);
  const description = clean(html.match(/<meta name="description" content="([^"]*)"/)?.[1]);
  const intro = clean(html.match(/hero-copy[\s\S]*?<p>([\s\S]*?)<\/p>/)?.[1]);
  if (!fullTitle || !h1 || !description || !intro) return undefined;
  let guide: SeoText["guide"];
  const section = html.match(
    /<section class="category-more" aria-labelledby="[^"]*guide[^"]*">([\s\S]*?)<\/section>/,
  )?.[1];
  if (section) {
    const heading = clean(section.match(/<h2[^>]*>([\s\S]*?)<\/h2>/)?.[1]);
    const paragraphs = [...section.matchAll(/<p[^>]*>([\s\S]*?)<\/p>/g)]
      .map((match) => clean(match[1]))
      .filter((text): text is string => !!text);
    if (heading && paragraphs.length) guide = { heading, paragraphs };
  }
  return { fullTitle, title: fullTitle.replace(/ \| Ausmalwiese$/, ""), h1, description, intro, guide };
}

function loadGerman(): Map<string, GermanText> {
  const pages = new Map<string, GermanText>();
  for (const name of readdirSync(root)) {
    const match = /^([a-z0-9-]+)\.html$/.exec(name);
    if (!match || skip.has(match[1])) continue;
    const text = extract(read(join(root, name), "utf8"));
    if (text) pages.set(match[1], text);
  }
  return pages;
}

const german = loadGerman();
const dictionary: Record<string, string> = JSON.parse(read(join(root, "tools/en.json"), "utf8"));
const english = new Map<string, SeoText | undefined>();

function translate(de: GermanText): SeoText | undefined {
  const fullTitle = dictionary[de.fullTitle];
  const h1 = dictionary[de.h1];
  const description = dictionary[de.description];
  const intro = dictionary[de.intro];
  if (!fullTitle || !h1 || !description || !intro) return undefined;
  let guide: SeoText["guide"];
  if (de.guide) {
    const heading = dictionary[de.guide.heading];
    const paragraphs = de.guide.paragraphs.map((paragraph) => dictionary[paragraph]);
    if (heading && paragraphs.every((paragraph) => !!paragraph))
      guide = { heading, paragraphs: paragraphs as string[] };
  }
  return { title: fullTitle.replace(/ \| Ausmalwiese$/, ""), h1, description, intro, guide };
}

// Group ids are the German slugs, except the food-and-nature category whose
// live page is essen-natur.html while the catalogue calls it "natur".
export function seoText(lang: Lang, groupId: string): SeoText | undefined {
  const slug = groupId === "natur" ? "essen-natur" : groupId;
  const de = german.get(slug);
  if (!de) return undefined;
  if (lang === "de") return de;
  if (!english.has(slug)) english.set(slug, translate(de));
  return english.get(slug);
}
