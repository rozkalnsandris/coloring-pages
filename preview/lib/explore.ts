import { readFileSync } from 'node:fs';
import { monthName, schedule } from '../assets/dates.mjs';
import { card, esc, ico, translate } from '../assets/shared.mjs';
import { cards, heading } from './gallery.ts';
import type { View } from './catalog.ts';
import { json, shell } from './shell.ts';

const back = (v) =>
  `<a class="path" href="${v.home}">${ico('back', 19)}${translate(v.lang)('Alle Ausmalbilder', 'All coloring pages')}</a>`;
const calendarSource = readFileSync(new URL('../../kalender.html', import.meta.url), 'utf8');
const months = Array.from({ length: 12 }, () => []);
let cursor = -1;
for (const [, type, value] of calendarSource.matchAll(/data-calendar-(month|topic)="([^"]+)"/g)) {
  if (type === 'month') cursor = Number(value) - 1;
  else months[cursor].push(value);
}

export function calendar(v: View): string {
  const { lang } = v,
    t = translate(lang);
  const title = t('Malkalender', 'Coloring calendar');
  const description = t(
    'Finde Malvorlagen für jeden Monat, die Jahreszeiten und die nächsten Feste.',
    'Find printable pictures for every month, season and upcoming celebration.',
  );
  const { year, month, next, moving } = schedule(lang, v.instant);
  const calendarMap = Object.fromEntries(v.topics.map((g) => [g.id, g.href]));
  const htmlFor = (key, n) => {
    const { label, href, members } = v.groups[key];
    if (!members.length)
      return `<section class="monthTopic" data-season="${key}">
      <h3>${esc(label)}</h3><a class="allLink" href="${v.home}">${t('Alle Bilder ansehen', 'Browse all pictures')}${ico('right', 18)}</a>
    </section>`;
    const start = (months.slice(0, n - 1).filter((group) => group.includes(key)).length * 4) % members.length;
    const items = [...members.slice(start), ...members.slice(0, start)].slice(0, 4);
    return `<section class="monthTopic" data-season="${key}">
      <div class="sectionHead"><h3>${esc(label)}</h3>
        <a class="allLink" href="${href}">${t('Alle', 'All')} (${members.length})${ico('right', 18)}</a></div>
      ${cards(lang, items)}
    </section>`;
  };
  return shell(
    v,
    { key: 'kalender', title, description, cover: v.groups[months[month - 1][0]].members[0] },
    `${back(v)}<section class="calendar">
      <h1>${title} <span data-year>${year}</span></h1>
      <p class="lead">${description}</p>
      <h2>${t('Demnächst', 'Coming up')}</h2>
      <div class="events">${next
        .map(
          (event) => `<a href="${calendarMap[event.topic]}">
        <time datetime="${event.date}">${event.label}</time><span>${event.name}</span>${ico('next', 16)}</a>`,
        )
        .join('')}</div>
      <div class="sectionHead"><h2>${t('Monat wählen', 'Pick a month')}</h2>
        <a class="allLink" data-now href="#m${month}">${t('Aktueller Monat', 'This month')}${ico('down', 17)}</a>
      </div>
      <nav class="months" aria-label="${t('Monate', 'Months')}">${months
        .map(
          (_, i) =>
            `<a href="#m${i + 1}" ${month === i + 1 ? 'aria-current="true"' : ''}>${monthName(lang, i + 1)}</a>`,
        )
        .join('')}</nav>
      ${months
        .map((terms, i) => {
          if (!terms.length) throw Error('Empty month');
          const keys = [...Object.keys(moving).filter((k) => moving[k] === i + 1), ...terms];
          return `<section class="monthPanel" id="m${i + 1}" tabindex="-1" ${month === i + 1 ? '' : 'hidden'}>
          <h2>${monthName(lang, i + 1)}</h2>${keys.map((k) => htmlFor(k, i + 1)).join('')}</section>`;
        })
        .join('')}
      <script type="application/json" id="calendar-map">${json(calendarMap)}</script>
    </section>`,
  );
}

const englishSteps = {
  herbst: [
    'Color the autumn picture and describe what you see.',
    'Count the leaves and write down the number.',
    'Match the shapes that are the same.',
    'Trace the letter H, then write it on your own.',
    'With a grown-up’s help, cut out the pieces and put the acorn together.',
  ],
  winter: [
    'Color the penguin and describe what you see.',
    'Count the snowflakes and write down the number.',
    'Match the winter shapes that are the same.',
    'Trace the letter W, then write it on your own.',
    'With a grown-up’s help, cut out the pieces and put the snowman together.',
  ],
};

export function preschool(v: View): string {
  const { lang } = v,
    t = translate(lang);
  const title = t('Ausmalbilder für die Kita', 'Preschool coloring pages');
  const description = t(
    'Kostenlose A4-Vorlagen für den Kita-Alltag. Einzeln oder als Paket mit fünf Aktivitäten ausdrucken.',
    'Free A4 activities for preschool. Print a single sheet or a pack of five activities.',
  );
  return shell(
    v,
    { key: 'kita', title, description, cover: v.examples[0] },
    `${back(v)}
    <h1>${title}</h1><p class="lead">${description}</p>
    <div class="sectionHead">${heading(t('Pakete für 4–6 Jahre', 'Packs for ages 4–6'))}</div>
    <section class="packs">${v.packs
      .map((pack) => {
        const first = v.byId.get(pack.activityIds[0]);
        const name = v.groups[pack.slug].label;
        return `<a href="${v.path('kita/' + pack.slug)}" class="pack ${pack.slug}">
        <img src="${first.thumb}" width="125" height="164" alt="">
        <div><h3>${esc(name)}</h3><span>${t('5 Aktivitäten', '5 activities')}</span>
          <strong>${t('Paket öffnen', 'Open pack')}${ico('right', 17)}</strong></div>
      </a>`;
      })
      .join('')}</section>
    <div class="sectionHead">${heading(t('Einzelne Bilder', 'Individual pictures'))}</div>
    ${cards(lang, v.examples)}
    <div class="load"><a class="primary" href="${v.home}">${t('Alle Bilder ansehen', 'Browse all pictures')}${ico('right', 18)}</a></div>
    <section class="intro"><h2>${t('Für die Gruppenarbeit', 'For group activities')}</h2>
      <p>${t(
        'Sammle mit dem Lesezeichen bis zu fünf Seiten. Ändere die Reihenfolge in der Sammlung und wähle die Anzahl der Kopien im Druckdialog.',
        'Use bookmarks to collect up to five pages. Reorder them in your collection and choose the number of copies in the print dialog.',
      )}</p>
    </section>`,
  );
}

export function preschoolPack(v: View, pack: View['packs'][number]): string {
  const { lang } = v,
    t = translate(lang);
  const list = v.take(pack.activityIds),
    key = 'kita/' + pack.slug;
  const title = v.groups[pack.slug].label + t(' · 5 Kita-Aktivitäten', ' · 5 preschool activities');
  const description = t(pack.description, 'Color, count, match shapes, trace letters and make a craft.');
  const steps = lang === 'de' ? pack.instructions : englishSteps[pack.slug];
  if (steps.length !== list.length) throw Error('Missing preschool instructions');
  return shell(
    v,
    { key, title, description, cover: list[0] },
    `<a class="path" href="${v.path('kita')}">
    ${ico('back', 18)}${t('Zurück zur Kita', 'Back to preschool')}</a>
    <div class="packHead ${pack.slug}"><h1>${esc(title)}</h1>
      <p>${t('Für Kinder von 4 bis 6 Jahren.', 'For ages 4 to 6.')} ${esc(description)}</p>
      <div class="packButtons">
        <button class="primary" data-action="packPrint">${ico('print')}${t('5 Seiten drucken', 'Print 5 pages')}</button>
        <button class="secondary" data-action="packAdd" data-ids="${pack.activityIds.join(',')}">
        ${ico('bookmark')}${t('Zur Sammlung', 'Add to collection')}</button>
      </div>
    </div>
    <section class="related"><div class="sectionHead">${heading(t('So geht’s', 'How to use this pack'))}</div>
      <ol class="steps">${list
        .map(
          (x, i) => `<li>${card(lang, x, i)}
        <p><b>${i + 1}</b>${esc(steps[i])}</p></li>`,
        )
        .join('')}</ol>
    </section>
    <script type="application/json" id="sheets">${json(list.flatMap((x) => x.pages))}</script>`,
  );
}
