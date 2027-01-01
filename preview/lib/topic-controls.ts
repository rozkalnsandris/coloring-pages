import { seasonalTopics } from '../assets/dates.mjs';
import { esc, ico, labels, translate } from '../assets/shared.mjs';
import type { View } from './catalog.ts';
import { json, modal } from './shell.ts';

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
const regular = ['tiere', 'dinosaurier', 'einhoerner', 'fahrzeuge', 'lernen'];

export function shortcuts(v: View, current: string) {
  const t = translate(v.lang);
  const season = seasonalTopics(v.instant).find((key) => v.groups[key]?.members.length);
  const links = [season, ...regular]
    .filter((key): key is string => !!key && !!v.groups[key]?.members.length)
    .map((key) => {
      const group = v.groups[key];
      const active = key === current ? ' aria-current="page"' : '';
      const label = key === 'dinosaurier' ? 'Dinos' : group.label;
      const kind = key === season ? 'seasonal' : icons[key];
      return `<a class="chip ${kind}" href="${group.href}" data-shortcut="${key}"${active}>
        <svg class="icon" width="23" height="23" aria-hidden="true" focusable="false"><use href="/assets/topics.svg#${key}"></use></svg>
        <span>${esc(label)}</span></a>`;
    }).join('');
  return `<nav class="topics" aria-label="${t('Themen entdecken', 'Browse topics')}">
    <div class="rowChips">${links}</div>
    <a class="chip more" data-topics href="${v.path('themen')}">${ico('grid', 17)}${t('Alle Themen', 'All topics')}</a>
  </nav>`;
}

function topicSearch(v: View, id: string) {
  const label = translate(v.lang)('Thema suchen', 'Find a topic');
  return `<label class="findTopic">${ico('search', 20)}
    <input id="${id}" type="search" maxlength="64" autocomplete="off" enterkeyhint="search" aria-label="${label}" placeholder="${label} …">
  </label>`;
}

export function filterButton(v: View, directory = false) {
  const t = translate(v.lang);
  const label = directory
    ? t('Themen kombinieren', 'Combine topics')
    : `<b class="filterPrefix">${t('Themen', 'Topics')} &amp; </b>${t('Filter', 'Filters')}`;
  return `<button type="button" class="filterBtn" data-open="filters" aria-haspopup="dialog" aria-controls="filters" hidden>
    ${ico('filter', 20)}<span>${label}</span><span class="filterCount"></span></button>`;
}

export function directoryTools(v: View) {
  const t = translate(v.lang);
  return `<div class="directoryTools" hidden>${topicSearch(v, 'directory-search')}${filterButton(v, true)}</div>
    <p id="directory-note" role="status" hidden>${t('Kein Thema gefunden. Versuche ein anderes Wort.', 'No topics found. Try a different word.')}</p>`;
}

export function filters(v: View) {
  const { lang, items } = v;
  const t = translate(lang);
  const { age, level } = labels(lang);
  const groups = Object.values(v.groups)
    .filter((g) => g.members.length)
    .sort((a, b) => a.label.localeCompare(b.label, lang))
    .map((g) => [g.id, g.label, g.href, g.members.length]);
  function choices(key: 'age' | 'level', legend: string, label: (value: string) => string) {
    const values = [...new Set(items.map((x) => x[key]))];
    const order = ['easy', 'normal', 'detailed'];
    values.sort((a, b) => key === 'age' ? a.localeCompare(b, lang, { numeric: true }) : order.indexOf(a) - order.indexOf(b));
    if (values.length < 2) return '';
    return `<label>${legend}<select name="${key}"><option value="">${t('Alle', 'All')}</option>${values
      .map((value) => `<option value="${value}">${esc(label(value))}</option>`).join('')}</select></label>`;
  }
  const opts = choices('age', t('Alter', 'Age'), age) + choices('level', t('Schwierigkeit', 'Difficulty'), level);
  // Only the compact index goes into each page. The native checkboxes are
  // created on first use and share one set of same-origin illustrations.
  return modal(lang, 'filters', t('Themen & Filter', 'Topics & Filters'), `
    <script type="application/json" id="topic-index">${json(groups)}</script>
    <template id="topic-option">
      <label class="topicOption">
        <input type="checkbox" name="topic">
        <svg width="30" height="30" aria-hidden="true" focusable="false"><use></use></svg>
        <span></span><small></small>
      </label>
    </template>
    <form id="options">
      <div class="filterScroll">
        <button type="button" class="chip queryTag" hidden><span></span>${ico('close', 16)}</button>
        ${opts ? `<div class="refine">${opts}</div>` : ''}
        <fieldset id="topic-choices" class="topicChoices">
          <legend>${t('Themen', 'Topics')} <span>${t('Mehrere möglich', 'Choose one or more')}</span></legend>
          ${topicSearch(v, 'topic-search')}
          <div class="topicSet"><h3>${t('Jetzt passend', 'In season')}</h3><div id="season-options"></div></div>
          <div class="topicSet"><h3>${t('Themen von A bis Z', 'Topics A–Z')}</h3><div id="topic-options"></div></div>
          <p class="topicEmpty" role="status" hidden>${t('Kein Thema gefunden. Versuche ein anderes Wort.', 'No topics found. Try a different word.')}</p>
        </fieldset>
      </div>
      <div class="filterFoot">
        <div class="topicSelection" role="group" aria-label="${t('Ausgewählte Themen', 'Selected topics')}" hidden></div>
        <button type="button" class="reviewTopics chip" aria-controls="topic-choices" hidden>
          ${ico('tick', 18)}<span></span>${ico('next', 16)}
        </button>
        <p class="filterNote" role="status" hidden></p>
        <button type="button" class="plain" data-action="resetFilters">${t('Zurücksetzen', 'Reset')}</button>
        <button class="primary" type="submit" aria-live="polite" aria-atomic="true">${t('Bilder anzeigen', 'Show pictures')}</button>
      </div>
    </form>`);
}
