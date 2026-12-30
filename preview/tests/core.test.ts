import test from 'node:test';
import assert from 'node:assert/strict';
import {
  changeSelection,
  move,
  swipePage,
  normalize,
  queryItems,
  sheetKeys,
  card,
  colorIcon,
  colorIcons,
  ico,
  mediaPath,
  topicIcon,
  topicIcons,
  topicPath,
} from '../assets/shared.mjs';
import { weekKey } from '../assets/season.mjs';
import { schedule } from '../assets/dates.mjs';
import { fitA4InkBounds, printFooterCopy } from '../assets/print.mjs';
import {
  routeDetail,
  isBotUserAgent,
  periodKeys,
  hmacHex,
  recordUnique,
  readUniques,
  uniquesResponse,
  censusHit,
} from '../lib/route.ts';
import { localPath } from '../lib/catalog.ts';
import { legalContent } from '../lib/legal.ts';
import { headersTxt, robotsTxt, sitemapXml } from '../lib/shell.ts';
import { seoText } from '../lib/seo.ts';
import { allowedHost } from '../server.ts';
import { readFileSync } from 'node:fs';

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

test('Berlin week boundary across New Year and summer time', () => {
  assert.equal(weekKey(new Date('2027-01-03T23:09:59Z')), '2026-W53');
  assert.equal(weekKey(new Date('2027-01-03T23:10:00Z')), '2027-W01');
  assert.equal(weekKey(new Date('2026-07-05T22:09:59Z')), '2026-W27');
  assert.equal(weekKey(new Date('2026-07-05T22:10:00Z')), '2026-W28');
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

test('every topic has its own mini icon and every mapped icon exists', () => {
  const entries = Object.entries(topicIcons);
  assert.equal(entries.length, 48, 'one mapping per catalog topic');
  assert.equal(new Set(Object.values(topicIcons)).size, entries.length, 'topic icons must be unique');
  for (const [id, key] of entries) {
    const html = colorIcon(key, 20);
    assert.ok(html.startsWith('<svg') && !html.includes('undefined'), id + ' -> ' + key + ' must resolve to a real color icon');
    assert.ok(html.includes('fill="#'), id + ' -> ' + key + ' must be a filled color icon');
    assert.ok(topicIcon(id).includes('class="cicon'), id + ' must render its color icon');
  }
  assert.equal(Object.keys(colorIcons).length, 48, 'one color icon per topic icon key');
  const registry = JSON.parse(readFileSync(new URL('../../metadata/topics.json', import.meta.url), 'utf8'));
  for (const topic of registry.topics) assert.ok(topicIcons[topic.id], 'registry topic without icon: ' + topic.id);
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

test('legal pages lift the live text and translate it like the live English build', () => {
  const deImprint = legalContent('de', 'impressum');
  assert.ok(deImprint.includes('<h1>Impressum</h1>'));
  assert.ok(deImprint.includes('Andris Rožkalns'));
  assert.ok(deImprint.includes('Meylantstraße 10'));
  assert.ok(!deImprint.includes('email_off'), 'live email-protection comments must be stripped');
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
  assert.equal(localPath('de', 'impressum'), '/impressum');
  assert.equal(localPath('en', 'impressum'), '/en/legal-notice');
  assert.equal(localPath('de', 'datenschutz'), '/datenschutz');
  assert.equal(localPath('en', 'datenschutz'), '/en/privacy-policy');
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
    '/assets/*',
    '/catalog.json',
    '/topics.json',
    '/categories.json',
    '/category-topics.json',
  ])
    assert.equal(openBlocks.get(path), revalidate, path);
  const immutable = 'Cache-Control: public, max-age=31536000, immutable\n';
  assert.equal(openBlocks.get('/media/*'), immutable);
  assert.equal(openBlocks.get('/assets/fonts/*'), immutable);
  assert.equal(openBlocks.get('/sitemap.xml'), 'Cache-Control: public, max-age=3600\n');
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
  // Registry topics without a live landing page keep the generic heading.
  assert.equal(seoText("de", "silvester"), undefined);
  assert.equal(seoText("en", "fasching"), undefined);
});

test('census: bot filter, period keys and HMAC match the retired Functions', async () => {
  assert.equal(
    isBotUserAgent('Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)'),
    true,
  );
  assert.equal(
    isBotUserAgent(
      'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36',
    ),
    false,
  );
  assert.equal(isBotUserAgent(''), true);
  assert.deepEqual(periodKeys(new Date('2026-01-01T12:00:00Z')), {
    day: '2026-01-01',
    week: '2026-W01',
    month: '2026-01',
  });
  assert.equal(
    await hmacHex('key', 'The quick brown fox jumps over the lazy dog'),
    'f7bc83f430538424b13298e6aa6fb143ef4d59a14946175997479dbc2d1a3cd8',
  );
});

class FakeStatement {
  db: FakeDb;
  sql: string;
  args: unknown[] = [];
  constructor(db: FakeDb, sql: string) {
    this.db = db;
    this.sql = sql;
  }
  bind(...args: unknown[]) {
    this.args = args;
    return this;
  }
  async all() {
    return this.db.query(this);
  }
}

class FakeDb {
  hashes = new Set<string>();
  prepare(sql: string) {
    return new FakeStatement(this, sql);
  }
  async batch(statements: FakeStatement[]) {
    for (const s of statements) this.apply(s);
    return [];
  }
  apply(s: FakeStatement) {
    if (s.sql.includes('INSERT OR IGNORE INTO unique_visitor_hashes')) {
      this.hashes.add(s.args.map(String).join('|'));
    } else if (s.sql.includes('DELETE FROM unique_visitor_hashes')) {
      for (const h of [...this.hashes]) {
        const [type, key] = h.split('|');
        if (type === s.args[0] && key !== s.args[1]) this.hashes.delete(h);
      }
    }
  }
  query(s: FakeStatement) {
    if (s.sql.includes('FROM unique_visitor_hashes')) {
      const wanted: Record<string, unknown> = { day: s.args[0], week: s.args[1], month: s.args[2] };
      const counts: Record<string, number> = { day: 0, week: 0, month: 0 };
      for (const h of this.hashes) {
        const [type, key] = h.split('|');
        if (wanted[type] === key) counts[type]++;
      }
      return {
        results: Object.entries(counts)
          .filter(([, c]) => c > 0)
          .map(([period_type, c]) => ({ period_type, c })),
      };
    }
    return { results: [] };
  }
}

const CHROME_UA =
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36';

test('census: recordUnique dedupes per period, bots never count, readUniques totals', async () => {
  const db = new FakeDb();
  const env = { DB: db, VISITOR_HMAC_KEY: 'test-secret' };
  const now = new Date('2026-01-01T12:00:00Z');
  await recordUnique(env, { ip: '203.0.113.7', userAgent: CHROME_UA, now });
  await recordUnique(env, { ip: '203.0.113.7', userAgent: CHROME_UA, now });
  assert.equal(db.hashes.size, 3); // one hash per period type, deduplicated
  await recordUnique(env, { ip: '203.0.113.8', userAgent: CHROME_UA, now });
  assert.equal(db.hashes.size, 6);
  await recordUnique(env, { ip: '203.0.113.9', userAgent: 'Googlebot/2.1', now });
  assert.equal(db.hashes.size, 6); // bots are filtered before hashing
  await recordUnique({ DB: db }, { ip: '203.0.113.10', userAgent: CHROME_UA, now });
  assert.equal(db.hashes.size, 6); // without the HMAC secret nothing is recorded
  const data = await readUniques(env, now);
  assert.equal(data.today.unique, 2);
  assert.equal(data.week.unique, 2);
  assert.equal(data.month.unique, 2);
  assert.equal(data.today.period_key, '2026-01-01');
  assert.equal(data.week.period_key, '2026-W01');
  assert.equal(data.basis, 'server-side-hmac-census');
  assert.deepEqual(data.daily, [{ period_key: '2026-01-01', unique: 2 }]);
});

test('census endpoint: error contract and headers match the retired Function', async () => {
  const url = 'https://ausmalwiese.de/api/uniques';
  const unconfigured = await uniquesResponse(new Request(url), {});
  assert.equal(unconfigured.status, 503);
  assert.deepEqual(await unconfigured.json(), { error: 'uniques_not_configured' });
  assert.equal(unconfigured.headers.get('cache-control'), 'no-store');
  const env = { DB: new FakeDb(), VISITOR_HMAC_KEY: 'test-secret' };
  const posted = await uniquesResponse(new Request(url, { method: 'POST' }), env);
  assert.equal(posted.status, 405);
  assert.deepEqual(await posted.json(), { error: 'method_not_allowed' });
  const ok = await uniquesResponse(new Request(url), env);
  assert.equal(ok.status, 200);
  assert.equal(ok.headers.get('cache-control'), 'no-store');
  assert.equal(ok.headers.get('cdn-cache-control'), 'no-store');
  assert.equal(ok.headers.get('cloudflare-cdn-cache-control'), 'no-store');
  const body = await ok.json();
  assert.equal(body.basis, 'server-side-hmac-census');
  assert.equal(body.today.unique, 0);
  assert.equal(typeof body.generated_at, 'string');
});

test('census hit: only real HTML page views on the counted hosts register', () => {
  const env = { DB: new FakeDb(), VISITOR_HMAC_KEY: 'test-secret' };
  const html = new Response('<!doctype html>', {
    headers: { 'content-type': 'text/html; charset=utf-8' },
  });
  const view = (path: string, host = 'ausmalwiese.de') =>
    new Request(`https://${host}${path}`, {
      headers: { 'user-agent': CHROME_UA, 'cf-connecting-ip': '203.0.113.7' },
    });
  assert.deepEqual(censusHit(view('/tiere'), env, html), {
    ip: '203.0.113.7',
    userAgent: CHROME_UA,
  });
  assert.equal(censusHit(view('/tiere', 'preview.example.org'), env, html), null);
  assert.equal(censusHit(view('/api/uniques'), env, html), null);
  assert.equal(censusHit(view('/traffic'), env, html), null);
  assert.equal(
    censusHit(view('/tiere'), env, new Response('{}', { headers: { 'content-type': 'application/json' } })),
    null,
  );
  assert.equal(
    censusHit(
      view('/gibts-nicht'),
      env,
      new Response('nope', { status: 404, headers: { 'content-type': 'text/html' } }),
    ),
    null,
  );
  assert.equal(censusHit(view('/tiere'), { DB: env.DB }, html), null); // no HMAC secret, no count
});
