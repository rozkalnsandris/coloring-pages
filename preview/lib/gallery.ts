import { HOME_GRID, INITIAL, STEP, card, detailPath, esc, ico, labels, translate } from '../assets/shared.mjs';
import { flight, line } from './art.ts';
import { categoryIcon, topicIcon } from './topic-art.ts';
import { consentPanel, json, modal, shell, urlFor } from './shell.ts';
import { ranking } from './catalog.ts';
import { seoText } from './seo.ts';
import type { Lang, View, ViewItem } from './catalog.ts';

export const icons = {
  tiere: 'animals',
  alphabet: 'letters',
  figuren: 'crown',
  jahreszeiten: 'season',
  natur: 'leaf',
  dinosaurier: 'dino',
  einhoerner: 'unicorn',
  fahrzeuge: 'car',
  winter: 'winter',
  lernen: 'learn',
  weltraum: 'space',
  maerchen: 'castle',
  ausschneiden: 'craft',
  sport: 'sport',
};
export const heading = (title: string) => `<h2>${ico('spark', 28)}${esc(title)}</h2>`;
export const cards = (lang: Lang, items: ViewItem[], eager = false, fallback = false) =>
  `<div class="cards">${items.map((x, i) => card(lang, x, eager ? i : 99, fallback)).join('')}</div>`;
export const groupLink = (g: View['groups'][string]) =>
  `<a class="topicLink" href="${g.href}">${esc(g.label)}<span>${g.members.length}</span></a>`;
const categoryLink = (g: View['groups'][string]) =>
  `<a class="topicLink" href="${g.href}">${categoryIcon(icons[g.id], 26)}${esc(g.label)}<span>${g.members.length}</span></a>`;

function search(v: View, group?: View['groups'][string]) {
  const t = translate(v.lang);
  const placeholder = group
    ? t('Suche in Auswahl …', 'Search here …')
    : t('Dino, Einhorn, Katze …', 'Dino, unicorn, cat …');
  return `<form class="search" role="search" action="${group?.href || v.home}">
    ${ico('search', 23)}<input type="search" inputmode="search" enterkeyhint="search" name="q" maxlength="80"
    autocomplete="off" placeholder="${placeholder}" aria-label="${group ? placeholder : t('Ausmalbilder suchen', 'Find coloring pages')}">
    <button type="button" class="erase" aria-label="${t('Suche löschen', 'Clear search')}" hidden>${ico('close', 18)}</button>
    <button class="primary" type="submit">${t('Suchen', 'Search')}</button>
  </form>`;
}

function topicPicker(v: View): string {
  const t = translate(v.lang);
  const links = v.categories.map(
    (g) =>
      `<a href="${g.href}">${categoryIcon(icons[g.id], 24)}
      <span>${esc(g.label)}</span><small>${g.members.length}</small>${ico('next', 16)}</a>`,
  );
  const total = v.topics.filter((group) => group.members.length).length;
  return modal(
    v.lang,
    'topicPicker',
    t('Thema wählen', 'Choose a topic'),
    `<nav class="pickerRows" aria-label="${t('Kategorien', 'Categories')}">${links.join('')}</nav>
    <a class="secondary" href="${v.path('themen')}">${ico('grid', 19)}
      ${t('Alle ' + total + ' Themen', 'All ' + total + ' topics')}${ico('right', 17)}</a>`,
  );
}

function hero(v: View) {
  const t = translate(v.lang);
  const keys = ['tiere', 'dinosaurier', 'einhoerner', 'fahrzeuge', 'winter', 'lernen'];
  const pills = keys
    .filter((key) => v.groups[key]?.members.length)
    .map((key) => {
      const g = v.groups[key];
      const label = key === 'dinosaurier' ? t('Dinos', 'Dinos') : g.label;
      return `<a class="chip ${icons[key]}" href="${g.href}">${categoryIcon(icons[key], 23)}${esc(label)}</a>`;
    })
    .join('');
  return `<section class="hero">
    <div class="hero-copy"><h1>${t('Kostenlose', 'Free')}<br><span>${t('Ausmalbilder', 'Coloring Pages')}${line}</span></h1>
      <p>${t('Bild wählen, auf A4 drucken und losmalen.', 'Pick a picture, print on A4 and start coloring.')}</p>
    </div>
    ${flight}<img class="fox" src="/assets/fox-640.webp" width="960" height="640" alt="" fetchpriority="high"
      srcset="/assets/fox-320.webp 320w, /assets/fox-640.webp 640w, /assets/fox-960.webp 960w"
      sizes="(max-width:720px) 38vw, (max-width:1180px) 41vw, 460px">
    ${search(v)}
  </section>
  <nav class="topics" aria-label="${t('Themen entdecken', 'Browse topics')}">
    <div class="rowChips">${pills}</div>
    <a class="chip more" data-topics href="${v.path('themen')}" aria-label="${t('Mehr Themen', 'More topics')}">
      <span>${t('Mehr', 'More')}</span>${ico('down', 16)}
    </a>
  </nav>${topicPicker(v)}`;
}

function groupHeader(v, group, number) {
  const t = translate(v.lang);
  const seo = number === 1 ? seoText(v.lang, group.id) : undefined;
  const parent = v.categories.find((g) => v.children(g.id).includes(group));
  const links = v.children(group.id);
  const category = parent ? `<a href="${parent.href}">${esc(parent.label)}</a>${ico('next', 16)}` : '';
  return `<nav class="path" aria-label="${t('Seitenpfad', 'Breadcrumb')}">
    <a href="${v.home}">${ico('back', 18)}${t('Alle Bilder', 'All pictures')}</a>
    ${category}<a href="${v.path('themen')}">${t('Themen', 'Topics')}</a>
  </nav>
  <section class="groupHero">
    <h1>${icons[group.id] ? categoryIcon(icons[group.id], 38) : ''}${esc(seo ? seo.h1 : group.label)}
      ${number > 1 ? ' · ' + labels(v.lang).page(number) : ''}</h1>
    <p>${seo ? esc(seo.intro) : t('Kostenlos ausmalen und auf A4 drucken.', 'Free coloring pages to print on A4.')}</p>
    ${search(v, group)}
  </section>
  ${
    links.length
      ? `<nav class="topicLinks" aria-label="${t('Unterthemen', 'Subtopics')}">
    ${links.slice(0, 5).map(groupLink).join('')}
    ${links.length > 5 ? `<a class="topicLink" href="${v.path('themen')}#${group.id}">${t('Mehr', 'More')} ${ico('next', 15)}</a>` : ''}
  </nav>`
      : ''
  }`;
}

function filters(v, list) {
  const t = translate(v.lang);
  const { age, level } = labels(v.lang);
  const all = t('Alle', 'All');
  function choices(key, legend, label) {
    const values = [...new Set(list.map((x) => x[key]))].sort();
    if (values.length < 2) return '';
    return `<fieldset class="opts"><legend>${legend}</legend>${['', ...values]
      .map(
        (value) =>
          `<label><input type="radio" name="${key}" value="${value}" ${!value ? 'checked' : ''}>
        <span>${value ? label(value) : all}</span></label>`,
      )
      .join('')}</fieldset>`;
  }
  const opts =
    choices('age', t('Alter', 'Age'), age) + choices('level', t('Schwierigkeit', 'Difficulty'), level);
  if (!opts) return '';
  return modal(
    v.lang,
    'filters',
    t('Filter', 'Filters'),
    `<form id="options">
    ${opts}<p class="filterNote" hidden></p>
    <button class="primary" type="submit" aria-live="polite" aria-atomic="true">${t('Bilder anzeigen', 'Show pictures')}</button>
    <button type="button" class="plain" data-action="resetFilters">${t('Filter zurücksetzen', 'Reset filters')}</button>
  </form>`,
  );
}

// Include just enough translated card data to vary the first grid immediately.
// Sample across each category, shifting the sample each day in both languages.
function homePool(v: View) {
  const reserved = new Set([...v.latest, ...v.popular].map((item) => item.id));
  for (const id of Object.values(v.weeks)) reserved.add(id);
  const day = Math.floor(v.instant.getTime() / 86400000);
  const pool = v.categories.flatMap((group) => {
    const choices = group.members.filter((x) => x.category === group.id && !reserved.has(x.id));
    const size = Math.min(12, choices.length);
    return Array.from({ length: size }, (_, i) =>
      choices[(Math.floor((i * choices.length) / size) + day) % choices.length],
    );
  });
  if (pool.length < HOME_GRID) return '';
  const cards = pool.map(({ id, title, thumb, age, level, n }) => ({ id, title, thumb, age, level, n }));
  return `<script type="application/json" id="home-pool">${json(cards)}</script>`;
}

function recentlyAdded(v: View) {
  const t = translate(v.lang);
  const extra = v.latest.length - (INITIAL - HOME_GRID);
  const clock = `<svg class="newClock" width="30" height="30" viewBox="0 0 32 32" fill="none" aria-hidden="true">
    <circle cx="14" cy="18" r="11.5" fill="#ffce55" stroke="#ad5917" stroke-width="1.8"/>
    <circle cx="14" cy="18" r="8.5" fill="#fff7df"/>
    <path d="M14 12v6l4 2" stroke="#523460" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M25 1q.8 5.2 6 6-5.2.8-6 6-.8-5.2-6-6 5.2-.8 6-6" fill="#ff716c"/>
  </svg>`;
  return `<section id="latest" class="smallCards" aria-labelledby="latest-title">
    <div class="sectionHead">
      <h2 id="latest-title">${clock}${t('Neu hinzugefügt', 'Recently added')}</h2>
      <button type="button" class="secondary" aria-controls="latest-cards" aria-expanded="false" hidden>
        <span class="reveal">Details${extra > 0 ? ` <span>+${extra}</span>` : ''}</span>
        <span class="fold">${t('Weniger', 'Show less')}</span>${ico('down', 18)}
      </button>
    </div>
    <div id="latest-cards">${cards(v.lang, v.latest, true)}</div>
  </section>`;
}

function weekly(v: View) {
  const t = translate(v.lang);
  const choices = Object.fromEntries(
    Object.entries(v.weeks).map(([week, id]) => {
      const { thumb, title } = v.byId.get(id);
      return [week, { thumb, title, id }];
    }),
  );
  const pick = Object.values(choices)[0];
  const stamp = new Intl.DateTimeFormat(v.lang, { dateStyle: 'medium', timeZone: 'UTC' }).format(
    new Date(ranking.day),
  );
  const start = pick
    ? `<section id="weekly" class="weekly">
    <a href="${detailPath(v.lang, pick.id)}">
      <img alt="" loading="lazy" src="${pick.thumb}" width="176" height="190">
      <div><h2>${ico('spark', 24)}${t('Bild der Woche', 'Picture of the week')}</h2>
      <h3>${esc(pick.title)}</h3><span>${t('Bild ansehen', 'View picture')}${ico('right', 18)}</span></div>
    </a><script type="application/json" id="weeks">${json(choices)}</script>
  </section>`
    : '';
  return `<div id="features">${start}
    ${
      v.popular.length
        ? `<section class="related smallCards" id="popular">
      <div class="sectionHead">${heading(t('Beliebte Bilder', 'Popular pictures'))}
        <small>${t('Auswahl vom ', 'Picks from ')}${stamp}</small></div>
      ${cards(v.lang, v.popular)}
    </section>`
        : ''
    }
    <section class="intro">
      <h2>${t('Gemeinsam ausmalen', 'Color together')}</h2>
      <p>${t(
        'Wähle ein Bild für den Direktdruck. Mit dem Lesezeichen sammelst du bis zu fünf Seiten und druckst sie zusammen.',
        'Pick a picture to print it right away. Use the bookmark to collect up to five pages and print them together.',
      )}</p>
      <button class="secondary surprise" data-action="random">${ico('dice')}${t('Überrasch mich', 'Surprise me')}</button>
    </section>
  </div>`;
}

export function allTopics(v: View): string {
  const t = translate(v.lang);
  const directoryLink = (group: View['groups'][string]) => {
    const n = group.members.length;
    const unit = n === 1 ? t('Bild', 'picture') : t('Bilder', 'pictures');
    return `<a class="topicLink" href="${group.href}">${topicIcon(group.id)}${esc(group.label)}
      <span>${n} ${unit}</span></a>`;
  };
  const title = t('Alle Themen', 'All topics');
  const description = t(
    'Ausmalbilder nach Thema finden und direkt auf A4 ausdrucken.',
    'Find a coloring page by topic and print it on A4.',
  );
  const categorized = new Set(v.categories.flatMap((g) => v.children(g.id)));
  const other = v.topics.filter((g) => g.members.length && !categorized.has(g));
  return shell(
    v,
    { key: 'themen', title, description },
    `<a class="path" href="${v.home}">${ico('back', 18)}${t('Alle Bilder', 'All pictures')}</a>
    <h1>${title}</h1><nav class="categoryNav" aria-label="${t('Kategorien', 'Categories')}">${v.categories.map(categoryLink).join('')}</nav>
    <div class="topicDirectory">${v.categories
      .map(
        (g) => `<section id="${g.id}">
      <h2><a href="${g.href}">${icons[g.id] ? categoryIcon(icons[g.id], 32) : ''}${esc(g.label)}${ico('right', 20)}</a></h2>
      <div class="gridLinks">${v.children(g.id).map(directoryLink).join('')}</div>
    </section>`,
      )
      .join('')}
      ${
        other.length
          ? `<section><h2>${t('Weitere Themen', 'More topics')}</h2>
      <div class="gridLinks">${other.map(directoryLink).join('')}</div></section>`
          : ''
      }
    </div>`,
  );
}

export function gallery(v: View, key: string = '', number: number = 1): string {
  const { lang } = v,
    t = translate(lang);
  const group = v.groups[key],
    list = group ? group.members : v.homeItems;
  const isHome = !key && number === 1;
  const firstSize = group ? INITIAL : HOME_GRID;
  const seo = group && number === 1 ? seoText(lang, key) : undefined;
  const offset = number === 1 ? 0 : firstSize + (number - 2) * STEP;
  const part = list.slice(offset, offset + (number === 1 ? firstSize : STEP));
  const count = offset + part.length,
    hasNext = count < list.length;
  const sub = number > 1 ? ' · ' + labels(lang).page(number) : '';
  const mainTitle = t(
    'Kostenlose Ausmalbilder für Kinder zum Ausdrucken',
    'Free printable coloring pages for kids',
  );
  const title =
    (seo
      ? seo.title
      : group
        ? group.label + t(' – Ausmalbilder zum Ausdrucken', ' – Printable coloring pages')
        : mainTitle) + sub;
  const description = group
    ? t(
        'Entdecke kostenlose Malvorlagen zum Thema ' +
          group.label +
          '. Öffne die Vorschau, drucke auf A4 oder speichere eine PNG-Datei.',
        'Explore free coloring pages in ' +
          group.label +
          '. Preview a picture, print it on A4 or save a PNG.',
      )
    : t(
        'Entdecke Dinos, Einhörner, Tiere und Fahrzeuge. Kostenlose Ausmalbilder auf A4 drucken oder als PNG speichern. Ohne Anmeldung.',
        'Explore dinosaurs, unicorns, animals and vehicles. Print coloring pages on A4 or save a PNG for free. No account needed.',
      );
  const headingText = group ? labels(lang).results(list.length) : t('Bild auswählen', 'Pick a picture') + sub;
  const guide = seo?.guide
    ? `<section class="intro"><h2>${esc(seo.guide.heading)}</h2>${seo.guide.paragraphs
        .map((paragraph) => `<p>${esc(paragraph)}</p>`)
        .join('')}</section>`
    : '';
  const options = filters(v, list);
  const pool = isHome ? homePool(v) : '';
  const additions = isHome ? recentlyAdded(v) + consentPanel(lang, v.path('datenschutz')) : '';
  const top = group
    ? groupHeader(v, group, number)
    : number === 1
      ? hero(v)
      : `<a href="${v.home}" class="path">${ico('back', 18)}${t('Startseite', 'Home')}</a><h1>${mainTitle}${sub}</h1>${search(v)}`;
  return shell(
    v,
    {
      title,
      description: (seo ? seo.description : description) + sub,
      kind: isHome ? 'home' : 'inside',
      key,
      number,
      cover: isHome ? v.items[0] : part[0],
    },
    `${top}${additions}<section id="gallery" data-group="${key}" data-page="${number}" data-parent="${group?.href || v.home}" aria-labelledby="results">
      <div class="sectionHead"><h2 tabindex="-1" id="results">${ico('spark', 31)}<span>${headingText}</span></h2>
        ${
          options
            ? `<button type="button" data-open="filters" class="filterBtn" aria-haspopup="dialog">
          ${ico('filter', 19)}${t('Filter', 'Filters')}<span></span></button>`
            : ''
        }
      </div>
      <div class="tokens" hidden></div><div class="sr" id="match-count" role="status"></div>
      ${cards(lang, part, !isHome, !!pool)}${pool}
      <div class="nothing" hidden>${ico('search', 29)}<h3>${t('Kein passendes Bild gefunden', 'No matching pictures')}</h3>
        <p data-hint>${t('Ändere deine Suche oder entferne einen Filter.', 'Try another search or remove a filter.')}</p>
        <button data-action="edit" class="primary">${ico('search', 18)}${t('Suche ändern', 'Edit search')}</button>
        <button data-action="clearFilters" class="secondary" hidden>${t('Filter zurücksetzen', 'Reset filters')}</button>
        <a href="${v.home}" class="secondary" data-all>${t('Alle Bilder durchsuchen', 'Search all pictures')}</a>
      </div>
      <div class="load">
        ${number > 1 ? `<a href="${urlFor(lang, { key, number: number - 1 })}" class="plain">${t('Zurück', 'Previous')}</a>` : ''}
        <a data-more class="secondary" href="${hasNext ? urlFor(lang, { key, number: number + 1 }) : v.home}" ${hasNext ? '' : 'hidden'}>
          ${t('Mehr anzeigen', 'Show more')}${ico('down', 18)}</a>
        <small>${count}${t(' von ', ' of ')}${list.length}</small>
      </div>
    </section>${guide}${options}${isHome ? weekly(v) : ''}`,
  );
}
