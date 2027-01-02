import { seasonalTopics } from './dates.mjs';
import { ico, normalize, queryItems, root, topicPath, translate } from './shared.mjs';

/** @typedef {{label:string, href:string, count:number}} Topic */
/** @typedef {Map<string, Topic>} Topics */
/** @typedef {{topics:string[], q:string, age:string, level:string, show?:number}} Selection */

/** @param {Topics} groups @param {string[]} keys */
export function validTopics(groups, keys) {
  return [...new Set(keys.filter((id) => groups.has(id)))].sort();
}

// A single selection has a real, localized, crawlable page. Combinations
// belong to the whole catalogue. The order of clicks never changes the URL.
/** @param {'de'|'en'} lang @param {Topics} groups @param {Selection} state */
export function filterPath(lang, groups, { topics, q, age, level }) {
  const keys = validTopics(groups, topics);
  const path = keys.length === 1 ? topicPath(groups.get(keys[0]).href) : root(lang);
  const params = new URLSearchParams();
  if (keys.length > 1) for (const id of keys) params.append('topic', id);
  if (q) params.set('q', q);
  if (age) params.set('age', age);
  if (level) params.set('level', level);
  return path + (params.size ? '?' + params : '');
}

/** @typedef {Topics | Set<string>} Available */
/** @param {Available} groups @param {Date} [now] */
export function inSeason(groups, now = new Date()) {
  return seasonalTopics(now).filter((key) => groups.has(key)).slice(0, 2);
}

// The first three links are also the phone row. The same order is used by
// static HTML and by a tab returning to the site across a Berlin date change.
const regular = ['tiere', 'dinosaurier', 'einhoerner', 'fahrzeuge', 'lernen', 'sport'];

/** @param {Available} groups @param {Date} [now] */
export function shortcutTopics(groups, now = new Date()) {
  const seasonal = inSeason(groups, now);
  const candidates = new Set([...seasonal, ...regular, ...groups.keys()]);
  return [...candidates].filter((id) => groups.has(id)).slice(0, 6)
    .map((id) => ({ id, seasonal: seasonal.includes(id) }));
}

/** @param {Topics} groups */
function refreshSeason(groups) {
  const slots = document.querySelectorAll('.topics [data-shortcut]');
  if (!slots.length) return;
  const current = document.getElementById('gallery')?.dataset.group;
  for (const [i, { id, seasonal }] of shortcutTopics(groups).entries()) {
    const slot = slots[i];
    if (!(slot instanceof HTMLAnchorElement)) continue;
    slot.classList.toggle('seasonal', seasonal);
    if (slot.dataset.shortcut === id) continue;
    const group = groups.get(id);
    slot.dataset.shortcut = id;
    slot.href = topicPath(group.href);
    slot.querySelector('span').textContent = id === 'dinosaurier' ? 'Dinos' : group.label;
    slot.querySelector('use').setAttribute('href', '/assets/topics.svg#' + id);
    if (current === id) slot.setAttribute('aria-current', 'page');
    else slot.removeAttribute('aria-current');
  }
}

/** @returns {Topics} */
export function readTopics() {
  const rows = JSON.parse(document.getElementById('topic-index').textContent);
  const groups = new Map();
  for (const [id, label, href, count] of rows) {
    if (/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id)) groups.set(id, { label, href: topicPath(href), count });
  }
  refreshSeason(groups);
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) refreshSeason(groups);
  });
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) refreshSeason(groups);
  });
  return groups;
}

/** @param {string} title @param {string} remove @param {string} key */
export function removable(title, remove, key) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'chip';
  button.dataset.clear = key;
  button.setAttribute('aria-label', remove + ' · ' + title);
  button.innerHTML = ico('close', 17);
  button.prepend(title);
  return button;
}

/** @param {string} id @param {Topic} group */
const keywords = (id, group) => normalize(group.label + ' ' + id);

/** @param {Topics} groups */
function topicRows(groups) {
  const template = /** @type {HTMLTemplateElement} */ (document.getElementById('topic-option'));
  const rows = new Map();
  for (const [id, group] of groups) {
    const row = /** @type {HTMLLabelElement} */ (template.content.firstElementChild.cloneNode(true));
    const input = row.querySelector('input');
    const count = row.querySelector('small');
    input.value = id;
    row.querySelector('span').textContent = group.label;
    row.querySelector('use').setAttribute('href', '/assets/topics.svg#' + id);
    count.textContent = String(group.count);
    rows.set(id, { row, input, count, words: keywords(id, group) });
  }
  return rows;
}

// The navigation directory keeps ordinary links. Its search only narrows
// the displayed names and never changes the gallery search term.
/** @param {Topics} groups */
export function directorySearch(groups) {
  const field = /** @type {HTMLInputElement} */ (document.getElementById('directory-search'));
  const tools = field.closest('.directoryTools');
  const note = document.getElementById('directory-note');
  const sections = [...document.querySelectorAll('.topicDirectory section')];
  const links = [...document.querySelectorAll('.categoryNav .topicLink, .gridLinks .topicLink')];
  const names = new Map([...groups].map(([id, group]) => [group.href, keywords(id, group)]));
  const labels = links.map((link) => {
    const parent = link.closest('section')?.id;
    const label = names.get(link.getAttribute('href')) || '';
    return groups.has(parent) ? label + ' ' + normalize(groups.get(parent).label) : label;
  });
  function filter() {
    const term = normalize(field.value);
    for (const [i, link] of links.entries()) link.toggleAttribute('hidden', !labels[i].includes(term));
    for (const section of sections) section.toggleAttribute('hidden', !section.querySelector('.topicLink:not([hidden])'));
    note.hidden = links.some((a) => !a.hasAttribute('hidden'));
  }
  tools.removeAttribute('hidden');
  field.addEventListener('input', filter);
  window.addEventListener('pageshow', filter);
  filter();
}

/** @param {{lang:'de'|'en', groups:Topics, index:Function, current:()=>Selection, apply:Function}} deps */
export function bindFilters({ lang, groups, index, current, apply }) {
  const t = translate(lang);
  const form = /** @type {HTMLFormElement} */ (document.getElementById('options'));
  const dialog = form.closest('dialog');
  const opener = /** @type {HTMLButtonElement} */ (document.querySelector('[data-open="filters"]'));
  const submit = /** @type {HTMLButtonElement} */ (form.querySelector('[type=submit]'));
  const find = /** @type {HTMLInputElement} */ (document.getElementById('topic-search'));
  const selected = form.querySelector('.topicSelection');
  const review = /** @type {HTMLButtonElement} */ (form.querySelector('.reviewTopics'));
  const hint = form.querySelector('.topicChoices legend span');
  const multiple = hint.textContent;
  const query = form.querySelector('.queryTag');
  const note = form.querySelector('.filterNote');
  const empty = form.querySelector('.topicEmpty');
  const remove = t('Entfernen', 'Remove');
  let rows;
  let reviewing = false;
  let q = '';
  let revision = 0;

  // A tab may stay open past a seasonal change. Reuse the controls and
  // only move them when the seasonal group has actually changed.
  function orderTopics() {
    rows ??= topicRows(groups);
    const season = /** @type {HTMLElement} */ (form.querySelector('#season-options'));
    const list = form.querySelector('#topic-options');
    const ids = inSeason(groups);
    if (season.dataset.ids === ids.join()) return;
    season.dataset.ids = ids.join();
    for (const id of ids) season.append(rows.get(id).row);
    for (const [id, { row }] of rows) if (!ids.includes(id)) list.append(row);
  }

  function draft() {
    const data = new FormData(form);
    return {
      topics: validTopics(groups, data.getAll('topic').map(String)),
      age: String(data.get('age') || ''),
      level: String(data.get('level') || ''),
      q,
    };
  }

  function narrow() {
    const term = normalize(find.value);
    find.closest('label').hidden = reviewing;
    for (const { row, input, words } of rows.values()) {
      row.hidden = reviewing ? !input.checked : !words.includes(term);
    }
    for (const set of form.querySelectorAll('.topicSet')) {
      set.toggleAttribute('hidden', !set.querySelector('label:not([hidden])'));
    }
    empty.toggleAttribute('hidden', !!form.querySelector('.topicSet:not([hidden])'));
  }

  // Keep the footer in reach with any number of selections. For a larger
  // set, reuse the checkbox list so it is still possible to edit every item.
  function showSelection(ids) {
    const n = ids.length;
    if (!n) reviewing = false;
    const tags = reviewing || n > 2 ? [] : ids;
    selected.replaceChildren(...tags.map((id) => removable(groups.get(id).label, remove, id)));
    selected.toggleAttribute('hidden', !tags.length);
    review.hidden = !reviewing && n <= 2;
    review.classList.toggle('back', reviewing);
    review.querySelector('span').textContent = reviewing
      ? t('Alle Themen anzeigen', 'Show all topics')
      : t('Auswahl bearbeiten', 'Edit selection') + ' (' + n + ')';
    hint.textContent = reviewing ? n + t(' ausgewählt', ' selected') : multiple;
    narrow();
  }

  async function update() {
    const token = ++revision;
    const values = draft();
    query.toggleAttribute('hidden', !q);
    query.querySelector('span').textContent = q;
    query.setAttribute('aria-label', t('Suchwort entfernen', 'Remove search term') + ' · ' + q);
    showSelection(values.topics);
    submit.textContent = t('Bilder anzeigen', 'Show pictures');
    submit.disabled = false;
    note.setAttribute('hidden', '');
    try {
      const items = await index();
      if (token !== revision) return;
      // Facet counts reflect the other constraints. The button counts the
      // union of selected groups, so overlapping groups cannot inflate it.
      const eligible = queryItems(items, { ...values, topics: [] });
      const counts = new Map();
      for (const item of eligible) {
        for (const key of item.groups) counts.set(key, (counts.get(key) || 0) + 1);
      }
      for (const [key, { count, input }] of rows) {
        const n = counts.get(key) || 0;
        count.textContent = String(n);
        input.disabled = !n && !input.checked;
      }
      const n = queryItems(eligible, { topics: values.topics }).length;
      submit.textContent = t(n === 1 ? '1 Bild anzeigen' : n + ' Bilder anzeigen',
        n === 1 ? 'Show 1 picture' : 'Show ' + n + ' pictures');
      submit.disabled = !n;
      if (!n) {
        note.textContent = t('Keine Treffer. Ändere einen Filter oder die Suche.', 'No matches. Change a filter or the search term.');
        note.removeAttribute('hidden');
      }
    } catch {
      // Keep navigation to single topics available when the index is offline.
      if (token === revision) {
        for (const [id, { input, count }] of rows) {
          input.disabled = false;
          count.textContent = String(groups.get(id).count);
        }
      }
    }
  }

  function fill(values) {
    q = values.q;
    for (const field of form.querySelectorAll('select')) field.value = values[field.name] || '';
    for (const [id, { input }] of rows) {
      input.checked = values.topics.includes(id);
      input.disabled = false;
    }
    find.value = '';
    reviewing = false;
    form.querySelector('.filterScroll').scrollTop = 0;
    update();
  }

  opener.addEventListener('click', () => {
    orderTopics();
    fill(current());
  });
  review.addEventListener('click', () => {
    reviewing = !reviewing;
    find.value = '';
    showSelection(draft().topics);
    form.querySelector('.filterScroll').scrollTop = 0;
    const focus = reviewing ? form.querySelector('.topicOption input:checked') : find;
    if (focus instanceof HTMLInputElement) focus.focus();
  });
  find.addEventListener('input', narrow);
  find.addEventListener('keydown', (event) => {
    if (event.key !== 'Enter' || event.isComposing) return;
    event.preventDefault();
    const match = form.querySelector('label.topicOption:not([hidden]) input:enabled');
    if (match instanceof HTMLInputElement) match.focus();
  });
  query.addEventListener('click', () => {
    q = '';
    (reviewing ? review : find).focus();
    update();
  });
  selected.addEventListener('click', (event) => {
    if (!(event.target instanceof Element)) return;
    const id = event.target.closest('button')?.dataset.clear;
    if (!rows.has(id)) return;
    rows.get(id).input.checked = false;
    update();
    (selected.querySelector('button') || find).focus();
  });
  form.addEventListener('change', (event) => {
    const field = event.target;
    if (field === find) return;
    if (reviewing && field instanceof HTMLInputElement) {
      const visible = [...form.querySelectorAll('.topicOption:not([hidden]) input')];
      const i = visible.indexOf(field);
      const next = visible[i + 1] || visible[i - 1];
      update();
      if (next instanceof HTMLInputElement) next.focus();
      else find.focus();
    } else update();
  });
  form.querySelector('[data-action="resetFilters"]').addEventListener('click', () => {
    fill({ topics: [], age: '', level: '', q });
  });
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    if (submit.disabled) return;
    dialog.close();
    apply(draft());
  });
  opener.hidden = false;
}
