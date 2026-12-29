import {
  changeSelection,
  detailPath,
  esc,
  ico,
  labels,
  LIMIT,
  mediaPath,
  sheetKeys,
  translate,
} from './shared.mjs';

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => document.querySelectorAll(selector);
const lang = document.documentElement.lang;
const t = translate(lang),
  text = labels(lang);
const selectionKey = 'ausmalwiese.preview.sheets.v1';
const activityId = $('.layout')?.dataset.activity;
const pages = JSON.parse($('#sheets')?.textContent || '[]').map((sheet) => ({
  preview: mediaPath(sheet.preview, 'preview', activityId),
  print: mediaPath(sheet.print, 'print', activityId),
}));
const collectionLabel = t('Sammlung', 'Collection');
const aux = $('#aux');
const index = resource('/data/' + lang + '.json');
const printIndex = resource('/data/' + lang + '-print.json');
let selected = read();
let basket,
  noticeTimer,
  printing = false;

function resource(url) {
  let pending;
  return () =>
    (pending ??= fetch(url, { credentials: 'omit' })
      .then((response) => {
        if (!response.ok) throw Error('Unavailable data');
        return response.json();
      })
      .catch((error) => {
        pending = null;
        throw error;
      }));
}

function read() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(selectionKey) || '[]');
    return Array.isArray(saved)
      ? [
          ...new Set(
            saved.filter((k) => typeof k === 'string' && /^[a-z0-9-]{1,80}\.(?:[0-9]|1[01])$/.test(k)),
          ),
        ].slice(0, LIMIT)
      : [];
  } catch {
    return [];
  }
}

function select(keys) {
  if (keys.length > LIMIT) throw Error('Collection too large');
  selected = keys;
  try {
    if (keys.length) sessionStorage.setItem(selectionKey, JSON.stringify(keys));
    else sessionStorage.removeItem(selectionKey);
  } catch {
    notice(
      t(
        'Speichern ist blockiert. Die Auswahl gilt nur auf dieser Seite.',
        'Storage is blocked. Your selection will last only on this page.',
      ),
    );
  }
  refresh();
}

function refresh() {
  $('.count').textContent = selected.length;
  $('.collection').classList.toggle('hasItems', selected.length > 0);
  $('.collection').setAttribute('aria-label', collectionLabel + ' · ' + text.count(selected.length));
  for (const button of $$('[data-save]')) {
    const on = selected.some((k) => k.startsWith(button.dataset.save + '.'));
    button.classList.toggle('selected', on);
    button.setAttribute('aria-pressed', String(on));
    button.setAttribute('aria-label', text.save(on) + ' · ' + button.dataset.title);
    button.title = text.save(on);
    if (button.querySelector('span')) button.querySelector('span').textContent = text.save(on);
  }
  for (const img of $$('.picture img:not([data-watched])')) {
    img.dataset.watched = '';
    const orient = () => {
      if (!img.naturalWidth) return;
      img.classList.toggle('wide', img.naturalWidth > img.naturalHeight);
    };
    if (img.complete) orient();
    else img.addEventListener('load', orient, { once: true });
  }
}

function open(dialog) {
  const prior = $('dialog[open]');
  if (prior === dialog) return;
  prior?.close();
  dialog.showModal();
  dialog.scrollTop = 0;
}

function extra(title, html, style = '') {
  aux.className = style;
  $('#aux-title').textContent = title;
  aux.querySelector('.dialogBody').innerHTML = html;
  open(aux);
}

function notice(message) {
  clearTimeout(noticeTimer);
  const target = $('.notice');
  ($('dialog[open]') || document.body).append(target);
  target.textContent = message;
  noticeTimer = setTimeout(() => {
    target.textContent = '';
  }, 3000);
}

function alertError() {
  notice(
    t(
      'Die Daten konnten nicht geladen werden. Bitte versuche es erneut.',
      'Could not load the data. Please try again.',
    ),
  );
}

function save(button) {
  const item = { id: button.dataset.save, n: Number(button.dataset.count) };
  const next = changeSelection(selected, item);
  if (!next) {
    extra(
      t('Zu wenig Platz', 'Not enough room'),
      `<p>${t('Dieses Bild braucht ', 'This activity needs ')}${text.count(item.n)}.
        ${t('Freie Plätze', 'Available slots')} · ${LIMIT - selected.length} / ${LIMIT}</p>
        <button class="primary" data-action="basket">${t('Sammlung bearbeiten', 'Edit collection')}</button>
        <button class="secondary" data-close>${t('Zurück', 'Back')}</button>`,
    );
    return;
  }
  const added = next.length > selected.length;
  select(next);
  notice(
    (added ? t('Gesammelt', 'Saved') : t('Entfernt', 'Removed')) +
      ' · ' +
      next.length +
      t(' von ', ' of ') +
      text.count(LIMIT),
  );
}

async function showBasket() {
  if (!basket) {
    const [{ collection }, data] = await Promise.all([import('./basket.mjs'), printIndex()]);
    basket = collection({ lang, data, selection: () => selected, select, open, print: printSheets, notice });
  }
  basket();
}

async function addPack(confirm) {
  const keys = $('[data-ids]')
    .dataset.ids.split(',')
    .flatMap((id) => sheetKeys({ id, n: 1 }));
  if (selected.length && !confirm && keys.join() !== selected.join()) {
    extra(
      t('Sammlung ersetzen?', 'Replace your collection?'),
      `<p>${t(
        'Dieses Paket füllt alle fünf Plätze. Deine bisherige Auswahl wird ersetzt.',
        'This pack uses all five slots. It will replace your current selection.',
      )}</p>
      <button class="primary" data-action="replacePack">${t('Paket übernehmen', 'Use this pack')}</button>
      <button class="secondary" data-close>${t('Abbrechen', 'Cancel')}</button>`,
    );
    return;
  }
  select(keys);
  await showBasket();
}

async function printSheets(button, sheets) {
  if (printing) return;
  printing = true;
  const old = button.innerHTML;
  button.textContent = t('Druck wird vorbereitet …', 'Preparing to print…');
  button.setAttribute('aria-busy', 'true');
  button.disabled = true;
  try {
    const module = await import('./print.mjs');
    await module.printSheets(sheets, lang);
  } catch {
    extra(
      t('Drucken nicht möglich', 'Could not print'),
      `<p>${t(
        'Versuche es erneut oder lade die Seiten einzeln als PNG herunter.',
        'Try again or download individual PNG files.',
      )}</p>${sheets
        .map(
          (p, i) =>
            `<a class="secondary" download href="${esc(p.print)}">${ico('download', 18)} PNG · ${text.page(i + 1)}</a>`,
        )
        .join('')}`,
    );
  } finally {
    button.disabled = false;
    button.innerHTML = old;
    button.removeAttribute('aria-busy');
    printing = false;
  }
}

function setPage(i) {
  const sheet = pages[i];
  if (!sheet || !$('#preview')) return;
  const img = $('#preview');
  img.src = sheet.preview;
  img.alt = img.dataset.alt + (pages.length > 1 ? ', ' + text.page(i + 1) : '');
  $('.downloadBtn').href = sheet.print;
  if (pages.length > 1) $('.downloadBtn span').textContent = 'PNG · ' + text.page(i + 1);
  for (const button of $$('.pageTab'))
    button.setAttribute('aria-pressed', String(Number(button.dataset.pageIndex) === i));
}

function zoom() {
  const preview = $('#preview');
  const title = preview.alt;
  extra(
    title,
    `<div class="zoomArea"><button class="zoomInner" aria-pressed="false"
    aria-label="${t('Zoom umschalten', 'Toggle zoom')}">
      <img alt="${esc(title)}" src="${esc(preview.src)}"></button></div>`,
    'loupe',
  );
  const button = $('.zoomInner');
  button.addEventListener('click', () => {
    const large = button.querySelector('img').classList.toggle('large');
    button.setAttribute('aria-pressed', String(large));
  });
}

async function share(report) {
  const title = $('h1').textContent.trim();
  const url = new URL(location.pathname + location.search + location.hash, location.origin).href;
  if (!report && navigator.share) {
    try {
      await navigator.share({ title, url });
      return;
    } catch (error) {
      if (error.name === 'AbortError') return;
    }
  }
  const info = report
    ? t(
        'Kopiere den Bildhinweis für deine Rückmeldung. In der Testversion wird nichts gesendet.',
        'Copy the picture reference for your feedback. This test does not send a report.',
      )
    : t(
        'Der Testlink funktioniert nur im selben lokalen Netzwerk.',
        'The test link works on the same local network only.',
      );
  const value = report
    ? title +
      ' · ' +
      $('.layout').dataset.activity +
      ' · ' +
      lang.toUpperCase() +
      ' · ' +
      text.page(Number($('.pageTab[aria-pressed="true"]')?.dataset.pageIndex || 0) + 1)
    : url;
  const label = report ? t('Bildhinweis', 'Picture reference') : t('Link teilen', 'Share link');
  extra(
    label,
    `<p>${info}</p><input class="copyurl" readonly aria-label="${label}" value="${esc(value)}">
    <button class="secondary" data-action="copy">${ico('copy', 18)}${t('Kopieren', 'Copy')}</button>`,
  );
  $('.copyurl').select();
}

async function copy() {
  const input = $('.copyurl');
  input.focus();
  input.select();
  try {
    if (navigator.clipboard) await navigator.clipboard.writeText(input.value);
    else if (!document.execCommand('copy')) throw Error('Clipboard unavailable');
    notice(t('Kopiert', 'Copied'));
  } catch {
    notice(t('Bitte den markierten Text kopieren.', 'Copy the selected text.'));
  }
}

async function random() {
  const items = (await index()).filter((x) => x.id !== $('.layout')?.dataset.activity);
  if (items.length) location.assign(detailPath(lang, items[Math.floor(Math.random() * items.length)].id));
}

const actions = {
  basket: showBasket,
  random,
  zoom,
  share: () => share(false),
  report: () => share(true),
  copy,
  packAdd: () => addPack(false),
  replacePack: () => addPack(true),
  print: (button) => printSheets(button, pages),
  packPrint: (button) => printSheets(button, pages),
};

document.addEventListener('click', async (event) => {
  const button = event.target.closest('button');
  if (!button) return;
  const { action, save: id, open: name, pageIndex } = button.dataset;
  if (button.hasAttribute('data-close')) return button.closest('dialog').close();
  if (name) return open(document.getElementById(name));
  if (id) return save(button);
  if (pageIndex !== undefined) {
    setPage(Number(pageIndex));
    history.replaceState(null, '', '#p' + (Number(pageIndex) + 1));
    updateLanguage();
    return;
  }
  if (action && Object.hasOwn(actions, action)) {
    try {
      await actions[action](button);
    } catch {
      alertError();
    }
  }
});

for (const dialog of $$('dialog')) {
  dialog.addEventListener('click', (event) => {
    if (event.target.closest('a[href]')) {
      dialog.close();
      return;
    }
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (
      event.clientX < rect.left ||
      event.clientX > rect.right ||
      event.clientY < rect.top ||
      event.clientY > rect.bottom
    )
      dialog.close();
  });
}

function updateLanguage() {
  for (const link of $$('[data-lang]')) {
    const url = new URL(link.href);
    const params = new URLSearchParams(location.search);
    for (const key of ['q', 'age', 'level', 'show']) {
      if (params.get(key)) url.searchParams.set(key, params.get(key));
      else url.searchParams.delete(key);
    }
    if (/^#(p\d+|m\d+|weekly|popular)$/.test(location.hash)) url.hash = location.hash;
    link.href = url.href;
  }
}

if ($('[data-return]') && document.referrer) {
  const ref = new URL(document.referrer);
  if (ref.origin === location.origin && !ref.pathname.endsWith('/detail')) {
    const back = $('[data-return]');
    back.href = ref.href;
    back.addEventListener('click', (event) => {
      if (history.length > 1 && !event.ctrlKey && !event.metaKey && !event.shiftKey) {
        event.preventDefault();
        history.back();
      }
    });
  }
}
window.addEventListener('pageshow', (event) => {
  if (!event.persisted) return;
  selected = read();
  refresh();
  if ($('#basket').open) basket?.();
});
refresh();
updateLanguage();
if (/^#p\d+$/.test(location.hash)) setPage(Number(location.hash.slice(2)) - 1);
if ($('#gallery'))
  import('./browse.mjs')
    .then(({ browse }) => browse({ lang, index, refresh, alertError, updateLanguage }))
    .catch(alertError);
if ($('#calendar-map') || $('#weeks'))
  import('./season.mjs').then(({ season }) => season({ lang, updateLanguage })).catch(alertError);
