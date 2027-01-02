import { RELATED, esc, ico, labels, otherPictures, saveButton, translate } from '../assets/shared.mjs';
import { categoryIcon } from './topic-art.ts';
import type { View, ViewItem } from './catalog.ts';
import { cards, heading, icons } from './gallery.ts';
import { json, shell } from './shell.ts';

function idea(lang, item) {
  const t = translate(lang);
  if (lang === 'en' && item.category === 'alphabet') {
    return 'This worksheet teaches the German alphabet. The original German words stay on the printed page.';
  }
  if (item.idea) return item.idea;
  if (item.topics.includes('ausschneiden'))
    return t(
      'Male die Teile zuerst aus und schneide sie dann zusammen mit einem Erwachsenen aus.',
      'Color the pieces first, then ask a grown-up to help cut them out.',
    );
  if (item.topics.includes('zahlen-lernen'))
    return t(
      'Zähle die Dinge auf dem Blatt laut. Kannst du die gleiche Zahl mit den Fingern zeigen?',
      'Count the objects on the page out loud. Can you show the same number on your fingers?',
    );
  if (item.category === 'alphabet')
    return t(
      'Sprich den Buchstaben laut. Welche anderen Wörter mit diesem Anfangsbuchstaben kennst du?',
      'Say the letter aloud. What other words start with this letter?',
    );
  if (item.topics.includes('dinosaurier'))
    return t(
      'Wie heißt dein Dino? Male ihn in zwei Farben aus und zeichne seine Fußspuren dazu.',
      'What is your dinosaur’s name? Give it two colors and draw its footprints.',
    );
  if (item.n > 1)
    return t(
      'Mit einem Klick druckst du alle Seiten. Für eine einzelne PNG-Datei wähle die passende Vorschau aus.',
      'Print all pages together, or select a page in the preview to save just that PNG.',
    );
  const prompts: [string, string][] = [
    [
      'Welche drei Farben passen zu deinem Bild? Fang mit der hellsten an.',
      'Which three colors would you pick for this picture? Start with the lightest one.',
    ],
    [
      'Erfinde eine kleine Geschichte zu deinem Bild. Was passiert als Nächstes?',
      'Make up a short story about your picture. What happens next?',
    ],
    [
      'Gestalte den Hintergrund mit kleinen Punkten, Sternen oder Streifen.',
      'Try adding dots, stars or stripes to the background.',
    ],
    [
      'Male das Bild zweimal aus, einmal mit warmen und einmal mit kühlen Farben.',
      'Try coloring two copies, one in warm colors and one in cool colors.',
    ],
    [
      'Wo passt deine Lieblingsfarbe am besten hin? Beginne dort und male dann den Rest.',
      'Where would your favorite color look best? Start there and fill in the rest.',
    ],
  ];
  return t(...prompts[[...item.id].reduce((n, c) => n + c.charCodeAt(0), 0) % prompts.length]);
}

export function detail(v: View, item: ViewItem): string {
  const { lang } = v,
    t = translate(lang);
  const { age, level, count, page } = labels(lang);
  const { id, n, pages } = item;
  const key = item.topics.includes('ausschneiden') ? 'ausschneiden' : item.topics[0] || item.category;
  const group = v.groups[key];
  const topic = esc(group.label),
    title = esc(item.title),
    story = idea(lang, item);
  const alt = esc(t('Malvorlage – ', 'Coloring sheet – ') + item.title);
  const pageTitle = item.title + t(' – Ausmalbild zum Ausdrucken', ' – Printable coloring page');
  const description =
    item.title +
    ' · ' +
    age(item.age) +
    ' · ' +
    count(n) +
    '. ' +
    story +
    t(' Kostenlos auf A4 drucken oder als PNG speichern.', ' Print free on A4 or save as a PNG.');
  const label = t('Auf A4 drucken', 'Print on A4') + (n > 1 ? ' · ' + count(n) : '');
  const download = n === 1 ? t('PNG herunterladen', 'Download PNG') : 'PNG · ' + page(1);
  const share = t('Teilen', 'Share');
  const nav = `<nav class="crumb" aria-label="${t('Seitenpfad', 'Breadcrumb')}">
    <a class="plain goBack" href="${group.href}" data-return>${ico('back', 19)}${t('Zurück zur Auswahl', 'Back to results')}</a>
    <span class="trail"><a href="${v.home}">${t('Startseite', 'Home')}</a>${ico('next', 16)}
      <a class="parent" href="${group.href}">${topic}</a>${ico('next', 16)}<span aria-current="page">${title}</span></span>
  </nav>`;
  const switches =
    n > 1
      ? `<div class="pagetabs" role="group" aria-label="${t('Seite auswählen', 'Select a page')}">
    ${pages
      .map(
        (sheet, i) => `<button type="button" class="pageTab" data-page-index="${i}"
      aria-label="${page(i + 1)}" aria-pressed="${i === 0}">
      <img alt="" src="${sheet.preview}" width="32" height="42" loading="lazy">
      <span>${page(i + 1)}</span></button>`,
      )
      .join('')}</div>
    <noscript>${pages
      .slice(1)
      .map((sheet, i) => `<a class="secondary" download href="${sheet.print}">PNG · ${page(i + 2)}</a>`)
      .join('')}</noscript>`
      : '';
  const more = otherPictures(group.members, id);
  return shell(
    v,
    { kind: 'detail', item, group: key, title: pageTitle, description },
    `${nav}
    <section class="layout" data-activity="${id}">
      <div class="detailHeading">
        <a href="${group.href}" class="chip inDetail">${icons[key] ? categoryIcon(icons[key]) : ''}${topic}</a>
        <div class="titleRow${item.title.length > 40 ? ' longTitle' : ''}"><h1>${title}</h1>${saveButton(lang, item, 'onlymobile')}</div>
        <div class="meta"><span>${ico('age', 19)}${age(item.age)}</span><span>${ico('level', 18)}${level(item.level)}</span>
        <span>${ico('page', 17)}${count(n)}</span></div>
      </div>
      <div class="view">
        <div class="paperPad"><div class="paper">
          <img id="preview" alt="${alt}${n > 1 ? ', ' + page(1) : ''}" data-alt="${alt}" src="${pages[0].preview}"
            width="1000" height="1414" fetchpriority="high" draggable="false">
        </div><button class="zoomBtn" data-action="zoom" aria-haspopup="dialog"
          aria-label="${t('Bild vergrößern', 'Enlarge image')}"><span>${ico('zoom', 22)}</span></button></div>
        ${switches}
        ${n > 1 ? '<span class="sr" data-page-status role="status"></span>' : ''}
      </div>
      <div class="actions">
        <button type="button" class="primary printBtn" data-action="print">${ico('print')}${label}</button>
        <div class="underPrint">
          <a class="secondary downloadBtn" href="${pages[0].print}" download>${ico('download', 20)}<span>${download}</span></a>
          <button class="secondary shareBtn" data-action="share" aria-label="${share}">${ico('share', 20)}<span>${share}</span></button>
        </div>
        <div class="infoCard">
          <div class="infoLine freeLine">${ico('tick', 18)}${t('Kostenlos und ohne Anmeldung', 'Free, no account needed')}</div>
          <div class="infoLine">${t('Das Wasserzeichen ist nur in der Vorschau — Ausdruck und PNG-Download sind ohne Wasserzeichen.', 'The watermark is only on the preview — your printout and PNG download come without it.')}</div>
        </div>
        <div class="story"><h2>${t('Deine Malvorlage', 'Your coloring page')}</h2><p>${esc(story)}</p></div>
        ${saveButton(lang, item, 'saveLong')}
        <button class="issue" data-action="report" aria-haspopup="dialog">${t('Problem mit dem Bild?', 'Problem with this picture?')}</button>
        <p class="reportStatus" data-report-status role="status" aria-live="polite"></p>
      </div>
      <script type="application/json" id="sheets">${json(pages)}</script>
    </section>
    ${
      more.length
        ? `<section id="related" class="related smallCards" data-topic="${key}">
        <div class="sectionHead">${heading(t('Das könnte dir auch gefallen', 'You might also like'))}</div>
        <div id="related-cards">${cards(lang, more.slice(0, RELATED))}</div>
        ${more.length > RELATED ? `<div class="load">
          <a class="secondary" href="${group.href}" data-related-more aria-controls="related-cards">
            ${t('Mehr anzeigen', 'Show more')}${ico('down', 18)}</a>
          <small>${RELATED}${t(' von ', ' of ')}${more.length}</small>
        </div>` : ''}
      </section>`
        : ''
    }
    <a class="otherTopics secondary" href="${v.path('themen')}">${ico('grid', 19)}${t('Alle Themen', 'All topics')}${ico('right', 18)}</a>`,
  );
}
