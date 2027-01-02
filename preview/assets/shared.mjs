const svg = (body, name, size = 22) =>
  '<svg class="icon i-' +
  name +
  '" width="' +
  size +
  '" height="' +
  size +
  '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true">' +
  body +
  '</svg>';
const icons = {
  calendar:
    '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7.5 3v4m9-4v4M3 10h18M8 14h1m3 0h1m3 0h1M8 17h1m3 0h1"/>',
  book: '<path d="M12 7c-2-2-6-2-10-2v14c4 0 8 0 10 2 2-2 6-2 10-2V5c-4 0-8 0-10 2Zm0 0v14"/>',
  image:
    '<rect x="3" y="3" width="18" height="18" rx="4"/><circle cx="9" cy="9" r="2"/><path d="m3 18 5-4 3 2 5-6 5 5"/>',
  star: '<path d="m12 3 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2-5.6-2.9-5.6 2.9 1.1-6.2L3 9.6l6.2-.9Z"/>',
  undo: '<path d="m9 5-6 6 6 6m-6-6h10c5 0 7 3 7 8"/>',
  search: '<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5"/>',
  close: '<path d="m6 6 12 12M6 18 18 6"/>',
  down: '<path d="m6.5 9.5 5.5 5.5 5.5-5.5"/>',
  back: '<path d="M20 12H4m7-7-7 7 7 7"/>',
  right: '<path d="M4 12h16m-7-7 7 7-7 7"/>',
  next: '<path d="m9 6 6 6-6 6"/>',
  menu: '<path d="M3 5.5h18M3 12h18M3 18.5h18" stroke-width="2.3"/>',
  bookmark:
    '<path d="M5 5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16l-7-5-7 5z"/><path class="plus" d="M9 9.5h6M12 6.5v6"/><path class="checked" d="m8.6 10 2.2 2.2L15.6 7.5"/>',
  up: '<path d="m6 15 6-6 6 6"/>',
  globe: '<circle cx="12" cy="12" r="9.5"/><ellipse cx="12" cy="12" rx="4" ry="9.5"/><path d="M2.5 12h19"/>',
  filter:
    '<path d="M3 7h3m5 0h10M3 17h10m5 0h3"/><circle cx="8.5" cy="7" r="2.5"/><circle cx="15.5" cy="17" r="2.5"/>',
  dice: '<g transform="rotate(-13 12 12)"><rect x="3" y="3" width="18" height="18" rx="4"/><path stroke-width="3" d="M8 8h.1M16 8h.1M12 12h.1M8 16h.1M16 16h.1"/></g>',
  grid: '<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/>',
  dots: '<path stroke-width="3.9" d="M4 12h.05m7.95 0h.05M20 12h.05"/>',
  print:
    '<path d="M6 8V3h12v5M6 17H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2M6 14h12v7H6zM17.5 11h.5"/>',
  share:
    '<circle cx="18" cy="5" r="3"/><circle cx="18" cy="19" r="3"/><circle cx="5" cy="12" r="3"/><path d="m8 10.5 7-4M8 13.5l7 4"/>',
  zoom: '<circle cx="10.5" cy="10.5" r="7.5"/><path d="m16 16 5 5M7 10.5h7m-3.5-3.5v7"/>',
  download: '<path d="M12 3v12m-5-5 5 5 5-5M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3"/>',
  level: '<path d="M5 19v-5m7 5V9m7 10V4" stroke-width="3.4"/>',
  age: '<circle cx="12" cy="12" r="9.5"/><path d="M8 14.5q4 5 8 0M9 10h.1M15 10h.1"/>',
  page: '<path d="M15 2H5v20h14V6zM14 2v5h5"/>',
  tick: '<path d="m5 12 4.5 4.5L19 7" stroke-width="2.5"/>',
  copy: '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M15 5V3H3v12h2"/>',
  external: '<path d="M14 3h7v7m0-7L10 14m0-9H4v15h15v-6"/>',
  spark:
    '<path d="M9 4q.8 7.5 7 9-6.2.9-7 8-.8-7-7-8 6.2-1.5 7-9Z" fill="#ffcd3c" stroke="#df8d15" stroke-width="1.3"/><path fill="#f3a12f" stroke="none" d="M18 0q1 5 5.5 6-4.5.6-5.5 6-1-5.4-5.5-6Q17 5 18 0M19 15q1 3.2 3.8 4-2.8.8-3.8 4-1-3.2-3.8-4 2.8-.8 3.8-4"/>',
};
/** @param {string} key @param {number} [size] @returns {string} inline SVG markup */
export const ico = (key, size) => svg(icons[key], key, size);

/** @param {string} s @returns {string} HTML-escaped text */
export const esc = (s) =>
  String(s ?? '').replace(
    /[&<>"']/g,
    (x) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[x],
  );

export const LIMIT = 5;
export const INITIAL = 12;
export const RECENT = 10;
export const HOME_GRID = 8;
export const RELATED = 10;
export const STEP = 24;

// Keep the newest activities in catalogue order, then carry on with
// the editorial picks. The home strip, static pagination and client-side
// searches must agree even if a recent item is already a pick.
/**
 * @template {{ id: string }} T
 * @param {T[]} items
 * @param {string[]} recentIds
 * @returns {{ latest: T[], ordered: T[] }}
 */
export function homeOrder(items, recentIds) {
  if (!recentIds.length) return { latest: [], ordered: items };
  const remaining = new Map(items.map((item) => [item.id, item]));
  const latest = [];
  for (const id of recentIds) {
    const item = remaining.get(id);
    if (item) {
      latest.push(item);
      remaining.delete(id);
    }
  }
  return { latest, ordered: [...latest, ...remaining.values()] };
}

// Only use IDs present in this build's local pool. A tab can lose storage,
// change languages or restore a history entry from an older catalogue.
/**
 * @template {{ id: string }} T
 * @param {T[]} pool
 * @param {string[]} previous
 * @param {boolean} restore
 * @param {() => number} [random]
 */
export function homePicks(pool, previous, restore, random = Math.random) {
  const { latest: known, ordered } = homeOrder(pool, previous);
  const rest = ordered.slice(known.length);
  const keep = restore ? known.slice(0, HOME_GRID) : [];
  for (let i = 0; i < HOME_GRID - keep.length && i < rest.length; i++) {
    const j = i + Math.floor(random() * (rest.length - i));
    [rest[i], rest[j]] = [rest[j], rest[i]];
  }
  return [...keep, ...rest, ...(restore ? [] : known)].slice(0, HOME_GRID);
}

// Start after the open picture and wrap once, staying in the linked topic.
/**
 * @template {{ id: string }} T
 * @param {T[]} members
 * @param {string} id
 */
export function otherPictures(members, id) {
  const at = members.findIndex((entry) => entry.id === id);
  return at < 0 ? [] : [...members.slice(at + 1), ...members.slice(0, at)];
}

export const root = (lang) => (lang === 'en' ? '/en/' : '/');
/** @param {'de'|'en'} lang @param {string} id @returns {string} */
export const detailPath = (lang, id) => root(lang) + 'detail?id=' + encodeURIComponent(id);
/** @param {URL} url @param {number} count @returns {number} One-based sheet number. */
export function detailPage(url, count) {
  const legacy = url.searchParams.getAll('page');
  const selected = /^#p([1-9]\d*)$/.exec(url.hash)?.[1] ?? (legacy.length === 1 ? legacy[0] : '');
  return /^[1-9]\d*$/.test(selected) && Number(selected) <= count ? Number(selected) : 1;
}
/** Share just the active sheet, without any unrelated query parameters.
 * @param {string} origin @param {'de'|'en'} lang @param {string} id @param {number} page */
export function pictureLink(origin, lang, id, page) {
  const url = new URL(detailPath(lang, id), origin);
  if (page > 1) url.hash = 'p' + page;
  return url.href;
}
/** @param {'de'|'en'} lang @returns {(de: string, en: string) => string} */
export const translate = (lang) => (de, en) => (lang === 'en' ? en : de);

/** @param {'de'|'en'} lang @returns {object} UI label bundle for the language */
export function labels(lang) {
  const t = translate(lang);
  return {
    age: (range) => t(range.replace('-', '–') + ' Jahre', 'Ages ' + range.replace('-', '–')),
    level: (key) =>
      ({
        easy: t('Einfach', 'Easy'),
        normal: t('Mittel', 'Medium'),
        detailed: t('Detailliert', 'Detailed'),
      })[key],
    count: (n) => (n === 1 ? t('1 Seite', '1 page') : n + t(' Seiten', ' pages')),
    results: (n) => n + t(' Treffer', n === 1 ? ' result' : ' results'),
    page: (n) => t('Seite ', 'Page ') + n,
    save: (active) =>
      active
        ? t('Aus der Sammlung entfernen', 'Remove from collection')
        : t('Zur Sammlung hinzufügen', 'Add to collection'),
  };
}

/** @param {'de'|'en'} lang @param {{ id: string, title: string, n: number }} item @param {string} [kind] @returns {string} */
export function saveButton(lang, item, kind = '') {
  const label = labels(lang).save(false);
  return `<button type="button" class="save ${kind}" data-save="${item.id}" data-title="${esc(item.title)}"
    data-count="${item.n}" title="${label}" aria-pressed="false" aria-label="${label} · ${esc(item.title)}">
    ${ico('bookmark', 21)}${kind === 'saveLong' ? `<span>${label}</span>` : ''}</button>`;
}

/** @param {'de'|'en'} lang @param {object} item @param {number} [index] @param {boolean} [fallback] */
export function card(lang, item, index = 99, fallback = false) {
  const { age, level, count } = labels(lang);
  const title = esc(item.title);
  const alt = translate(lang)('Malvorlage', 'Coloring sheet') + ' – ' + title;
  // Fallback links and titles stay in HTML. With scripting, skip fetching
  // eight thumbnails that the rotating first grid would immediately replace.
  const image = `<img loading="${index < 4 ? 'eager' : 'lazy'}" decoding="async" src="${item.thumb}" alt="${alt}" aria-hidden="true" width="420" height="594">`;
  return `<article class="card">
    <a class="cardLink" href="${detailPath(lang, item.id)}">
      <div class="picture">
        ${item.n > 1 ? `<span class="badge">${ico('page', 15)}${count(item.n)}</span>` : ''}
        ${fallback ? `<noscript>${image}</noscript>` : image}
      </div>
      <div class="cardText"><h3>${title}</h3>
        <span class="cardinfo"><span>${age(item.age)}</span><i></i><span>${level(item.level)}</span></span>
      </div>
    </a>${saveButton(lang, item)}
  </article>`;
}

// Ignore short drags and vertical scrolling. Tapping the page buttons always works.
export function swipePage(current, count, dx, dy) {
  if (Math.abs(dx) < 44 || Math.abs(dx) < Math.abs(dy) * 1.6) return current;
  return Math.max(0, Math.min(count - 1, current + (dx < 0 ? 1 : -1)));
}

// A collection holds paper sheets, never a count of the activities they came from.
/** @param {{ id: string, n: number }} item @returns {string[]} one key per physical sheet */
export function sheetKeys(item) {
  return Array.from({ length: item.n }, (_, i) => item.id + '.' + i);
}

/** @param {string[]} selection @param {{ id: string, n: number }} item @returns {string[] | null} null when the change would exceed the sheet limit */
export function changeSelection(selection, item) {
  const group = sheetKeys(item);
  const rest = selection.filter((k) => !group.includes(k));
  if (rest.length < selection.length) return rest;
  return selection.length + group.length <= LIMIT ? selection.concat(group) : null;
}

/** @param {string[]} selection @param {number} index @param {number} step @returns {string[]} */
export function move(selection, index, step) {
  const copy = [...selection];
  const to = index + step;
  if (index >= 0 && index < copy.length && to >= 0 && to < copy.length) {
    [copy[index], copy[to]] = [copy[to], copy[index]];
  }
  return copy;
}

/** @param {string} text @returns {string} search-normalized text (umlaut transliteration) */
export function normalize(text) {
  return text
    .toLowerCase()
    .replace(/ä|ae/g, 'a')
    .replace(/ö|oe/g, 'o')
    .replace(/ü|ue/g, 'u')
    .replace(/ß/g, 'ss')
    .normalize('NFD')
    .replace(/\p{M}/gu, '')
    .replace(/[^\p{L}\d]+/gu, ' ')
    .trim();
}

/** @param {object[]} items @param {{ group?: string, topics?: string[], age?: string, level?: string, q?: string }} filters @returns {object[]} */
export function queryItems(items, { group, topics = [], age, level, q }) {
  // A group page supplies the initial selection. Match each picture once,
  // even when it belongs to more than one selected topic or category.
  const selected = new Set(topics.length ? topics : group ? [group] : []);
  const terms = normalize(q || '')
    .split(' ')
    .filter(Boolean);
  return items.filter(
    (x) =>
      (!selected.size || x.groups.some((key) => selected.has(key))) &&
      (!age || x.age === age) &&
      (!level || x.level === level) &&
      terms.every((term) => (term.length < 3 ? x.words.split(' ').includes(term) : x.words.includes(term))),
  );
}

// Rebuild local paths from checked segments before assigning a URL property.
// Never turn unrestricted text from a page payload into a navigation target.
/** @param {string} value @param {string} role @param {string} [expectedId] @returns {string} */
export function mediaPath(value, role, expectedId) {
  if (typeof value !== 'string' || value.length > 200) throw Error('Invalid media reference');
  const match =
    /^\/media\/([a-z0-9]+(?:-[a-z0-9]+)*)\/((thumb|preview|print)(?:[.-][a-z0-9-]+)?\.(png|webp))$/.exec(
      value,
    );
  if (
    !match ||
    match[1].length > 80 ||
    (expectedId !== undefined && match[1] !== expectedId) ||
    match[3] !== role ||
    match[4] !== (role === 'print' ? 'png' : 'webp')
  ) {
    throw Error('Invalid local media path');
  }
  return '/media/' + encodeURIComponent(match[1]) + '/' + encodeURIComponent(match[2]);
}

/** @param {string} value @returns {string} */
export function topicPath(value) {
  if (value === '/' || value === '/en/') return value === '/' ? '/' : '/en/';
  const match = typeof value === 'string' && /^\/(en\/)?([a-z0-9]+(?:-[a-z0-9]+)*)$/.exec(value);
  if (!match) throw Error('Invalid topic route');
  return (match[1] ? '/en/' : '/') + encodeURIComponent(match[2]);
}

// Error reporting keeps the legacy detail page contract: the same reason
// values and wording as detail.html (English from tools/en.json) and the
// same POST /api/report exchange as js/report.js.
/** @type {{ value: string, de: string, en: string }[]} */
export const reportReasons = [
  { value: 'print', de: 'Drucken funktioniert nicht', en: 'Printing does not work' },
  { value: 'image', de: 'Bild ist abgeschnitten oder fehlerhaft', en: 'The image is cropped or incorrect' },
  { value: 'craft', de: 'Ausschneiden/Kleben passt nicht', en: 'The cut and paste pieces do not fit' },
  { value: 'wrong', de: 'Falsche oder unpassende Vorlage', en: 'Wrong or inappropriate coloring page' },
  { value: 'other', de: 'Anderer Fehler', en: 'Another problem' },
];

/** @param {'de'|'en'} lang @returns {string} report form HTML for the detail dialog */
export function reportForm(lang) {
  const t = translate(lang);
  return `<form data-report-form autocomplete="off"><fieldset class="reportReasons">
    <legend>${t('Was ist das Problem?', 'What went wrong?')}</legend>
    ${reportReasons
      .map(
        (reason, index) =>
          `<label><input type="radio" name="reason" value="${reason.value}"${index === 0 ? ' required' : ''}><span>${esc(t(reason.de, reason.en))}</span></label>`,
      )
      .join('\n    ')}
    </fieldset>
    <p class="reportText" data-report-text hidden>
      <label>${t('Was genau ist das Problem? (optional)', 'What exactly is the problem? (optional)')}
        <textarea name="text" rows="3" maxlength="200" aria-describedby="report-note report-count"></textarea>
      </label>
      <span class="reportHint">
        <span id="report-note">${t('Bitte keine persönlichen Daten angeben.', 'Please leave out personal information.')}</span>
        <span id="report-count">0 / 200</span>
      </span>
    </p>
    <p class="reportStatus" data-report-form-status role="status" aria-live="polite"></p>
    <button type="submit" class="primary" data-report-submit>${t('Melden', 'Report')}</button>
  </form>`;
}

/** @param {string} origin @param {boolean} preview */
export function canSendReport(origin, preview) {
  return !preview && ['https://ausmalwiese.de', 'https://www.ausmalwiese.de'].includes(origin);
}

/** @param {'de'|'en'} lang @returns {{ success: string, error: string }} status lines after a report attempt */
export function reportMessages(lang) {
  const t = translate(lang);
  return {
    success: t('✓ Danke! Deine Meldung wurde gesendet.', '✓ Thank you! Your report was sent.'),
    error: t(
      'Die Meldung konnte nicht gesendet werden. Bitte versuche es später erneut.',
      'Could not send your report. Please try again later.',
    ),
  };
}

/**
 * POST one report exactly like the legacy client; true only when the
 * endpoint answers ok with { ok: true }, false on every failure.
 * @param {(url: string, init: object) => Promise<{ ok: boolean, json: () => Promise<any> }>} send
 * @param {string} id @param {number} page @param {string} reason
 * @param {string} [text] free-text note for the "other" reason; included
 * only when non-empty after trimming, so every other payload stays
 * identical to the legacy one. @returns {Promise<boolean>}
 */
export async function sendReport(send, id, page, reason, text) {
  const note = reason === 'other' && typeof text === 'string' ? text.trim() : '';
  const payload = note ? { id, page, reason, text: note } : { id, page, reason };
  try {
    const response = await send('/api/report', {
      method: 'POST',
      headers: { 'content-type': 'application/json', accept: 'application/json' },
      credentials: 'same-origin',
      cache: 'no-store',
      redirect: 'error',
      referrerPolicy: 'origin',
      signal: AbortSignal.timeout(20000),
      body: JSON.stringify(payload),
    });
    const result = await response.json().catch(() => null);
    return Boolean(response.ok && result?.ok === true);
  } catch {
    return false;
  }
}

// Print counting restores the legacy detail-page contract (js/stats.js
// trackPrint -> POST /api/stats/print-aggregate) that the new UI dropped:
// the worker increments only aggregate totals per page in D1, with the
// connection IP used transiently by its rate limiter and never stored.
// Transport is fetch with keepalive (MDN Request.keepalive, Baseline 2024):
// it outlives the page like sendBeacon, but unlike sendBeacon it can omit
// credentials — a beacon always sends cookies — and can still read the
// { ok: true } confirmation while the page is alive. No retry or fallback
// resend: an unconfirmed write may already have committed server-side.
/** @param {string} origin @param {boolean} preview */
export function canCountPrint(origin, preview) {
  return canSendReport(origin, preview);
}

/**
 * Count one print action for one page; true only when the endpoint
 * answers ok with { ok: true }, false on every failure. Never throws:
 * telemetry must never prevent the print dialog from opening.
 * @param {(url: string, init: object) => Promise<{ ok: boolean, json: () => Promise<any> }>} send
 * @param {string} id @returns {Promise<boolean>}
 */
export async function trackPrint(send, id) {
  if (typeof id !== 'string' || !/^[0-9]{7}$/.test(id)) return false;
  try {
    const response = await send('/api/stats/print-aggregate', {
      method: 'POST',
      headers: { 'content-type': 'application/json', accept: 'application/json' },
      credentials: 'omit',
      keepalive: true,
      cache: 'no-store',
      redirect: 'error',
      referrerPolicy: 'origin',
      body: JSON.stringify({ page_id: id }),
    });
    const result = await response.json().catch(() => null);
    return Boolean(response.ok && result?.ok === true);
  } catch {
    return false;
  }
}
