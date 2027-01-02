import test from 'node:test';
import assert from 'node:assert/strict';
import {
  canCountPrint,
  canSendReport,
  changeSelection,
  detailPage,
  move,
  swipePage,
  normalize,
  HOME_GRID,
  RECENT,
  RELATED,
  homeOrder,
  homePicks,
  otherPictures,
  queryItems,
  pictureLink,
  reportForm,
  reportMessages,
  reportReasons,
  sendReport,
  sheetKeys,
  trackPrint,
  card,
  mediaPath,
  topicPath,
} from '../assets/shared.mjs';
import { categoryIcon, topicIcon, topicIcons } from '../lib/topic-art.ts';
import { weekKey } from '../assets/season.mjs';
import { schedule, seasonalTopics } from '../assets/dates.mjs';
import { filterPath, inSeason, shortcutTopics, validTopics } from '../assets/topics.mjs';
import { fitA4InkBounds, printFooterCopy } from '../assets/print.mjs';
import { protection, routeClosed, routeDetail, withPageNonce } from '../lib/route.ts';
import { localPath } from '../lib/catalog.ts';
import { legalContent } from '../lib/legal.ts';
import { consentPanel, consentSettings, headersTxt, robotsTxt, sitemapXml } from '../lib/shell.ts';
import {
  CONSENT_KEY,
  createAnalytics,
  detailCountPath,
  homeCountPath,
  kitaCountPath,
  optOutCookie,
} from '../assets/analytics.mjs';
import { seoText } from '../lib/seo.ts';
import { allowedHost } from '../server.ts';
import { readFileSync } from 'node:fs';

test('shared picture links retain language, leading zeros and the selected sheet only', () => {
  assert.equal(
    pictureLink('https://ausmalwiese.de', 'de', '0492869', 1),
    'https://ausmalwiese.de/detail?id=0492869',
  );
  assert.equal(
    pictureLink('https://ausmalwiese.de', 'en', '9876845', 2),
    'https://ausmalwiese.de/en/detail?id=9876845#p2',
  );
  assert.equal(
    pictureLink('http://127.0.0.1:18765', 'de', 'cp-000008', 1),
    'http://127.0.0.1:18765/detail?id=cp-000008',
  );
});

test('old report links and new share links select the intended physical sheet', () => {
  const page = (suffix: string) => detailPage(new URL('https://ausmalwiese.de/detail?id=9876845' + suffix), 2);
  assert.equal(page('&page=2'), 2);
  assert.equal(page('#p2'), 2);
  assert.equal(page('&page=1#p2'), 2);
  for (const bad of ['', '&page=3', '&page=2&page=1', '&page=2.0', '#p0', '#p123']) assert.equal(page(bad), 1);
});

test('five physical sheets, no partial addition, stable slot order', () => {
  const owl = { id: '9876845', n: 2 },
    writing = { id: '6828876', n: 3 };
  const basket = changeSelection(sheetKeys(owl), writing);
  assert.deepEqual(basket, ['9876845.0', '9876845.1', '6828876.0', '6828876.1', '6828876.2']);
  assert.equal(changeSelection(basket, { id: '3147286', n: 1 }), null);
  assert.equal(changeSelection([], { id: '3147286', n: 6 }), null);
  assert.deepEqual(move(basket, 0, -1), basket);
  assert.deepEqual(move(basket, 4, 1), basket);
  const reordered = move(basket, 2, -1);
  assert.equal(reordered[1], '6828876.0');
  assert.equal(basket[1], '9876845.1');
  assert.deepEqual(changeSelection(reordered, owl), sheetKeys(writing));
  assert.deepEqual(changeSelection(reordered.slice(1), owl), sheetKeys(writing));
});

test('page swipes respect direction, scroll, the first and last sheet and tap jitter', () => {
  assert.equal(swipePage(0, 5, -85, 8), 1);
  assert.equal(swipePage(3, 5, 95, -15), 2);
  assert.equal(swipePage(0, 5, 120, 0), 0);
  assert.equal(swipePage(4, 5, -150, 0), 4);
  assert.equal(swipePage(0, 1, -70, 0), 0);
  for (const [dx, dy] of [
    [0, 0],
    [8, 6],
    [43, 0],
    [-4, 220],
    [70, -68],
  ]) {
    assert.equal(swipePage(2, 5, dx, dy), 2);
  }
});

test('German transliterations, compound filters, and escaped card titles', () => {
  assert.equal(normalize('Kätzchen über Öl & Straße'), normalize('Kaetzchen ueber Oel strasse'));
  const item = {
    id: '0123456',
    title: 'Kätzchen <b> & "Öl"',
    n: 1,
    age: '3-6',
    level: 'easy',
    words: normalize('Kätzchen Katze kitten cat'),
    groups: ['tiere'],
    thumb: '/media/0123456/thumb.webp',
  };
  assert.deepEqual(queryItems([item], { group: 'tiere', age: '3-6', level: 'easy', q: 'KAETZCHEN kitten' }), [
    item,
  ]);
  for (const filter of [{ group: 'winter' }, { age: '4-8' }, { level: 'normal' }, { q: 'dog' }]) {
    assert.equal(queryItems([item], filter).length, 0);
  }
  const html = card('en', item);
  assert.match(html, /href="\/en\/detail\?id=0123456"/);
  assert.ok(html.includes('Kätzchen &lt;b&gt; &amp; &quot;Öl&quot;'));
  assert.ok(!html.includes('<b>'));
});

test('new activities lead once in catalogue order, even when also featured', () => {
  const recent = ['0000123', '8529944', 'cp-000009', '0000004'];
  const picks = ['5252525', '0000004', '6111111', 'cp-000009', '8529944', '0000123'];
  const items = picks.map((id) => ({ id, n: id === '0000123' ? 3 : 1 }));
  const { latest, ordered } = homeOrder(items, recent);
  assert.deepEqual(latest.map((item) => item.id), recent);
  assert.equal(latest[0].n, 3);
  assert.deepEqual(ordered.map((item) => item.id), [...recent, '5252525', '6111111']);
  assert.deepEqual(items.map((item) => item.id), picks, 'the topic and category order must stay intact');
  assert.equal(homeOrder(items, []).ordered, items);
});

test('a filter keeps only matching new pictures and never reserves empty positions', () => {
  const items = ['other', 'last', 'first'].map((id) => ({ id, age: id === 'last' ? '4-8' : '3-6' }));
  const recent = ['first', 'last'];
  const subset = queryItems(items, { age: '3-6' });
  const { latest, ordered } = homeOrder(subset, recent);
  assert.deepEqual(latest, [items[2]]);
  assert.deepEqual(ordered, [items[2], items[0]]);
  assert.deepEqual(homeOrder([], recent), { latest: [], ordered: [] });
});

test('home picks rotate without replacement and survive a language change or Back', () => {
  assert.deepEqual([RECENT, HOME_GRID, RELATED], [10, 8, 10]);
  const pool = Array.from({ length: 30 }, (_, i) => ({ id: String(i), title: 'DE ' + i }));
  const first = homePicks(pool, [], false, () => 0.6).map((item) => item.id);
  const next = homePicks(pool, first, false, () => 0.3).map((item) => item.id);
  assert.equal(first.length, 8);
  assert.equal(new Set([...first, ...next]).size, 16);
  const en = pool.map(({ id }) => ({ id, title: 'EN ' + id }));
  const back = homePicks(en, first, true);
  assert.deepEqual(back.map((item) => item.title), first.map((id) => 'EN ' + id));
  const order = homeOrder(pool, first).ordered;
  assert.deepEqual(order.slice(0, 8).map((item) => item.id), first);
  assert.equal(new Set(order).size, pool.length);
  assert.deepEqual(pool.map((item) => item.id), Array.from({ length: 30 }, (_, i) => String(i)));
});

test('a short or changed pool ignores missing and duplicate saved IDs', () => {
  const pool = ['a', 'b', 'c'].map((id) => ({ id }));
  const previous = ['gone', 'b', 'b', 'c'];
  assert.deepEqual(homePicks(pool, previous, false).map((x) => x.id), ['a', 'b', 'c']);
  assert.deepEqual(homePicks(pool, previous, true).map((x) => x.id), ['b', 'c', 'a']);
  assert.deepEqual(homePicks([], previous, false), []);
});

test('same-topic suggestions continue after the open picture and wrap only once', () => {
  const members = Array.from({ length: 24 }, (_, i) => ({ id: String(i) }));
  const related = otherPictures(members, '19');
  assert.equal(related.length, 23);
  assert.equal(new Set(related).size, 23);
  assert(!related.includes(members[19]));
  assert.deepEqual(related.slice(0, 10), [...members.slice(20), ...members.slice(0, 6)]);
  assert.deepEqual(related.slice(20), members.slice(16, 19));
  assert.deepEqual(otherPictures(members, 'unknown'), []);
  assert.deepEqual(otherPictures([{ id: 'only' }], 'only'), []);
});

test('Berlin week boundary across New Year and summer time', () => {
  assert.equal(weekKey(new Date('2027-01-03T23:09:59Z')), '2026-W53');
  assert.equal(weekKey(new Date('2027-01-03T23:10:00Z')), '2027-W01');
  assert.equal(weekKey(new Date('2026-07-05T22:09:59Z')), '2026-W27');
  assert.equal(weekKey(new Date('2026-07-05T22:10:00Z')), '2026-W28');
});

test('topics form a union, with search, difficulty and age intersecting that union', () => {
  const dino = { groups: ['tiere', 'dinosaurier'], age: '3-6', level: 'easy', words: 'baby dino' };
  const unicorn = { groups: ['einhoerner'], age: '4-8', level: 'normal', words: 'baby einhorn' };
  const car = { groups: ['fahrzeuge'], age: '3-6', level: 'easy', words: 'baby auto' };
  const items = [dino, unicorn, car];
  const topics = ['dinosaurier', 'tiere', 'einhoerner', 'tiere'];
  assert.deepEqual(queryItems(items, { topics }), [dino, unicorn]);
  assert.deepEqual(queryItems(items, { topics, q: 'baby', age: '3-6' }), [dino]);
  assert.deepEqual(queryItems(items, { topics, q: 'baby', level: 'normal' }), [unicorn]);
  assert.deepEqual(queryItems(items, { topics, q: 'auto' }), []);
  assert.deepEqual(queryItems(items, { topics: [] }), items);
});

test('one choice uses its localized URL, multiple choices are stable, deduplicated and shareable', () => {
  const groups = new Map([
    ['dinosaurier', { label: 'Dinosaurs', href: '/en/dinosaurs', count: 8 }],
    ['tiere', { label: 'Animals', href: '/en/animals', count: 21 }],
  ]);
  const base = { q: '', age: '', level: '', topics: [] as string[] };
  assert.equal(filterPath('en', groups, base), '/en/');
  assert.equal(filterPath('en', groups, { ...base, topics: ['tiere', 'tiere', 'missing'] }), '/en/animals');
  const topics = ['tiere', 'dinosaurier', 'tiere', '__proto__', 'fake'];
  const expected = '/en/?topic=dinosaurier&topic=tiere&q=foo+%26+bar&age=3-6&level=easy';
  const selection = { topics, q: 'foo & bar', age: '3-6', level: 'easy' };
  assert.equal(filterPath('en', groups, selection), expected);
  assert.equal(filterPath('en', groups, { ...selection, topics: [...topics].reverse() }), expected);
  const params = new URL(expected, 'https://ausmalwiese.de').searchParams;
  assert.deepEqual(validTopics(groups, params.getAll('topic')), ['dinosaurier', 'tiere']);
  assert.throws(() => filterPath('en', new Map([
    ['tiere', { label: 'Animals', href: '//unrelated.invalid/', count: 1 }],
  ]), { ...base, topics: ['tiere'] }));
});

test('seasonal shortcuts respect Berlin days, movable feasts, fallbacks and fresh year boundaries', () => {
  const cases = [
    ['2026-12-31T22:59Z', 'silvester'], ['2026-12-31T23:00Z', 'winter'],
    ['2027-01-15', 'winter'], ['2027-02-08', 'fasching'], ['2027-02-10', 'blumen'],
    ['2027-03-13', 'fruehling'], ['2027-03-14', 'ostern'], ['2027-03-29', 'ostern'],
    ['2027-03-29T22:00Z', 'fruehling'], ['2028-04-16', 'ostern'], ['2027-05-09', 'muttertag'],
    ['2027-05-31T22:00Z', 'sommer'], ['2027-09-10', 'herbst'],
    ['2027-10-31', 'halloween'], ['2027-11-01', 'sankt-martin'], ['2027-11-12', 'herbst'],
    ['2027-11-28', 'advent'], ['2027-12-06', 'nikolaus'], ['2027-12-07', 'advent'],
    ['2027-12-26', 'weihnachten'], ['2027-12-27', 'silvester'],
  ];
  for (const [date, id] of cases) assert.equal(seasonalTopics(new Date(date))[0], id, date);
  const groups = new Map([['fruehling', { label: 'Spring', href: '/en/spring', count: 2 }]]);
  assert.deepEqual(inSeason(groups, new Date('2027-03-28')), ['fruehling']);
  assert.deepEqual(inSeason(groups, new Date('2027-08-03')), []);
});

test('the first three phone links start with two timely choices and animals, ahead of the same desktop links', () => {
  const regular = ['tiere', 'dinosaurier', 'einhoerner', 'fahrzeuge'];
  const groups = new Set([...regular, 'lernen', 'sport', 'ausschneiden', 'fruehling', 'blumen',
    'ostern', 'sommer', 'herbst', 'wetter', 'halloween', 'winter', 'weihnachten']);
  const cases = [
    ['2027-01-02', 'winter', 'ausschneiden'],
    ['2027-03-13', 'fruehling', 'blumen'],
    ['2027-03-14', 'ostern', 'fruehling'],
    ['2027-07-12', 'sommer', 'sport'],
    ['2027-09-10', 'herbst', 'wetter'],
    ['2027-10-31', 'halloween', 'herbst'],
    ['2027-12-24', 'weihnachten', 'winter'],
  ];
  for (const [date, first, second] of cases) {
    const row = shortcutTopics(groups, new Date(date));
    assert.deepEqual(row.map((entry) => entry.id), [first, second, ...regular], date);
    assert.deepEqual(row.filter((entry) => entry.seasonal).map((entry) => entry.id), [first, second]);
  }
  groups.delete('ostern');
  assert.deepEqual(inSeason(groups, new Date('2027-03-28')), ['fruehling', 'blumen']);
  groups.delete('blumen');
  const short = shortcutTopics(groups, new Date('2027-03-28'));
  assert.deepEqual(short.map((entry) => entry.id), ['fruehling', ...regular, 'lernen']);
  assert.deepEqual(shortcutTopics(new Set(['tiere']), new Date('2027-01-01')), [{ id: 'tiere', seasonal: false }]);
});

test('calendar uses Berlin civil days and correctly moves Easter', () => {
  const b = schedule('en', new Date('2026-12-31T23:01:00Z'));
  assert.deepEqual([b.year, b.month, b.next[0].name], [2027, 1, 'New Year’s Day']);
  assert.equal(b.moving.ostern, 3);
  assert.equal(schedule('de', new Date('2026-01-01')).moving.ostern, 4);
  assert.equal(schedule('de', new Date('2026-12-28')).next[0].name, 'Silvester');
});

test('print geometry keeps all visible ink clear of the footer in both orientations', () => {
  for (const [w, h, W, H] of [
    [2480, 3508, 210, 297],
    [3508, 2480, 297, 210],
  ]) {
    for (const bounds of [
      { left: 0, top: 0, right: w - 1, bottom: h - 1 },
      { left: 200, top: 500, right: 2110, bottom: 1750 },
    ]) {
      const { scale, offsetX, offsetY } = fitA4InkBounds(bounds, w, h);
      assert.ok(scale > 0 && scale <= 1);
      assert.ok(offsetX + ((bounds.left * W) / w) * scale >= 16.999);
      assert.ok(offsetY + ((bounds.top * H) / h) * scale >= 16.999);
      assert.ok(offsetX + (((bounds.right + 1) * W) / w) * scale <= W - 16.999);
      assert.ok(offsetY + (((bounds.bottom + 1) * H) / h) * scale <= H - 40.999);
    }
  }
  assert.equal(fitA4InkBounds(null, 2480, 3508), null);
  assert.equal(fitA4InkBounds({ left: 0, top: 0, right: 299, bottom: 419 }, 300, 420), null);
});

test('print footer mirrors the live brand prompt, fallback and counted QR assets', () => {
  assert.deepEqual(printFooterCopy('de'), {
    question: 'Noch mehr Ausmalbilder?',
    scan: 'Einfach scannen!',
    fallback: 'auf ausmalwiese.de',
    url: 'ausmalwiese.de',
    alt: 'QR-Code: https://ausmalwiese.de/q',
  });
  assert.deepEqual(printFooterCopy('en'), {
    question: 'More coloring pages?',
    scan: 'Scan here!',
    fallback: 'at ausmalwiese.de/en/',
    url: 'ausmalwiese.de',
    alt: 'QR-Code: https://ausmalwiese.de/en/q',
  });
  for (const [preview, live] of [
    ['qr-de.svg', 'ausmalwiese-qr-dots.svg'],
    ['qr-en.svg', 'ausmalwiese-qr-dots-en.svg'],
  ]) {
    const previewBytes = readFileSync(new URL('../assets/' + preview, import.meta.url));
    const liveBytes = readFileSync(new URL('../../assets/' + live, import.meta.url));
    assert.ok(previewBytes.equals(liveBytes), preview + ' must stay byte-identical to ' + live);
  }
  const de = readFileSync(new URL('../assets/qr-de.svg', import.meta.url), 'utf8');
  const en = readFileSync(new URL('../assets/qr-en.svg', import.meta.url), 'utf8');
  const titleOf = (svg) => svg.match(/<title[^>]*>([^<]+)<\/title>/)?.[1];
  assert.equal(titleOf(de), 'Ausmalwiese \u2013 https://ausmalwiese.de/q');
  assert.equal(titleOf(en), 'Ausmalwiese \u2013 https://ausmalwiese.de/en/q');
});

test('preserves canonical IDs, rejects ambiguous requests and redirects retired aliases only', () => {
  const ids = new Set(['cp-000008', '0012345', '3147286']);
  const aliases = { 'cp-000008': '3147286', 'retired-id': '3147286', stale: '9999999' };
  const route = (path: string): { status: number; path?: string; location?: string } | null =>
    routeDetail(new URL(path, 'https://example.org'), ids, aliases);
  assert.equal(route('/detail?id=cp-000008').status, 200);
  assert.equal(route('/en/detail?id=0012345').path, '/_sheets/en/0012345');
  assert.equal(route('/detail?id=retired-id').location, '/detail?id=3147286');
  assert.equal(route('/en/detail.html?id=3147286').location, '/en/detail?id=3147286');
  assert.equal(route('/en/detail?id=wrong').path, '/en/404');
  for (const query of [
    '',
    'id=',
    'id=stale',
    'id=3147286&id=3147286',
    'id=..%2F3147286',
    'id=toString',
    'id=3147286%0A',
  ]) {
    assert.equal(route('/detail?' + query).status, 404);
  }
  assert.equal(route('/en/animals'), null);
  assert.equal(localPath('en', 'kita/herbst'), '/en/preschool/autumn');
  assert.equal(localPath('de', 'natur'), '/essen-natur');
  assert.equal(localPath('en', 'kalender'), '/en/calendar');
});

test('closed statistics pages answer with the styled 404 in both languages', () => {
  const closed = (path: string) => routeClosed(new URL(path, 'https://example.org'));
  for (const path of ['/traffic', '/traffic/', '/traffic.html', '/stats', '/stats/', '/stats.html'])
    assert.deepEqual(closed(path), { status: 404, path: '/404' }, path);
  for (const path of ['/en/traffic', '/en/traffic/', '/en/stats', '/en/stats.html'])
    assert.deepEqual(closed(path), { status: 404, path: '/en/404' }, path);
  for (const path of ['/trafficx', '/traffic/foo', '/stats-2026', '/en/animals', '/detail'])
    assert.equal(closed(path), null, path);
});

test('preview never binds a wildcard, public address or hostname', () => {
  for (const host of [
    '0.0.0.0',
    '::',
    '::1',
    '8.8.8.8',
    'example.org',
    '172.32.0.1',
    '169.254.2.3',
    '192.168.01.20',
  ]) {
    assert.equal(allowedHost(host), false);
  }
  for (const host of ['127.0.0.1', '192.168.1.5', '172.16.0.1', '10.20.30.40'])
    assert.equal(allowedHost(host), true);
});

test('page data can only select local media for the intended activity and role', () => {
  const cases = [
    ['/media/cp-000008/thumb.webp', 'thumb', 'cp-000008'],
    ['/media/0012345/preview-2.webp', 'preview', '0012345'],
    ['/media/1234567/print-2-a4-safe-' + 'a'.repeat(64) + '.png', 'print', '1234567'],
  ];
  for (const [url, role, id] of cases) assert.equal(mediaPath(url, role, id), url);
  for (const invalid of [
    'https://example.org/a.png',
    '//example.org',
    '/media/x/../print.png',
    '/media/abc/print.png?x=1',
    '/media/abc/preview.png',
    '/media/abc/print.webp',
  ]) {
    assert.throws(() => mediaPath(invalid, 'print'));
  }
  assert.throws(() => mediaPath(cases[1][0], 'preview', '1234567'));
  assert.equal(topicPath('/en/st-martins-day'), '/en/st-martins-day');
  assert.equal(topicPath('/tiere'), '/tiere');
  assert.throws(() => topicPath('//example.org/topic'));
});

test('every catalogue topic has a distinct, self-contained illustration in both languages', () => {
  const registry = JSON.parse(readFileSync(new URL('../../metadata/topics.json', import.meta.url), 'utf8'));
  // The checked-in sample is a subset. verify-build also checks the live registry.
  const ids = Object.keys(topicIcons);
  assert.equal(ids.length, 49);
  for (const { id } of registry.topics) assert.ok(ids.includes(id), id);
  const pictures = ids.map(topicIcon);
  const categories = ['animals', 'letters', 'crown', 'season', 'leaf', 'car', 'learn'].map((key) => categoryIcon(key));
  const artwork = [...pictures, ...categories].map((svg) => svg.slice(svg.indexOf('>') + 1));
  assert.equal(new Set(artwork).size, ids.length + categories.length);
  for (const svg of [...pictures, ...categories]) {
    assert.match(svg, /viewBox="0 0 40 40"/);
    assert.match(svg, /aria-hidden="true" focusable="false"/);
    assert.match(svg, /fill="#/);
    assert.doesNotMatch(svg, /undefined|<script|<image|<text|href=|url\(| on\w+=/i);
  }
  for (const [id, key] of [['dinosaurier', 'dino'], ['einhoerner', 'unicorn'], ['winter', 'winter']]) {
    assert.equal(topicIcon(id).replace(/^<svg[^>]*>/, ''), categoryIcon(key).replace(/^<svg[^>]*>/, ''));
  }
  assert.throws(() => topicIcon('constructor'));
  assert.throws(() => categoryIcon('unknown'));
  const browser = readFileSync(new URL('../assets/shared.mjs', import.meta.url), 'utf8');
  assert.doesNotMatch(browser, /topicIcons|colorIcons|topic-art/);
});

test('modern web platform guard: layers, container queries, oklch, view transitions, popover', () => {
  const css = readFileSync(new URL('../assets/style.css', import.meta.url), 'utf8');
  assert.match(css, /@layer /);
  assert.match(css, /@container /);
  assert.ok((css.match(/oklch\(/g) || []).length >= 5, 'oklch tokens missing');
  assert.ok((css.match(/color-mix\(/g) || []).length >= 3, 'color-mix derivations missing');
  assert.match(css, /::view-transition-new\(root\)/);
  assert.match(css, /@starting-style/);
  assert.ok((css.match(/@media/g) || []).length <= 12, 'media query budget exceeded');
  const shellSource = readFileSync(new URL('../lib/shell.ts', import.meta.url), 'utf8');
  assert.match(shellSource, /prefers-reduced-motion: no-preference[^<]+@view-transition\{navigation:auto\}/);
  const transition = shellSource.indexOf('@view-transition');
  assert.ok(transition > 0 && transition < shellSource.indexOf('rel="stylesheet"'));
  assert.match(shellSource, /popover/);
  assert.match(shellSource, /popovertarget/);
});

test('loupe opens the picture fitted once, with no second larger zoom level', () => {
  const app = readFileSync(new URL('../assets/app.mjs', import.meta.url), 'utf8');
  const zoomBody = app.slice(app.indexOf('function zoom()'), app.indexOf('async function share'));
  assert.match(zoomBody, /extra\(/);
  assert.match(zoomBody, /class="zoomArea"/);
  assert.match(zoomBody, /<img /);
  assert.ok(!zoomBody.includes('<button'), 'loupe image container must not be a button');
  assert.ok(!zoomBody.includes('aria-pressed'), 'loupe image must not toggle a pressed state');
  assert.ok(!app.includes("classList.toggle('large')"), 'second zoom level toggle must be gone');
  const css = readFileSync(new URL('../assets/style.css', import.meta.url), 'utf8');
  assert.ok(!css.includes('.large'), 'large zoom CSS rules must be gone');
  assert.ok(!css.includes('zoom-out'), 'zoom-out cursor only served the large mode');
});

test('legal pages share the provider address and keep contact available without scripts', () => {
  const deImprint = legalContent('de', 'impressum');
  assert.ok(deImprint.includes('<h1>Impressum</h1>'));
  assert.ok(deImprint.includes('Andris Rožkalns'));
  assert.ok(deImprint.includes('Meylantstraße 10'));
  const enImprint = legalContent('en', 'impressum');
  assert.ok(enImprint.includes('<h1>Legal notice</h1>'));
  assert.ok(enImprint.includes('Provider and contact details'));
  assert.ok(enImprint.includes('Andris Rožkalns'), 'untranslated names stay as they are');
  const dePrivacy = legalContent('de', 'datenschutz');
  assert.ok(dePrivacy.includes('<h1>Datenschutzerklärung</h1>'));
  assert.ok(dePrivacy.includes('Andris Rožkalns'));
  const enPrivacy = legalContent('en', 'datenschutz');
  assert.ok(enPrivacy.includes('<h1>Privacy policy</h1>'));
  assert.ok(enPrivacy.includes('1. Data controller'));
  for (const body of [deImprint, enImprint, dePrivacy, enPrivacy]) {
    assert.match(body, /<!--email_off--><a href="mailto:[^"]+">[^<]+<\/a><!--\/email_off-->/);
    assert(!body.includes('/cdn-cgi/l/email-protection'));
  }
  assert.equal(localPath('de', 'impressum'), '/impressum');
  assert.equal(localPath('en', 'impressum'), '/en/legal-notice');
  assert.equal(localPath('de', 'datenschutz'), '/datenschutz');
  assert.equal(localPath('en', 'datenschutz'), '/en/privacy-policy');
});

test('both privacy notices describe the Pages UI, current retention and no legacy controls', () => {
  const de = legalContent('de', 'datenschutz');
  const en = legalContent('en', 'datenschutz');
  assert.match(de, /Anderer Fehler[\s\S]*200 Zeichen/);
  assert.match(en, /Another problem[\s\S]*200 characters/);
  assert.match(de, /Sobald wir die Meldung bearbeitet haben, löschen wir die E-Mail/);
  assert.match(en, /Once we have dealt with the report, we delete the email/);
  assert.doesNotMatch(en, /Verantwortlicher|Besucherzahlen|Besucherinnen|Auskunft|Datenschutz|Deutschland/);
  for (const body of [de, en]) {
    for (const marker of ['sessionStorage', 'HMAC-SHA-256', 'Cloudflare D1', 'cf_clearance'])
      assert(body.includes(marker));
    assert.match(body, /GoatCounter/);
    assert.doesNotMatch(body, /Analytics settings|Analyse-Einstellungen|Gefällt mir|\bLikes?\b/i);
  }
});

test('production crawl surface: open robots and a paired hreflang sitemap', () => {
  const closed = robotsTxt(false);
  assert.ok(closed.includes('Disallow: /') && !closed.includes('Sitemap:'));
  const open = robotsTxt(true);
  assert.ok(open.includes('Allow: /') && !open.includes('Disallow'));
  assert.ok(open.includes('Sitemap: https://ausmalwiese.de/sitemap.xml'));
  const xml = sitemapXml([
    { key: '' },
    { key: 'themen' },
    { key: 'impressum' },
    { item: { id: '1234567' } },
  ]);
  const locs = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
  assert.equal(locs.length, 8);
  for (const url of [
    'https://ausmalwiese.de/impressum',
    'https://ausmalwiese.de/en/legal-notice',
    'https://ausmalwiese.de/detail?id=1234567',
    'https://ausmalwiese.de/en/detail?id=1234567',
  ])
    assert.ok(locs.includes(url), url);
  for (const [, loc, cluster] of xml.matchAll(/<url><loc>([^<]+)<\/loc>([\s\S]*?)<\/url>/g)) {
    const alternates = Object.fromEntries(
      [...cluster.matchAll(/hreflang="(de|en|x-default)" href="([^"]+)"/g)].map(([, l, href]) => [l, href]),
    );
    assert.equal(alternates['x-default'], alternates.de, loc);
    assert.ok(alternates.de && alternates.en, loc);
  }
});

test('sitemap carries image entries for detail pages in both languages', () => {
  const xml = sitemapXml([
    {
      item: {
        id: '1234567',
        pages: [{ preview: '/media/1234567/preview.webp' }, { preview: '/media/1234567/preview-2.webp' }],
      },
    },
    { key: 'themen' },
  ]);
  assert.ok(xml.includes('xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"'));
  const blocks = [...xml.matchAll(/<url><loc>([^<]+)<\/loc>([\s\S]*?)<\/url>/g)];
  const details = blocks.filter(([, loc]) => loc.includes('detail'));
  assert.equal(details.length, 2);
  for (const [, , cluster] of details) {
    assert.equal((cluster.match(/<image:image>/g) ?? []).length, 2);
    assert.ok(
      cluster.includes('<image:loc>https://ausmalwiese.de/media/1234567/preview.webp</image:loc>'),
    );
    assert.ok(
      cluster.includes('<image:loc>https://ausmalwiese.de/media/1234567/preview-2.webp</image:loc>'),
    );
  }
  const topics = blocks.find(([, loc]) => loc.endsWith('/themen'));
  assert.ok(topics && !topics[2].includes('<image:image>'));
});

test('production HTML gets an independent CSP nonce, without allowing arbitrary inline scripts', async () => {
  const key = 'Content-Security-Policy';
  const policy = protection[key];
  const headers = {
    [key]: policy,
    'Content-Type': 'text/html; charset=utf-8',
    'Cache-Control': 'public, max-age=0, must-revalidate',
    ETag: '"old"',
    'Last-Modified': 'Tue, 29 Dec 2026 10:00:00 GMT',
  };
  const page = (status: number) => withPageNonce(new Response('page', { status, headers }));
  const first = page(200);
  const other = page(200);
  assert.notEqual(first.headers.get(key), other.headers.get(key));
  for (const response of [first, other, page(404)]) {
    const csp = response.headers.get(key);
    assert.match(csp, /script-src 'self' 'nonce-[A-Za-z0-9+/]{22}==';/);
    assert.equal(csp.replace(/ 'nonce-[^']+'/, ''), policy);
    assert.equal(response.headers.get('Cache-Control'), 'private, no-cache');
    assert(!response.headers.has('ETag') && !response.headers.has('Last-Modified'));
    assert.equal(await response.text(), 'page');
  }
  assert.equal(page(404).status, 404);
  const head = withPageNonce(new Response(null, { headers }));
  assert.equal(head.body, null);
  for (const response of [
    new Response('{}', { headers: { ...headers, 'Content-Type': 'application/json' } }),
    new Response(null, { headers, status: 301 }),
    new Response('page', { headers: { ...headers, [key]: "script-src 'none'" } }),
  ]) assert.equal(withPageNonce(response), response);
});

test('headers: test build keeps one closed block, production splits security and cache rules', () => {
  const blocks = (text: string): Map<string, string> => {
    const map = new Map<string, string>();
    let head = '';
    for (const line of text.split('\n')) {
      if (line && !line.startsWith(' ')) head = line;
      else if (line.startsWith('  ') && head)
        map.set(head, (map.get(head) ?? '') + line.trim() + '\n');
    }
    return map;
  };
  const closedBlocks = blocks(headersTxt(false));
  assert.deepEqual([...closedBlocks.keys()], ['/*']);
  assert.ok(closedBlocks.get('/*')?.includes('X-Robots-Tag: noindex, nofollow'));
  assert.ok(closedBlocks.get('/*')?.includes('Cache-Control: no-cache'));

  const open = headersTxt(true);
  assert.ok(!open.includes('X-Robots-Tag'));
  const openBlocks = blocks(open);
  const star = openBlocks.get('/*') ?? '';
  assert.ok(star.includes('X-Content-Type-Options: nosniff'));
  assert.ok(star.includes('Referrer-Policy: same-origin'));
  assert.ok(star.includes('Content-Security-Policy:'));
  assert.ok(star.includes("frame-ancestors 'none'"));
  assert.ok(
    !star.includes('Cache-Control'),
    '/* must not carry Cache-Control: Pages merges it into every matching rule',
  );
  const revalidate = 'Cache-Control: public, max-age=0, must-revalidate\n';
  for (const path of [
    '/',
    '/en/',
    '/:page',
    '/en/:page',
    '/kita/*',
    '/en/preschool/*',
    '/seite/:number',
    '/en/page/:number',
    '/:group/seite/:number',
    '/en/:group/page/:number',
    '/assets/:file',
    '/data/:file',
  ])
    assert.equal(openBlocks.get(path), revalidate, path);
  for (const json of ['/catalog.json', '/topics.json', '/categories.json', '/category-topics.json'])
    assert(!openBlocks.has(json), json + ' already matches /:page');
  const immutable = 'Cache-Control: public, max-age=31536000, immutable\n';
  assert.equal(openBlocks.get('/media/*'), immutable);
  assert.equal(openBlocks.get('/assets/fonts/*'), immutable);
  assert(!openBlocks.has('/assets/*'), 'fonts must not inherit the short-lived asset cache rule');
  assert.equal(openBlocks.get('/sitemap.xml'), '! Cache-Control\nCache-Control: public, max-age=3600\n');
  assert.ok(!open.includes('/css/') && !open.includes('/js/'), 'no legacy asset rules');
});

test("group pages reuse the live SEO copy in both languages", () => {
  const de = seoText("de", "dinosaurier");
  assert.equal(de?.title, "Kostenlose Dinosaurier-Ausmalbilder zum Ausdrucken");
  assert.equal(de?.h1, "Kostenlose Dinosaurier-Ausmalbilder zum Ausdrucken");
  assert.match(de?.description ?? "", /^Kostenlose Dinosaurier-Ausmalbilder für Kinder: T-Rex/);
  assert.match(de?.intro ?? "", /^Dinosaurier-Ausmalbilder für Kinder: Entdecke fröhliche Dinos/);
  assert.equal(de?.guide?.heading, "Freundliche Dinos für kleine Forscher");
  assert.equal(de?.guide?.paragraphs.length, 1);
  const en = seoText("en", "dinosaurier");
  assert.equal(en?.title, "Free printable dinosaur coloring pages");
  assert.equal(en?.h1, "Free printable dinosaur coloring pages");
  assert.match(en?.description ?? "", /^Free dinosaur coloring pages for kids: T\. rex/);
  assert.match(en?.intro ?? "", /^Dinosaur coloring pages for kids: Discover happy dinosaurs/);
  assert.equal(en?.guide?.heading, "Friendly dinosaurs for little explorers");
  // Categories carry title, H1, description and intro but no guide section.
  assert.equal(seoText("de", "tiere")?.h1, "Kostenlose Tier-Ausmalbilder zum Ausdrucken");
  assert.equal(seoText("de", "tiere")?.guide, undefined);
  assert.equal(seoText("en", "herbst")?.h1, "Free printable autumn coloring pages");
  assert.equal(seoText("de", "herbst")?.guide, undefined);
  // The catalogue id "natur" reads its copy from essen-natur.html.
  assert.equal(seoText("de", "natur")?.h1, "Essen & Natur Ausmalbilder");
  assert.equal(seoText("en", "natur")?.h1, "Food and nature coloring pages");
  // Fasching gained its landing copy with the 2027-01 SEO fixes.
  assert.equal(seoText("de", "fasching")?.h1, "Kostenlose Fasching-Ausmalbilder zum Ausdrucken");
  assert.equal(seoText("en", "fasching")?.h1, "Free printable carnival coloring pages");
  assert.equal(
    seoText("en", "fasching")?.guide?.heading,
    "Dressing up and celebrating: carnival designs for little jesters",
  );
  // The remaining seven registry topics gained their landing copy in the
  // same 2027-01 SEO series, so every topic now resolves real copy.
  assert.equal(seoText("de", "silvester")?.h1, "Kostenlose Silvester-Ausmalbilder zum Ausdrucken");
  assert.equal(seoText("en", "silvester")?.h1, "Free printable New Year's Eve coloring pages");
  assert.equal(seoText("de", "muttertag")?.h1, "Kostenlose Muttertag-Ausmalbilder zum Ausdrucken");
  assert.equal(seoText("en", "muttertag")?.h1, "Free printable Mother's Day coloring pages");
  assert.equal(seoText("de", "farben")?.h1, "Kostenlose Farben-Ausmalbilder zum Ausdrucken");
  assert.equal(seoText("en", "farben")?.h1, "Free printable colors coloring pages");
  assert.equal(seoText("de", "lebensraeume")?.h1, "Kostenlose Lebensräume-Ausmalbilder zum Ausdrucken");
  assert.equal(seoText("en", "lebensraeume")?.h1, "Free printable animal habitats coloring pages");
  assert.equal(seoText("de", "alltag")?.h1, "Kostenlose Alltag-Ausmalbilder zum Ausdrucken");
  assert.equal(seoText("en", "alltag")?.h1, "Free printable everyday life coloring pages");
  assert.equal(seoText("de", "tierwissen")?.h1, "Kostenlose Tierwissen-Ausmalbilder zum Ausdrucken");
  assert.equal(seoText("en", "tierwissen")?.h1, "Free printable animal facts coloring pages");
  assert.equal(
    seoText("en", "tierwissen")?.guide?.heading,
    "What does the beaver eat? Animal facts for little explorers",
  );
  assert.equal(seoText("de", "kirche")?.h1, "Kostenlose Kirche-Ausmalbilder zum Ausdrucken");
  assert.equal(seoText("en", "kirche")?.h1, "Free printable church coloring pages");
});

test('report reasons and wording mirror the legacy detail page in both languages', () => {
  const legacy = readFileSync(new URL('../../detail.html', import.meta.url), 'utf8');
  const legacyReasons = [...legacy.matchAll(/name="reason" value="([a-z]+)"[^>]*>\s*([^<]+)/g)].map(
    (match) => [match[1], match[2].trim()],
  );
  assert.deepEqual(
    reportReasons.map((reason) => [reason.value, reason.de]),
    legacyReasons,
  );
  const en = JSON.parse(readFileSync(new URL('../../tools/en.json', import.meta.url), 'utf8'));
  for (const reason of reportReasons) assert.equal(reason.en, en[reason.de], reason.value);
  assert.equal(reportMessages('de').success, '✓ Danke! Deine Meldung wurde gesendet.');
  assert.equal(reportMessages('en').success, en['✓ Danke! Deine Meldung wurde gesendet.']);
  assert.equal(
    reportMessages('en').error,
    en['Die Meldung konnte nicht gesendet werden. Bitte versuche es später erneut.'],
  );
  assert.equal(en['Fehler melden'], 'Report a problem');
  assert.equal(en['Was ist das Problem?'], 'What went wrong?');
  assert.equal(en['Melden'], 'Report');

  const de = reportForm('de');
  assert.ok(de.includes('<legend>Was ist das Problem?</legend>'));
  assert.ok(de.includes('value="print" required'));
  for (const reason of reportReasons) {
    assert.ok(de.includes('value="' + reason.value + '"'), reason.value);
    assert.ok(de.includes(reason.de), reason.value);
  }
  assert.ok(de.includes('data-report-form') && de.includes('data-report-submit'));
  assert.ok(de.includes('>Melden</button>'));
  assert.ok(de.includes('data-report-text hidden'), 'free-text box starts hidden');
  assert.ok(de.includes('Was genau ist das Problem?'));
  assert.ok(de.includes('<textarea name="text" rows="3" maxlength="200" aria-describedby="report-note report-count">'));
  assert.ok(de.includes('Bitte keine persönlichen Daten angeben.'));
  const enForm = reportForm('en');
  assert.ok(enForm.includes('<legend>What went wrong?</legend>'));
  for (const reason of reportReasons) assert.ok(enForm.includes(reason.en), reason.value);
  assert.ok(enForm.includes('>Report</button>'));
  assert.ok(enForm.includes('What exactly is the problem?'));
  assert.ok(enForm.includes('maxlength="200"'));
  assert.ok(enForm.includes('Please leave out personal information.'));
});

test('only the production site can send a report', () => {
  for (const host of ['https://ausmalwiese.de', 'https://www.ausmalwiese.de']) {
    assert.equal(canSendReport(host, false), true);
    assert.equal(canSendReport(host, true), false);
  }
  for (const other of ['http://127.0.0.1:18765', 'https://preview.pages.dev', 'https://ausmalwiese.de.example.com'])
    assert.equal(canSendReport(other, false), false);
});

test('sendReport posts the legacy payload and only accepts an ok:true reply', async () => {
  const calls: [string, any][] = [];
  const reply =
    (ok: boolean, body: unknown) =>
    async (url: string, init: any) => {
      calls.push([url, init]);
      return { ok, json: async () => body };
    };
  assert.equal(await sendReport(reply(true, { ok: true }), '3147286', 2, 'image'), true);
  assert.equal(calls.length, 1);
  assert.equal(calls[0][0], '/api/report');
  const { signal, ...request } = calls[0][1];
  assert.ok(signal instanceof AbortSignal && !signal.aborted);
  assert.deepEqual(request, {
    method: 'POST',
    headers: { 'content-type': 'application/json', accept: 'application/json' },
    credentials: 'same-origin',
    cache: 'no-store',
    redirect: 'error',
    referrerPolicy: 'origin',
    body: JSON.stringify({ id: '3147286', page: 2, reason: 'image' }),
  });
  assert.equal(await sendReport(reply(true, { ok: true }), '3147286', 2, 'print', 'hidden draft'), true);
  assert.equal(Object.hasOwn(JSON.parse(calls[1][1].body), 'text'), false);
  calls.length = 0;
  assert.equal(await sendReport(reply(true, { ok: true }), '3147286', 1, 'other', '  Kaputter Rand  '), true);
  assert.deepEqual(JSON.parse(calls[0][1].body), {
    id: '3147286',
    page: 1,
    reason: 'other',
    text: 'Kaputter Rand',
  });
  calls.length = 0;
  assert.equal(await sendReport(reply(true, { ok: true }), '3147286', 1, 'other', '   '), true);
  assert.deepEqual(JSON.parse(calls[0][1].body), { id: '3147286', page: 1, reason: 'other' });
  calls.length = 0;
  assert.equal(await sendReport(reply(true, { ok: true }), '3147286', 1, 'other'), true);
  assert.deepEqual(JSON.parse(calls[0][1].body), { id: '3147286', page: 1, reason: 'other' });
  assert.equal(await sendReport(reply(true, { ok: false }), '3147286', 1, 'print'), false);
  assert.equal(await sendReport(reply(false, { ok: true }), '3147286', 1, 'print'), false);
  assert.equal(
    await sendReport(async () => {
      throw Error('offline');
    }, '3147286', 1, 'print'),
    false,
  );
  assert.equal(
    await sendReport(
      async () => ({
        ok: true,
        json: async () => {
          throw Error('not json');
        },
      }),
      '3147286',
      1,
      'print',
    ),
    false,
  );
});

test('canCountPrint is gated to the production host and never in preview builds', () => {
  for (const host of ['https://ausmalwiese.de', 'https://www.ausmalwiese.de']) {
    assert.equal(canCountPrint(host, false), true);
    assert.equal(canCountPrint(host, true), false);
  }
  for (const other of ['http://127.0.0.1:18765', 'https://preview.pages.dev', 'https://ausmalwiese.de.example.com'])
    assert.equal(canCountPrint(other, false), false);
});

test('trackPrint posts the legacy aggregate payload with keepalive and no credentials', async () => {
  const calls: [string, any][] = [];
  const reply =
    (ok: boolean, body: unknown) =>
    async (url: string, init: any) => {
      calls.push([url, init]);
      return { ok, json: async () => body };
    };
  assert.equal(await trackPrint(reply(true, { ok: true }), '3147286'), true);
  assert.equal(calls.length, 1);
  assert.equal(calls[0][0], '/api/stats/print-aggregate');
  assert.deepEqual(calls[0][1], {
    method: 'POST',
    headers: { 'content-type': 'application/json', accept: 'application/json' },
    credentials: 'omit',
    keepalive: true,
    cache: 'no-store',
    redirect: 'error',
    referrerPolicy: 'origin',
    body: JSON.stringify({ page_id: '3147286' }),
  });
  assert.equal(await trackPrint(reply(true, { ok: false }), '3147286'), false);
  assert.equal(await trackPrint(reply(false, { ok: true }), '3147286'), false);
  assert.equal(
    await trackPrint(async () => {
      throw Error('offline');
    }, '3147286'),
    false,
  );
  calls.length = 0;
  for (const bad of ['', 'abc', '314728', '31472860', '3147286 '])
    assert.equal(await trackPrint(reply(true, { ok: true }), bad), false);
  assert.equal(calls.length, 0, 'invalid page ids are never sent');
});

test('print actions count once per distinct page, only when the job is staged', () => {
  const app = readFileSync(new URL('../assets/app.mjs', import.meta.url), 'utf8');
  assert.ok(app.includes('trackPrint(fetch, id)'));
  assert.ok(app.includes('canCountPrint(location.origin'));
  assert.ok(app.includes('new Set(ids)'), 'a multi-sheet page counts once per print job');
  const print = readFileSync(new URL('../assets/print.mjs', import.meta.url), 'utf8');
  assert.ok(print.indexOf('onReady?.()') > -1);
  assert.ok(print.indexOf('onReady?.()') < print.indexOf('window.print()'), 'counting fires before the dialog, not on page load');
  const basket = readFileSync(new URL('../assets/basket.mjs', import.meta.url), 'utf8');
  assert.ok(basket.includes('print(primary, pages, ids)'), 'collection prints carry their page ids');
});

test('report action sends through the endpoint contract, with no clipboard fallback left', () => {
  const app = readFileSync(new URL('../assets/app.mjs', import.meta.url), 'utf8');
  assert.ok(app.includes("t('Fehler melden', 'Report a problem')"));
  assert.ok(app.includes('sendReport(fetch, activityId, page, reason, text)'));
  assert.ok(app.includes("textWrap.hidden = new FormData(form).get('reason') !== 'other'"));
  assert.ok(app.includes("reason === 'other' && typeof rawText === 'string'"));
  assert.ok(app.includes('report: openReport'));
  assert.ok(!app.includes('wird nichts gesendet'), 'test-mode copy fallback must be gone');
  assert.ok(!app.includes('does not send a report'), 'test-mode copy fallback must be gone');
  assert.ok(!app.includes('Bildhinweis'), 'picture-reference copy dialog must be gone');
});

test('consent panel and settings button mirror the legacy wording in both languages', () => {
  const legacy = readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
  for (const needle of [
    'data-analytics-consent',
    'data-analytics-settings',
    'Optionale Besuchsstatistik',
    'Nur notwendige',
    'Analyse erlauben',
    'Analyse-Einstellungen',
  ]) {
    assert.ok(legacy.includes(needle), 'legacy index.html: ' + needle);
  }
  const en = JSON.parse(readFileSync(new URL('../../tools/en.json', import.meta.url), 'utf8'));
  const copy =
    'Mit deiner Zustimmung möchten wir mit unserem selbst betriebenen GoatCounter sehen, welche Seiten genutzt werden. Ohne Zustimmung funktioniert Ausmalwiese vollständig und es werden keine Besuchsstatistik-Daten gesendet.';
  const de = consentPanel('de', '/datenschutz');
  assert.ok(de.includes('data-analytics-consent hidden'));
  assert.ok(de.includes('id="analytics-consent-title">Optionale Besuchsstatistik</strong>'));
  assert.ok(de.includes('id="analytics-consent-copy">' + copy));
  assert.ok(de.includes('<a href="/datenschutz">Mehr im Datenschutz</a>.'));
  assert.ok(de.includes('data-analytics-deny>Nur notwendige</button>'));
  assert.ok(de.includes('data-analytics-allow>Analyse erlauben</button>'));
  const enPanel = consentPanel('en', '/en/privacy-policy');
  assert.ok(enPanel.includes('id="analytics-consent-title">' + en['Optionale Besuchsstatistik'] + '</strong>'));
  assert.ok(enPanel.includes('id="analytics-consent-copy">' + en[copy]));
  assert.ok(enPanel.includes('<a href="/en/privacy-policy">' + en['Mehr im Datenschutz'] + '</a>.'));
  assert.ok(enPanel.includes('data-analytics-deny>' + en['Nur notwendige'] + '</button>'));
  assert.ok(enPanel.includes('data-analytics-allow>' + en['Analyse erlauben'] + '</button>'));
  assert.ok(consentSettings('de').includes('data-analytics-settings hidden'));
  assert.ok(consentSettings('de').includes('>Analyse-Einstellungen</button>'));
  assert.ok(consentSettings('en').includes('>' + en['Analyse-Einstellungen'] + '</button>'));
});

test('analytics canonical count paths match the legacy client', () => {
  assert.equal(homeCountPath('/'), '/');
  assert.equal(homeCountPath('/index.html'), '/');
  assert.equal(homeCountPath('/en/'), '/en/');
  assert.equal(homeCountPath('/en/index.html'), '/en/');
  assert.equal(homeCountPath('/seite/2'), null);
  assert.equal(homeCountPath('/tiere'), null);
  assert.equal(kitaCountPath('/kita'), '/kita');
  assert.equal(kitaCountPath('/kita/herbst'), '/kita/herbst');
  assert.equal(kitaCountPath('/en/preschool'), '/en/preschool');
  assert.equal(kitaCountPath('/en/preschool/autumn'), '/en/preschool/autumn');
  assert.equal(kitaCountPath('/kita/winter'), null);
  assert.equal(detailCountPath('3147286'), '/ausmalbild/3147286');
  assert.equal(detailCountPath('314728'), null);
  assert.equal(detailCountPath('31472860'), null);
  assert.equal(detailCountPath(3147286), null);
  assert.equal(detailCountPath(''), null);
});

test('opt-out cookie writes only preserve refusals or clear on an explicit grant', () => {
  const set = '__Host-aw-analytics-optout=1; Path=/; Secure; SameSite=Lax; Max-Age=34560000';
  const clear = '__Host-aw-analytics-optout=; Path=/; Secure; SameSite=Lax; Max-Age=0';
  assert.equal(optOutCookie('denied', null), set);
  assert.equal(optOutCookie('denied', false, true), set);
  assert.equal(optOutCookie('', true), set);
  assert.equal(optOutCookie('granted', true, true), set);
  assert.equal(optOutCookie('granted', false, true), clear);
  assert.equal(optOutCookie('granted', false), null);
  assert.equal(optOutCookie('granted', null, true), null);
  assert.equal(optOutCookie('', null), null);
  assert.equal(optOutCookie('', false), null);
});

function fakeAnalytics({
  pathname = '/',
  stored = '',
  skipgc = false,
  hash = '',
  webdriver = false,
}: {
  pathname?: string;
  stored?: string;
  skipgc?: boolean;
  hash?: string;
  webdriver?: boolean;
} = {}) {
  const store = new Map<string, string>();
  if (stored) store.set(CONSENT_KEY, stored);
  if (skipgc) store.set('skipgc', 't');
  const sent: string[] = [];
  const cookies: string[] = [];
  const panel = { shown: 0, hidden: 0 };
  const api = createAnalytics({
    location: { origin: 'https://ausmalwiese.de', pathname, hash },
    storage: {
      getItem: (key: string) => store.get(key) ?? null,
      setItem: (key: string, value: string) => void store.set(key, value),
      removeItem: (key: string) => void store.delete(key),
    },
    send: (url: string) => void sent.push(url),
    setCookie: (cookie: string) => void cookies.push(cookie),
    top: true,
    prerendering: false,
    visibilityState: 'visible',
    webdriver,
    showDecision: () => void panel.shown++,
    hideDecision: () => void panel.hidden++,
  });
  return { api, sent, cookies, panel, store };
}

const OPT_OUT_SET = '__Host-aw-analytics-optout=1; Path=/; Secure; SameSite=Lax; Max-Age=34560000';
const OPT_OUT_CLEAR = '__Host-aw-analytics-optout=; Path=/; Secure; SameSite=Lax; Max-Age=0';

test('consent flow: nothing is sent before a choice, allow sends one canonical count', () => {
  const { api, sent, cookies, panel, store } = fakeAnalytics();
  assert.equal(panel.shown, 1);
  assert.equal(panel.hidden, 0);
  assert.deepEqual(sent, []);
  api.decide('granted');
  assert.equal(store.get(CONSENT_KEY), 'granted');
  assert.equal(panel.hidden, 1);
  assert.deepEqual(sent, ['https://gc.rozkalns.net/count?p=%2F']);
  assert.deepEqual(cookies, [OPT_OUT_CLEAR]);
});

test('consent flow: deny sends nothing and sets the opt-out cookie', () => {
  const { api, sent, cookies, panel, store } = fakeAnalytics({ pathname: '/kita' });
  api.decide('denied');
  assert.equal(store.get(CONSENT_KEY), 'denied');
  assert.equal(panel.hidden, 1);
  assert.deepEqual(sent, []);
  assert.deepEqual(cookies, [OPT_OUT_SET]);
});

test('consent flow: a saved grant counts immediately, without the panel', () => {
  for (const [pathname, url] of [
    ['/', 'https://gc.rozkalns.net/count?p=%2F'],
    ['/en/', 'https://gc.rozkalns.net/count?p=%2Fen%2F'],
    ['/index.html', 'https://gc.rozkalns.net/count?p=%2F'],
    ['/kita', 'https://gc.rozkalns.net/count?p=%2Fkita'],
    ['/kita/herbst', 'https://gc.rozkalns.net/count?p=%2Fkita%2Fherbst'],
    ['/en/preschool', 'https://gc.rozkalns.net/count?p=%2Fen%2Fpreschool'],
    ['/en/preschool/autumn', 'https://gc.rozkalns.net/count?p=%2Fen%2Fpreschool%2Fautumn'],
  ] as const) {
    const { sent, cookies, panel } = fakeAnalytics({ pathname, stored: 'granted' });
    assert.deepEqual(sent, [url], pathname);
    assert.equal(panel.shown, 0, pathname);
    assert.equal(panel.hidden, 1, pathname);
    assert.deepEqual(cookies, [], pathname);
  }
  // Pages outside the legacy sets stay uncounted, even with a saved grant.
  for (const pathname of ['/kita/winter', '/tiere', '/seite/2', '/kalender']) {
    const { sent } = fakeAnalytics({ pathname, stored: 'granted' });
    assert.deepEqual(sent, [], pathname);
  }
});

test('consent flow: a saved denial shows the settings button and re-writes the opt-out', () => {
  const { sent, cookies, panel } = fakeAnalytics({ stored: 'denied' });
  assert.deepEqual(sent, []);
  assert.equal(panel.shown, 0);
  assert.equal(panel.hidden, 1);
  assert.deepEqual(cookies, [OPT_OUT_SET]);
});

test('consent flow: detail counts once per page, only with a 7-digit id', () => {
  const { api, sent } = fakeAnalytics({ pathname: '/detail', stored: 'granted' });
  assert.deepEqual(sent, []);
  api.detail('3147286');
  api.detail('9876845');
  assert.deepEqual(sent, ['https://gc.rozkalns.net/count?p=%2Fausmalbild%2F3147286']);
  const bad = fakeAnalytics({ pathname: '/detail', stored: 'granted' });
  bad.api.detail('123');
  bad.api.detail('');
  assert.deepEqual(bad.sent, []);
});

test('consent flow: a detail view queued before consent flushes on allow', () => {
  const { api, sent } = fakeAnalytics({ pathname: '/detail' });
  api.detail('3147286');
  assert.deepEqual(sent, []);
  api.decide('granted');
  assert.deepEqual(sent, ['https://gc.rozkalns.net/count?p=%2Fausmalbild%2F3147286']);
});

test('consent flow: skipgc, webdriver and the toggle hash suppress counting', () => {
  const skipped = fakeAnalytics({ stored: 'granted', skipgc: true });
  assert.deepEqual(skipped.sent, []);
  assert.deepEqual(skipped.cookies, [OPT_OUT_SET]);
  const bot = fakeAnalytics({ stored: 'granted', webdriver: true });
  assert.deepEqual(bot.sent, []);
  const toggled = fakeAnalytics({ stored: 'granted', hash: '#toggle-goatcounter' });
  assert.deepEqual(toggled.sent, []);
  assert.equal(toggled.store.get('skipgc'), 't');
});

test('app wires the analytics module with the detail activity id', () => {
  const app = readFileSync(new URL('../assets/app.mjs', import.meta.url), 'utf8');
  assert.ok(app.includes("import { initAnalytics } from './analytics.mjs';"));
  assert.ok(app.includes('initAnalytics(activityId);'));
});
