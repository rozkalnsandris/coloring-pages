import {
  RELATED,
  canCountPrint,
  canSendReport,
  card,
  changeSelection,
  detailPage,
  detailPath,
  esc,
  ico,
  labels,
  LIMIT,
  mediaPath,
  otherPictures,
  pictureLink,
  reportForm,
  reportMessages,
  sendReport,
  sheetKeys,
  swipePage,
  trackPrint,
  translate,
} from './shared.mjs';
import { initAnalytics } from './analytics.mjs';

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => document.querySelectorAll(selector);
const lang = document.documentElement.lang === 'en' ? 'en' : 'de';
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
  refresh();
  try {
    if (keys.length) sessionStorage.setItem(selectionKey, JSON.stringify(keys));
    else sessionStorage.removeItem(selectionKey);
    return true;
  } catch {
    notice(
      t(
        'Speichern ist blockiert. Die Auswahl gilt nur auf dieser Seite.',
        'Storage is blocked. Your selection will last only on this page.',
      ),
    );
    return false;
  }
}

function refresh() {
  $('.count').textContent = selected.length;
  $('.collection').classList.toggle('hasItems', selected.length > 0);
  $('.collection').setAttribute('aria-label', collectionLabel + ' ' + text.count(selected.length));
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
  dismissNotice();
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

function dismissNotice() {
  clearTimeout(noticeTimer);
  const target = $('.notice');
  target?.replaceChildren();
  target?.classList.remove('receipt');
}

function notice(message, trigger, receipt = false) {
  dismissNotice();
  const target = $('.notice');
  // Keep the print, page and download buttons clear, even on a short phone.
  const pad = trigger?.classList.contains('onlymobile') && $('.paperPad');
  ($('dialog[open]') || pad || document.body).append(target);
  target.textContent = message;
  if (receipt) {
    target.classList.add('receipt');
    const link = document.createElement('button');
    link.type = 'button';
    link.addEventListener('click', () => {
      // The confirmation is temporary. Return to the original bookmark after closing the dialog.
      trigger.focus({ preventScroll: true });
      showBasket().catch(alertError);
    });
    link.textContent = t('Öffnen', 'Open');
    link.setAttribute('aria-label', t('Sammlung öffnen', 'Open collection'));
    target.append(link);
    link.addEventListener('focus', () => clearTimeout(noticeTimer));
    link.addEventListener('blur', () => {
      noticeTimer = setTimeout(dismissNotice, 500);
    });
  }
  noticeTimer = setTimeout(dismissNotice, receipt ? 4800 : 3000);
}

// A confirmation must never cover the next control a reader focuses.
document.addEventListener('focusin', (event) => {
  if (event.target instanceof Element && !event.target.closest('.notice') && $('.notice.receipt'))
    dismissNotice();
});
window.addEventListener(
  'scroll',
  () => {
    if ($('.notice.receipt') && !document.activeElement?.closest('.notice')) dismissNotice();
  },
  { passive: true },
);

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
  if (!select(next)) return;
  notice(
    (added ? t('Sammlung', 'Collection') : t('Entfernt', 'Removed')) +
      ' · ' +
      next.length +
      t(' von ', ' of ') +
      text.count(LIMIT),
    button,
    added,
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

// One count per distinct page in the job, fired when the staged job is
// about to open the print dialog — the legacy client counted on the print
// click. Gated to the production host like error reporting, so preview
// and LAN test prints never reach the live totals.
function countPrints(ids) {
  if (!canCountPrint(location.origin, document.body.hasAttribute('data-preview'))) return;
  for (const id of new Set(ids)) void trackPrint(fetch, id);
}

async function printSheets(button, sheets, ids = []) {
  if (printing) return;
  printing = true;
  const old = button.innerHTML;
  button.textContent = t('Druck wird vorbereitet …', 'Preparing to print…');
  button.setAttribute('aria-busy', 'true');
  button.disabled = true;
  try {
    const module = await import('./print.mjs');
    await module.printSheets(sheets, lang, () => countPrints(ids));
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

const currentPage = () => Number($('.pageTab[aria-pressed="true"]')?.dataset.pageIndex || 0) + 1;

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

function selectPage(i) {
  if (!pages[i]) return;
  setPage(i);
  history.replaceState(history.state, '', '#p' + (i + 1));
  updateLanguage();
  const status = $('[data-page-status]');
  if (status) status.textContent = text.page(i + 1) + t(' von ', ' of ') + pages.length;
}

function enablePageSwipes(surface) {
  let start,
    dragged = false;
  surface.addEventListener('pointerdown', (event) => {
    dragged = false;
    start = null;
    if (!event.isPrimary || event.pointerType === 'mouse') return;
    start = { id: event.pointerId, x: event.clientX, y: event.clientY };
  });
  surface.addEventListener('pointercancel', () => {
    start = null;
  });
  surface.addEventListener('pointerup', (event) => {
    if (event.pointerId !== start?.id) return;
    const dx = event.clientX - start.x,
      dy = event.clientY - start.y;
    start = null;
    dragged = Math.hypot(dx, dy) > 12;
    const current = currentPage() - 1;
    const next = swipePage(current, pages.length, dx, dy);
    if (next !== current) selectPage(next);
  });
  surface.addEventListener('click', (event) => {
    if (dragged && event.detail > 0) {
      event.preventDefault();
      event.stopPropagation();
    }
    dragged = false;
  });
}

function zoom() {
  const preview = $('#preview');
  const title = preview.alt;
  extra(
    title,
    `<div class="zoomArea"><div class="zoomInner">
      <img alt="${esc(title)}" src="${esc(preview.src)}"></div></div>`,
    'loupe',
  );
}

async function share() {
  const title = $('h1').textContent.trim();
  const url = pictureLink(location.origin, lang, activityId, currentPage());
  if (navigator.share) {
    try {
      await navigator.share({ title, url });
      return;
    } catch (error) {
      if (error.name === 'AbortError') return;
    }
  }
  const info = document.body.hasAttribute('data-preview')
    ? t(
        'Der Testlink funktioniert nur im selben lokalen Netzwerk.',
        'The test link works on the same local network only.',
      )
    : t('Kopiere den Link, um diese Vorlage zu teilen.', 'Copy the link to share this coloring page.');
  const label = t('Link teilen', 'Share link');
  extra(
    label,
    `<p>${info}</p><input class="copyurl" readonly aria-label="${label}" value="${esc(url)}">
    <button class="secondary" data-action="copy">${ico('copy', 18)}${t('Kopieren', 'Copy')}</button>`,
  );
  $('.copyurl').select();
}

let reporting = false;

function openReport() {
  if (!activityId || reporting) return;
  const canSend = canSendReport(location.origin, document.body.hasAttribute('data-preview'));
  $('p[data-report-status]').textContent = '';
  extra(t('Fehler melden', 'Report a problem'), reportForm(lang));
  const form = aux.querySelector('[data-report-form]');
  const status = form.querySelector('[data-report-form-status]');
  const submit = form.querySelector('button[data-report-submit]');
  const closer = aux.querySelector('button[data-close]');
  const fieldset = form.querySelector('fieldset');
  const note = form.querySelector('textarea');
  const counter = form.querySelector('#report-count');
  if (!canSend) {
    submit.disabled = true;
    status.textContent = t('Testversion · Senden deaktiviert', 'Test version · Sending disabled');
  }
  const keepOpen = (event) => {
    if (reporting) event.preventDefault();
  };
  aux.addEventListener('cancel', keepOpen);
  aux.addEventListener('close', () => {
    aux.removeEventListener('cancel', keepOpen);
    form.reset();
  }, { once: true });
  form.querySelector('input[name="reason"]')?.focus({ preventScroll: true });
  const textWrap = form.querySelector('[data-report-text]');
  note.addEventListener('input', () => {
    counter.textContent = note.value.length + ' / ' + note.maxLength;
  });
  fieldset.addEventListener('change', () => {
    textWrap.hidden = new FormData(form).get('reason') !== 'other';
    if (!textWrap.hidden) submit.scrollIntoView({ block: 'nearest' });
    if (canSend) status.textContent = '';
  });
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (!canSend || reporting) return;
    const reason = new FormData(form).get('reason');
    if (typeof reason !== 'string' || !reason) return;
    const rawText = new FormData(form).get('text');
    const text = reason === 'other' && typeof rawText === 'string' ? rawText : '';
    reporting = true;
    fieldset.disabled = note.disabled = submit.disabled = true;
    if (closer) closer.disabled = true;
    form.setAttribute('aria-busy', 'true');
    status.textContent = t('Senden …', 'Sending…');
    delete status.dataset.state;
    const page = currentPage();
    const sent = await sendReport(fetch, activityId, page, reason, text);
    reporting = false;
    fieldset.disabled = note.disabled = submit.disabled = false;
    form.removeAttribute('aria-busy');
    if (closer) closer.disabled = false;
    const messages = reportMessages(lang);
    if (!sent) {
      status.textContent = messages.error;
      status.dataset.state = 'error';
      submit.scrollIntoView({ block: 'nearest' });
      return;
    }
    aux.close();
    const done = $('p[data-report-status]');
    if (done) {
      done.textContent = messages.success;
      done.dataset.state = 'success';
    }
  });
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

const language = $('.language');
const choices = $('#languages');
if (choices?.showPopover) {
  choices.addEventListener('toggle', (event) => {
    if (event.newState === 'open') {
      choices.querySelector('[aria-current]')?.focus({ preventScroll: true });
    }
  });
  choices.addEventListener('click', (event) => {
    if (event.target.closest('a')) choices.hidePopover();
  });
} else {
  language.removeAttribute('aria-haspopup');
  language.removeAttribute('popovertarget');
  language.addEventListener('click', () => choices.querySelector('a:not([aria-current])')?.click());
}
if (pages.length > 1 && $('.zoomBtn')) enablePageSwipes($('.zoomBtn'));

const actions = {
  basket: showBasket,
  random,
  zoom,
  share,
  report: openReport,
  copy,
  packAdd: () => addPack(false),
  replacePack: () => addPack(true),
  print: (button) => printSheets(button, pages, activityId ? [activityId] : []),
  packPrint: (button) =>
    printSheets(button, pages, ($('[data-ids]')?.dataset.ids || '').split(',').filter(Boolean)),
};

document.addEventListener('click', async (event) => {
  if (!(event.target instanceof Element)) return;
  const button = event.target.closest('button');
  if (!button) return;
  const { action, save: id, open: name, pageIndex } = button.dataset;
  if (button.hasAttribute('data-close')) return button.closest('dialog').close();
  if (name) return open(document.getElementById(name));
  if (id) return save(button);
  if (pageIndex !== undefined) return selectPage(Number(pageIndex));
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
    if (event.target !== dialog || (dialog === aux && reporting)) return;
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

// Keep a normal topic link as the no-script fallback. Load the existing
// search index only on demand and append one same-topic batch per click.
const relatedMore = $('[data-related-more]');
if (relatedMore) {
  const section = $('#related');
  const list = $('#related-cards .cards');
  async function appendRelated(count, restore = false) {
    if (section.hasAttribute('aria-busy')) return;
    section.setAttribute('aria-busy', 'true');
    try {
      const members = (await index()).filter((item) => item.groups.includes(section.dataset.topic));
      const seen = new Set(Array.from(list.querySelectorAll('[data-save]'), (el) => el.dataset.save));
      const rest = otherPictures(members, activityId).filter((item) => !seen.has(item.id));
      const batch = rest.slice(0, count);
      const start = list.children.length;
      list.insertAdjacentHTML('beforeend', batch.map((item) => card(lang, item)).join(''));
      refresh();
      section.querySelector('.load small').textContent =
        list.children.length + t(' von ', ' of ') + (start + rest.length);
      relatedMore.hidden = batch.length === rest.length;
      history.replaceState({ ...history.state, relatedCount: list.children.length }, '');
      if (!restore) {
        const firstLink = list.children[start]?.querySelector('a');
        firstLink?.focus({ preventScroll: true });
        firstLink?.scrollIntoView({ block: 'nearest' });
      }
    } catch {
      alertError();
    } finally {
      section.removeAttribute('aria-busy');
    }
  }
  relatedMore.addEventListener('click', (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    appendRelated(RELATED);
  });
  const extra = history.state?.relatedCount - list.children.length;
  if (extra > 0) appendRelated(extra, true);
}

function updateLanguage() {
  for (const link of $$('[data-lang]')) {
    const url = new URL(link.href);
    const params = new URLSearchParams(location.search);
    for (const key of ['q', 'age', 'level', 'show']) {
      if (params.get(key)) url.searchParams.set(key, params.get(key));
      else url.searchParams.delete(key);
    }
    url.searchParams.delete('topic');
    if ($('#gallery') && !$('#gallery').dataset.group) {
      for (const id of new Set(params.getAll('topic'))) {
        if (/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id)) url.searchParams.append('topic', id);
      }
    }
    url.hash = /^#(p\d+|m\d+|weekly|popular)$/.test(location.hash) ? location.hash : '';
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
window.addEventListener('hashchange', () => {
  if (pages.length > 1) setPage(detailPage(new URL(location.href), pages.length) - 1);
  updateLanguage();
});
window.addEventListener('pageshow', (event) => {
  if (!event.persisted) return;
  dismissNotice();
  selected = read();
  refresh();
  if ($('#basket').open) basket?.();
});
refresh();
// Older report emails use ?id=…&page=2. Normalize once so the page also
// survives language changes, subsequent swipes and native sharing.
if (activityId && pages.length > 1) {
  const url = new URL(location.href);
  const page = detailPage(url, pages.length);
  if (url.searchParams.has('page')) {
    url.searchParams.delete('page');
    if (page > 1) url.hash = 'p' + page;
    history.replaceState(history.state, '', url);
  }
  setPage(page - 1);
}
updateLanguage();
initAnalytics(activityId);
if (/^#p\d+$/.test(location.hash)) setPage(Number(location.hash.slice(2)) - 1);
if ($('#topic-index'))
  import('./browse.mjs')
    .then(({ browse }) => browse({ lang, index, refresh, alertError, updateLanguage }))
    .catch(alertError);
if ($('#calendar-map') || $('#weeks'))
  import('./season.mjs').then(({ season }) => season({ lang, updateLanguage })).catch(alertError);
