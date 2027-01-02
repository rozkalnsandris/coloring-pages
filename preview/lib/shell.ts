import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { brand } from './art.ts';
import type { Lang, View, ViewItem } from './catalog.ts';
import { localPath } from './catalog.ts';
import { detailPath, esc, ico, root, translate } from '../assets/shared.mjs';
import { protection } from './route.ts';

export const origin = 'https://ausmalwiese.de';
export const font = 'baloo2-latin-vf-26fb4610d4bc976d.woff2';
export const json = (data: unknown): string => JSON.stringify(data).replace(/</g, '\\u003c');

// Browsers can already have an earlier stylesheet under a long edge TTL.
// Change its URL only when the bytes change, once per build.
function stylesheet(name: string): string {
  const bytes = readFileSync(new URL('../assets/' + name, import.meta.url));
  return '/assets/' + name + '?v=' + createHash('sha256').update(bytes).digest('hex').slice(0, 16);
}
const style = stylesheet('style.css');
const basic = stylesheet('basic.css');

export interface PageRef {
  kind?: 'detail' | 'home' | 'inside';
  key?: string;
  number?: number;
  item?: ViewItem;
  cover?: ViewItem;
  group?: string;
  error?: boolean;
  title?: string;
  description?: string;
}

export function urlFor(lang: Lang, page: PageRef): string {
  if (page.item) return detailPath(lang, page.item.id);
  if (page.number > 1) {
    const prefix = page.key ? localPath(lang, page.key) + '/' : root(lang);
    return prefix + (lang === 'de' ? 'seite/' : 'page/') + page.number;
  }
  return localPath(lang, page.key || '');
}

function metadata(v, page) {
  const { lang } = v;
  const title = page.title + ' | Ausmalwiese';
  const canonical = origin + urlFor(lang, page);
  const image = page.item || page.cover || v.items[0];
  const preview = origin + image.pages[0].preview;
  const schema: Record<string, unknown> = {
    '@context': 'https://schema.org',
    '@type': page.item ? 'WebPage' : 'CollectionPage',
    url: canonical,
    name: title,
    description: page.description,
    inLanguage: lang,
    isPartOf: { '@type': 'WebSite', url: origin + '/', name: 'Ausmalwiese' },
    primaryImageOfPage: { '@type': 'ImageObject', contentUrl: preview, name: image.title },
  };
  if (page.item) {
    const group = v.groups[page.group];
    schema.breadcrumb = {
      '@type': 'BreadcrumbList',
      itemListElement: [
        [translate(lang)('Startseite', 'Home'), origin + v.home],
        [group.label, origin + group.href],
        [page.item.title, canonical],
      ].map(([name, item], i) => ({ '@type': 'ListItem', position: i + 1, name, item })),
    };
  }
  return `<meta name="description" content="${esc(page.description)}">
    <link rel="canonical" href="${esc(canonical)}">
    ${['de', 'en', 'x-default'].map((l) => `<link rel="alternate" hreflang="${l}" href="${origin + urlFor(l === 'en' ? 'en' : 'de', page)}">`).join('\n')}
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="Ausmalwiese">
    <meta property="og:title" content="${esc(title)}">
    <meta property="og:description" content="${esc(page.description)}">
    <meta property="og:url" content="${esc(canonical)}">
    <meta property="og:image" content="${preview}">
    <meta property="og:image:alt" content="${esc(image.title)}">
    <script type="application/ld+json">${json(schema)}</script>`;
}

// GoatCounter consent UI, wording 1:1 from the legacy pages (English from
// tools/en.json). The panel and the footer settings button ship on every
// page; assets/analytics.mjs wires them and fails closed when they are
// missing, exactly like js/goatcounter-simple.js did.
export function consentSettings(lang: Lang): string {
  return `<button type="button" class="analyticsSettings" data-analytics-settings hidden>${translate(lang)('Analyse-Einstellungen', 'Analytics settings')}</button>`;
}

export function consentPanel(lang: Lang, privacy: string): string {
  const t = translate(lang);
  return `<section class="analytics-consent" data-analytics-consent hidden role="region"
    aria-labelledby="analytics-consent-title" aria-describedby="analytics-consent-copy">
    <div class="wrap analytics-consent-inner">
      <div>
        <strong id="analytics-consent-title">${t('Optionale Besuchsstatistik', 'Optional visitor statistics')}</strong>
        <p id="analytics-consent-copy">${t(
          'Mit deiner Zustimmung möchten wir mit unserem selbst betriebenen GoatCounter sehen, welche Seiten genutzt werden. Ohne Zustimmung funktioniert Ausmalwiese vollständig und es werden keine Besuchsstatistik-Daten gesendet.',
          'With your permission, we use our own GoatCounter server to see which pages people visit. Without consent, all features still work and we send no visitor statistics.',
        )} <a href="${privacy}">${t('Mehr im Datenschutz', 'Read our privacy policy')}</a>.</p>
      </div>
      <div class="analytics-consent-actions">
        <button type="button" class="secondary" data-analytics-deny>${t('Nur notwendige', 'Essential only')}</button>
        <button type="button" class="primary" data-analytics-allow>${t('Analyse erlauben', 'Allow analytics')}</button>
      </div>
    </div>
  </section>`;
}

function navigation(v, page) {
  const { lang, home, path } = v,
    t = translate(lang);
  const logo = `<a class="brand" href="${home}" aria-label="Ausmalwiese · ${t('Startseite', 'Home')}">${brand}</a>`;
  const gallery = t('Ausmalbilder', 'Coloring pages');
  const topics = t('Alle Themen', 'All topics');
  const calendar = t('Kalender', 'Calendar');
  const kita = t('Für Kitas', 'Preschool');
  const basket = t('Sammlung', 'Collection');
  const menu = t('Menü', 'Menu');
  const languages = t('Sprache', 'Language');
  const choose = (['de', 'en'] as const)
    .map(
      (l) => `<a class="langlink" data-lang="${l}" href="${page.error ? root(l) : urlFor(l, page)}"
    hreflang="${l}" lang="${l}" ${lang === l ? 'aria-current="true"' : ''}>${l === 'de' ? 'Deutsch' : 'English'}${lang === l ? ico('tick', 19) : ''}</a>`,
    )
    .join('');
  const surprise = `<button type="button" class="textbtn surprise" data-action="random">${ico('dice', 20)}${t('Überrasch mich', 'Surprise me')}</button>`;
  const destinations = `<a href="${path('themen')}">${topics}</a><a href="${path('kalender')}">${calendar}</a><a href="${path('kita')}">${kita}</a>`;
  const current =
    page.key === 'impressum' || page.key === 'datenschutz'
      ? ''
      : page.key?.startsWith('kita')
        ? 'kita'
        : page.key === 'kalender'
          ? 'kalender'
          : page.key
            ? 'themen'
            : '';
  const tab = (key, label) =>
    `<a href="${path(key)}" ${current === key ? 'class="mainlink" aria-current="location"' : ''}>${label}</a>`;
  const header = `<a href="#main" class="skip">${t('Zum Inhalt', 'Skip to content')}</a>
    <header><div class="wrap head">${logo}
      <nav class="links" aria-label="${t('Hauptnavigation', 'Main navigation')}">
        ${tab('', gallery)}${tab('themen', t('Themen', 'Topics'))}
        ${tab('kalender', calendar)}${tab('kita', kita)}
      </nav>
      <div class="quick">
        <button class="language" popovertarget="languages" aria-haspopup="dialog" aria-label="${t('DE – Sprache ändern', 'EN – Change language')}">${ico('globe', 19)}${lang.toUpperCase()}${ico('down', 15)}</button>
        ${languagePopover(lang, languages, choose)}
        <button class="collection" data-action="basket" aria-haspopup="dialog" aria-label="${basket}">
          ${ico('bookmark')}<span class="saveLabel">${basket}</span> <span class="count">0</span>
        </button>
        <button aria-haspopup="dialog" class="menu" aria-label="${menu}" data-open="navigation">${ico('menu', 24)}</button>
      </div>
    </div></header>`;
  const mobileDestinations = [
    ['', gallery, 'image'],
    ['themen', topics, 'grid'],
    ['kalender', calendar, 'calendar'],
    ['kita', kita, 'book'],
  ]
    .map(
      ([key, label, icon]) =>
        `<a href="${path(key)}" ${current === key ? 'aria-current="location"' : ''}>
      ${ico(icon, 20)}${label}${ico('next', 16)}</a>`,
    )
    .join('');
  const dialogs =
    modal(
      lang,
      'navigation',
      menu,
      `<nav class="menuList">
    ${mobileDestinations}
    <a href="${home}#weekly">${ico('spark', 20)}${t('Bild der Woche', 'Picture of the week')}</a>
    <a href="${home}#popular">${ico('star', 20)}${t('Beliebte Bilder', 'Popular pictures')}</a>${surprise}
    <button data-action="basket">${ico('bookmark')}${basket}</button>
    </nav>`,
    ) +
    modal(lang, 'basket', basket, '') +
    modal(lang, 'aux', '', '');
  const legal = (key, title) => `<a href="${path(key)}">${title}</a>`;
  const collectionNote = t('Deine Sammlung bleibt in diesem Tab.', 'Your collection is saved in this tab only.');
  const footer = `<footer><div class="wrap foot">${logo}
    <nav aria-label="${t('Entdecken', 'Explore')}">${destinations}</nav>
    <nav aria-label="${languages}">${choose}</nav>
    </div><div class="wrap legal">
      <span>${v.production ? '' : t('Testversion · ', 'Test version · ')}${collectionNote}</span>
      <!--email_off--><a href="mailto:andris@rozkalns.net">${t('Kontakt', 'Contact')}</a><!--/email_off-->
      ${legal('impressum', t('Impressum', 'Legal notice'))}${legal('datenschutz', t('Datenschutz', 'Privacy policy'))}
      ${consentSettings(lang)}
    </div></footer>`;
  // The home gallery renders the same choice inline after its latest pictures.
  const consent = page.kind === 'home' ? '' : consentPanel(lang, path('datenschutz'));
  return { header, footer, dialogs, consent };
}

export function languagePopover(lang: Lang, label: string, choose: string): string {
  return `<div id="languages" popover class="popMenu" role="dialog" aria-labelledby="languages-title">
    <div class="modalHead"><h2 id="languages-title">${esc(label)}</h2>
      <button popovertarget="languages" popovertargetaction="hide" aria-label="${translate(lang)('Schließen', 'Close')}">${ico('close')}</button>
    </div><div class="dialogBody"><div class="menuList">${choose}</div></div>
  </div>`;
}

export function modal(lang: Lang, id: string, label: string, content: string): string {
  return `<dialog id="${id}" aria-labelledby="${id}-title">
    <div class="modalHead"><h2 id="${id}-title">${esc(label)}</h2>
      <button data-close aria-label="${translate(lang)('Schließen', 'Close')}">${ico('close')}</button>
    </div><div class="dialogBody">${content}</div>
  </dialog>`;
}

export function shell(v: View, page: PageRef, content: string): string {
  const { lang } = v;
  const { header, footer, dialogs, consent } = navigation(v, page);
  const t = translate(lang);
  // Opt in before the external stylesheet arrives, including on fast same-origin navigations.
  return `<!doctype html>
<html lang="${lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style media="(prefers-reduced-motion: no-preference)">@view-transition{navigation:auto}</style>
  ${v.production ? '' : '<meta name="robots" content="noindex,nofollow">'}
  <meta name="referrer" content="same-origin">
  <meta name="theme-color" content="#ffffff">
  <title>${esc(page.title)} | Ausmalwiese</title>
  ${page.error ? '' : metadata(v, page)}
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="/assets/fonts/${font}" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="${style}">
  <noscript><link rel="stylesheet" href="${basic}"></noscript>
  ${page.number || page.key === 'themen' ? `<link rel="modulepreload" href="/assets/browse.mjs">
  <link rel="modulepreload" href="/assets/topics.mjs">` : ''}
  <script type="module" src="/assets/app.mjs"></script>
</head>
<body${v.production ? '' : ' data-preview'}>
  ${header}
  <main class="wrap ${page.kind || 'inside'}" id="main" tabindex="-1">
    <noscript><p>${t(
      'Für Suche, Sammlung und Direktdruck bitte JavaScript aktivieren. Alle Bilder und PNG-Dateien sind über Links erreichbar.',
      'Enable JavaScript for search, collections and direct printing. You can still browse all pictures and download PNG files.',
    )}</p></noscript>
    ${content}
  </main>
  ${footer}${dialogs}${consent}
  <div class="notice" role="status" aria-live="polite" aria-atomic="true"></div>
</body>
</html>`;
}

export function missing(v: View): string {
  const t = translate(v.lang);
  const title = t('Seite nicht gefunden', 'Page not found');
  return shell(
    v,
    { error: true, title },
    `<section class="intro"><h1>${title}</h1>
    <p>${t('Der Link führt zu keinem verfügbaren Bild.', 'This link does not lead to an available picture.')}</p>
    <a class="primary" href="${v.home}">${t('Alle Ausmalbilder', 'All coloring pages')}</a></section>`,
  );
}

const escXml = (value: string): string =>
  value.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');

export interface SitemapRef {
  key?: string;
  number?: number;
  item?: { id: string; published?: string; pages?: Array<{ preview: string }> };
}

// One <url> per language, both carrying the full hreflang cluster with
// x-default on the German URL - the same shape as the live sitemap. Detail
// entries also carry the sheet previews as an image sitemap extension
// (Google Search Central, "Image sitemaps"): only image:loc is still read,
// the caption/title tags were deprecated in 2022 and are not emitted.
export function sitemapXml(pages: SitemapRef[]): string {
  const lines = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
  ];
  for (const page of pages) {
    const de = origin + urlFor('de', page as PageRef);
    const en = origin + urlFor('en', page as PageRef);
    const alternates = (
      [
        ['de', de],
        ['en', en],
        ['x-default', de],
      ] as const
    )
      .map(([lang, href]) => `<xhtml:link rel="alternate" hreflang="${lang}" href="${escXml(href)}"/>`)
      .join('');
    // lastmod only from the catalogue's real published_at date; entries
    // without one (the legacy imports) get none - Google asks for accurate
    // dates, never invented ones (Search Central, "Sitemaps" lastmod).
    const lastmod = page.item?.published ? `<lastmod>${page.item.published}</lastmod>` : '';
    const images = (page.item?.pages ?? [])
      .map(
        (sheet) => `<image:image><image:loc>${escXml(origin + sheet.preview)}</image:loc></image:image>`,
      )
      .join('');
    for (const loc of [de, en]) lines.push(`  <url><loc>${escXml(loc)}</loc>${lastmod}${alternates}${images}</url>`);
  }
  lines.push('</urlset>');
  return lines.join('\n') + '\n';
}

export function robotsTxt(production: boolean): string {
  return production
    ? 'User-agent: *\nAllow: /\n\nSitemap: ' + origin + '/sitemap.xml\n'
    : 'User-agent: *\nDisallow: /\n';
}

export function headersTxt(production: boolean): string {
  const entries = (pairs: [string, string][]): string =>
    pairs.map(([k, v]) => '  ' + k + ': ' + v).join('\n');
  if (!production)
    return '/*\n' + entries(Object.entries(protection)) + '\n';
  // Production mirrors the live Pages pilot. Pages merges the Cache-Control
  // values of ALL matching _headers rules, so the /* block carries security
  // headers only and cache lifetimes are listed per path shape. HTML is the
  // version manifest for every asset (an old cached document kept the
  // pre-#717 basket alive in real browsers), so documents - and the
  // unhashed /assets/* files they reference - revalidate on every visit,
  // while /media/* and the content-hashed fonts stay immutable for a year.
  const security = Object.entries(protection).filter(
    ([k]) => k !== 'X-Robots-Tag' && k !== 'Cache-Control',
  );
  const revalidate = 'public, max-age=0, must-revalidate';
  const immutable = 'public, max-age=31536000, immutable';
  const cache: [string, string][] = [
    ['/', revalidate],
    ['/en/', revalidate],
    ['/:page', revalidate],
    ['/en/:page', revalidate],
    ['/kita/*', revalidate],
    ['/en/preschool/*', revalidate],
    ['/seite/:number', revalidate],
    ['/en/page/:number', revalidate],
    ['/:group/seite/:number', revalidate],
    ['/en/:group/page/:number', revalidate],
    ['/media/*', immutable],
    ['/assets/fonts/*', immutable],
    // A single segment excludes /assets/fonts/* from this second cache rule.
    ['/assets/:file', revalidate],
    ['/data/:file', revalidate],
  ];
  // Root registries already inherit revalidation from /:page. Only the
  // sitemap needs to replace that rule with a different lifetime.
  return (
    '/*\n' +
    entries(security) +
    '\n\n' +
    cache.map(([path, value]) => path + '\n  Cache-Control: ' + value).join('\n\n') +
    '\n\n/sitemap.xml\n  ! Cache-Control\n  Cache-Control: public, max-age=3600\n'
  );
}
