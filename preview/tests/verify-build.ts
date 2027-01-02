// Offline link and localization audit. No browser, accounts, API or public network.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync, realpathSync, lstatSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { routeClosed, routeDetail } from '../lib/route.ts';
import { HOME_GRID, RECENT, RELATED, STEP, detailPath, mediaPath } from '../assets/shared.mjs';
import { topicIcons } from '../lib/topic-art.ts';
import { origin, urlFor } from '../lib/shell.ts';

const root = resolve(process.argv[2]);
interface BuildManifest {
  report: { embedded: boolean; production?: boolean };
  files: string[];
  ids: string[];
  media: string[];
  aliases: Record<string, string>;
  legacyPaths: Record<string, string>;
}
const manifest: BuildManifest = JSON.parse(readFileSync(root + '.manifest.json', 'utf8'));
const production = manifest.report.production === true;
if (process.argv.includes('--production'))
  assert(production, '--production given but the build was not made with --production');
if (process.argv.includes('--test')) assert(!production, '--test given but the build is a production build');
const contentArg = process.argv[3]?.startsWith('--') ? undefined : process.argv[3];
const media = new Set(manifest.media);
const files = new Set(manifest.files);
const ids = new Set(manifest.ids);
const indexed = new Map(),
  titles = new Set(),
  linked = new Set(),
  reachable = new Set();
const childLinks = new Map();
const read = (path) => readFileSync(join(root, path), 'utf8');
const styles = ['/assets/style.css', '/assets/basic.css'].map((path) =>
  path + '?v=' + createHash('sha256').update(read(path)).digest('hex').slice(0, 16),
);

function route(path: string) {
  const url = new URL(path, origin);
  assert.equal(url.origin, origin);
  const selected = routeDetail(url, ids, manifest.aliases);
  if (selected) {
    assert.equal(selected.status, 200, path);
    assert('path' in selected);
    return selected.path + '.html';
  }
  return url.pathname + (url.pathname.endsWith('/') ? 'index' : '') + '.html';
}

const sprite = read('/assets/topics.svg');
const symbols = new Set(Array.from(sprite.matchAll(/<symbol id="([a-z0-9-]+)"/g), (match) => match[1]));
assert.doesNotMatch(sprite, /<script|<image|href=| on\w+=/i);
function checkLinks(body: string, file: string) {
  const children = new Set();
  for (const [, path] of body.matchAll(/(?:href|src)="(\/[^"]*)"/g)) {
    if (path.startsWith('/media/')) {
      assert(media.has(path), path);
      linked.add(path);
    } else if (path.startsWith('/assets/topics.svg#')) {
      assert(files.has('/assets/topics.svg') && symbols.has(path.split('#')[1]), path);
    } else if (path.startsWith('/assets/')) {
      assert(files.has(path) || (styles.includes(path) && files.has(new URL(path, origin).pathname)), path);
    }
    else {
      const target = route(path);
      assert(files.has(target), file + ' -> ' + path);
      children.add(target);
    }
  }
  childLinks.set(file, children);
}

for (const [from, to] of Object.entries(manifest.legacyPaths)) {
  assert.notEqual(from, to);
  assert(!Object.hasOwn(manifest.legacyPaths, to));
  assert(files.has(route(to)), to);
}

// Reverse invariant: every file the build left on disk must be registered in
// the manifest (files, or media for embedded builds). server.ts serves only
// manifest paths, so a page written to disk without registration would look
// fine in the output folder yet silently 404 at runtime. This direction is
// not covered by the per-file loop below, which only walks manifest entries.
const registered = new Set([...files, ...media]);
const onDisk: string[] = [];
(function walk(dir: string, prefix: string) {
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const path = prefix + '/' + entry.name;
    if (entry.isDirectory()) walk(join(dir, entry.name), path);
    else onDisk.push(path);
  }
})(root, '');
assert(onDisk.length >= files.size, 'disk walk found fewer files than the manifest lists');
for (const path of onDisk)
  assert(registered.has(path), 'On disk but not registered in the manifest: ' + path);
for (const file of files) {
  assert(lstatSync(join(root, file)).isFile());
  if (!file.endsWith('.html')) continue;
  if (file === '/google7e69cee667102729.html') continue;
  const body = read(file);
  const isHome = file === '/index.html' || file === '/en/index.html';
  assert.equal(body.includes('id="latest"'), isHome, file);
  assert.equal(body.match(/data-analytics-consent\b/g)?.length, 1, 'one consent panel per page: ' + file);
  assert.equal([...body.matchAll(/<h1(?:>| )/g)].length, 1, file);
  for (const href of styles) assert(body.includes('rel="stylesheet" href="' + href + '"'), file);
  assert.match(body, /<!--email_off--><a href="mailto:[^"]+">(Kontakt|Contact)<\/a><!--\/email_off-->/, file);
  assert.equal(body.includes('name="robots" content="noindex,nofollow"'), !production, file);
  assert.equal(body.includes('<body data-preview>'), !production, file);
  assert.equal(/Testversion · |Test version · /.test(body), !production, file);
  assert.match(body, /Deine Sammlung bleibt in diesem Tab\.|Your collection is saved in this tab only\./, file);
  assert(!/\/api\/|data-stats|<script[^>]+src="https?:|\/print\.html|href="undefined/.test(body), file);
  assert(!/<img[^>]+src="[^"]+\.png"/.test(body), file);
  assert.match(body, /popovertarget="languages" aria-haspopup="dialog"/, file);
  assert.match(body, /id="languages" popover[^>]*role="dialog" aria-labelledby="languages-title"/, file);
  if (body.includes('id="filters"')) {
    assert.match(body, /id="filters-title">(Themen &amp; Filter|Topics &amp; Filters)<\/h2>/, file);
    assert(body.includes('aria-controls="topic-choices"') && body.includes('<fieldset id="topic-choices"'), file);
    assert(body.includes('id="topic-search"') && body.includes('id="season-options"'), file);
  }
  if (body.includes('id="gallery"')) {
    assert.match(body, /<input type="search"[^>]+name="q"/, file);
    assert.match(body, /class="erase" aria-label="[^"]+" hidden/, file);
    assert.match(body, /id="match-count" role="status"/, file);
    assert.match(body, /data-action="clearFilters"/, file);
    assert(body.includes('data-open="filters"') && body.includes('id="topic-index"'), file);
    assert(body.includes('data-topics href=') && body.includes('id="filters"'), file);
    assert(body.includes('type="checkbox" name="topic"'), file);
    const shortcuts = [...body.matchAll(/data-shortcut="([^"]+)"/g)].map((m) => m[1]);
    assert.equal(new Set(shortcuts).size, shortcuts.length, file + ': duplicate topic link');
    assert.equal(shortcuts.length, Math.min(6, JSON.parse(body.match(/id="topic-index">([^<]+)<\/script>/)[1]).length), file);
  }
  checkLinks(body, file);
  if (file.endsWith('/404.html')) continue;
  const lang = body.match(/<html lang="(de|en)">/)[1];
  const canonical = body.match(/<link rel="canonical" href="([^"]+)"/)[1];
  const alternates = Object.fromEntries(
    [...body.matchAll(/hreflang="(de|en|x-default)" href="([^"]+)"/g)].map(([, l, href]) => [l, href]),
  );
  assert.equal(route(canonical), file);
  assert.equal(alternates[lang], canonical);
  assert.equal(alternates['x-default'], alternates.de);
  const schema = JSON.parse(body.match(/<script type="application\/ld\+json">([^<]+)<\/script>/)[1]);
  assert.equal(schema.url, canonical);
  assert.equal(schema.inLanguage, lang);
  assert(schema.description.length > 10);
  assert(!titles.has(schema.name), 'Duplicate title ' + schema.name);
  titles.add(schema.name);
  indexed.set(canonical, alternates);
}

for (const [url, links] of indexed) {
  for (const key of ['de', 'en']) assert.deepEqual(indexed.get(links[key]), links, url);
}
function visit(path: string) {
  if (reachable.has(path)) return;
  reachable.add(path);
  for (const link of childLinks.get(path) || []) visit(link);
}
visit('/index.html');
visit('/en/index.html');

// Compare the real rendered links, including the boundary between the
// compact row, the first grid and the next static page without scripts.
const cardLinks = (html: string) =>
  [...html.matchAll(/class="cardLink" href="([^"]+)"/g)].map(([, path]) => path);
let candidates: string[] | undefined;
let published: string[] | undefined = contentArg
  ? JSON.parse(readFileSync(join(contentArg, 'catalog.json'), 'utf8')).slice(0, RECENT).map((item) => item.id)
  : undefined;
for (const lang of ['de', 'en'] as const) {
  const home = read(lang === 'en' ? '/en/index.html' : '/index.html');
  const topics = lang === 'en' ? '/en/topics' : '/themen';
  assert(home.includes('data-topics href="' + topics + '"'));
  const index = JSON.parse(home.match(/id="topic-index">([^<]+)<\/script>/)[1]);
  const directoryPage = read(route(topics));
  assert(directoryPage.includes('id="directory-search"') && directoryPage.includes('data-open="filters"'));
  assert.deepEqual(JSON.parse(directoryPage.match(/id="topic-index">([^<]+)<\/script>/)[1]), index);
  const search = JSON.parse(read('/data/' + lang + '.json'));
  const selection = JSON.parse(read('/data/' + lang + '-print.json'));
  const keys = new Set(search.flatMap((item) => item.groups));
  assert.equal(index.length, keys.size);
  assert.deepEqual(new Set(index.map(([id]) => id)), keys);
  for (const [key, label, href, count] of index) {
    assert(label && symbols.has(key) && files.has(route(href)), key);
    assert.equal(href, urlFor(lang, { key }));
    assert.equal(count, search.filter((item) => item.groups.includes(key)).length, key);
    const group = read(route(href));
    assert(group.includes('data-group="' + key + '"') && group.includes('data-topics href="' + topics + '"'));
    assert(group.includes('id="filters"'), key + ': every group needs the picker, even with one picture');
  }
  const start = home.indexOf('id="latest"');
  const choice = home.indexOf('data-analytics-consent');
  const grid = home.indexOf('id="gallery"');
  const features = home.indexOf('id="features"');
  assert(start >= 0 && start < choice && choice < grid && grid < features, 'home section order: ' + lang);
  const recent = home.slice(start, choice);
  assert(recent.includes(lang === 'de' ? 'Neu hinzugefügt' : 'Recently added'));
  assert(recent.includes('aria-controls="latest-cards"') && recent.includes('id="latest-cards"'));
  const links = cardLinks(recent);
  assert.equal(links.length, Math.min(RECENT, search.length));
  assert.equal(new Set(links).size, links.length);
  published ??= links.map((path) => new URL(path, origin).searchParams.get('id'));
  assert.deepEqual(links, published.map((id) => detailPath(lang, id)));
  const rest = search.filter((item) => !published.includes(item.id)).map((item) => detailPath(lang, item.id));
  assert.deepEqual(cardLinks(home.slice(grid, features)), rest.slice(0, HOME_GRID));
  const pool = JSON.parse(home.match(/id="home-pool">([^<]+)<\/script>/)?.[1] || '[]');
  const poolIds = pool.map((item) => item.id);
  const fallbackImages = home.slice(grid, features).match(/<noscript><img /g) ?? [];
  assert.equal(fallbackImages.length, pool.length ? HOME_GRID : 0);
  candidates ??= poolIds;
  assert.deepEqual(poolIds, candidates, 'language-neutral home sample');
  assert.equal(poolIds.length, new Set(poolIds).size);
  if (search.length >= 100) assert(pool.length >= HOME_GRID * 2);
  for (const item of pool) {
    assert(!published.includes(item.id));
    assert.equal(item.thumb, selection[item.id].thumb);
    assert.equal(item.title, selection[item.id].title);
  }
  for (let offset = HOME_GRID, number = 2; offset < rest.length; offset += STEP, number++) {
    const file = route(urlFor(lang, { key: '', number }));
    assert.deepEqual(cardLinks(read(file)), rest.slice(offset, offset + STEP), file);
  }
  assert.equal(search.length, ids.size);
  assert.equal(Object.keys(selection).length, ids.size);
  for (const item of search) {
    assert(ids.has(item.id));
    const file = route(detailPath(lang, item.id));
    assert(reachable.has(file), 'Unreachable ' + file);
    const detail = read(file);
    const topic = detail.match(/id="related"[^>]+data-topic="([^"]+)"/)?.[1];
    const recommendations = cardLinks(detail);
    if (topic) {
      assert(item.groups.includes(topic), file);
      const members = search.filter((entry) => entry.groups.includes(topic));
      const here = members.indexOf(item);
      const others = [...members.slice(here + 1), ...members.slice(0, here)];
      const expected = others.slice(0, RELATED).map((entry) => detailPath(lang, entry.id));
      assert.deepEqual(recommendations, expected, file);
      assert.equal(detail.includes('data-related-more'), others.length > RELATED, file);
    } else assert.equal(recommendations.length, 0, file);
    const pages = JSON.parse(
      detail.match(/<script type="application\/json" id="sheets">([^<]+)<\/script>/)[1],
    );
    assert.deepEqual(pages, selection[item.id].pages);
    assert.equal(item.n, pages.length);
    assert(detail.includes('data-action="print"') && detail.includes('data-action="zoom"'), file);
    assert(detail.includes('data-action="report"') && detail.includes('data-report-status'), file);
    const tabs = [...detail.matchAll(/data-page-index="(\d+)"/g)].map((match) => Number(match[1]));
    assert.deepEqual(tabs, item.n > 1 ? pages.map((_, i) => i) : [], file);
    assert.equal(detail.includes('data-page-status role="status"'), item.n > 1, file);
    assert.equal(selection[item.id].title, item.title);
    for (const path of [item.thumb, ...pages.flatMap((p) => [p.preview, p.print])]) {
      assert(media.has(path) && path.startsWith('/media/' + item.id + '/'));
      const role = path === item.thumb ? 'thumb' : path.endsWith('.png') ? 'print' : 'preview';
      assert.equal(mediaPath(path, role, item.id), path);
      if (production && manifest.report.embedded && contentArg && role === 'preview') {
        const branded = readFileSync(join(root, path));
        const source = readFileSync(join(realpathSync(contentArg), path));
        assert(
          !branded.equals(source),
          path + ': production preview must differ from the source (tile watermark)',
        );
      }
      linked.add(path);
    }
  }
}
assert.equal(linked.size, media.size);
assert.equal(reachable.size, indexed.size, 'Orphaned navigation page');
if (manifest.report.embedded || contentArg) {
  const folder = realpathSync(manifest.report.embedded ? root : contentArg);
  for (const path of media) {
    const file = join(folder, path);
    const info = lstatSync(file);
    assert(
      realpathSync(file) === file && info.isFile() && info.size > 0 && info.size <= 25 * 1024 * 1024,
      path,
    );
  }
}
for (const [built, live] of [
  ['/assets/qr-de.svg', 'ausmalwiese-qr-dots.svg'],
  ['/assets/qr-en.svg', 'ausmalwiese-qr-dots-en.svg'],
] as const) {
  assert.equal(
    read(built),
    readFileSync(new URL('../../assets/' + live, import.meta.url), 'utf8'),
    built + ' must stay byte-identical to the live print QR asset',
  );
}
const printSource = read('/assets/print.mjs');
for (const text of [
  'Noch mehr Ausmalbilder?',
  'Einfach scannen!',
  'auf ausmalwiese.de',
  'More coloring pages?',
  'Scan here!',
  'at ausmalwiese.de/en/',
  'QR-Code: https://ausmalwiese.de/q',
  'QR-Code: https://ausmalwiese.de/en/q',
]) assert(printSource.includes(text), 'Print footer copy missing: ' + text);
// Every topic row on both topics directories carries its own mini icon.
for (const file of ['/themen.html', '/en/topics.html']) {
  const page = read(file);
  const directory = page.slice(page.indexOf('class="topicDirectory"'));
  const rows = [...directory.matchAll(/<a class="topicLink" href="[^"]+">([\s\S]*?)<\/a>/g)];
  assert.ok(rows.length >= 48, file + ': expected at least 48 topic rows, got ' + rows.length);
  const pictured = new Set<string>();
  for (const [, row] of rows) {
    const icon = row.match(/<svg class="cicon i-topic-([a-z0-9-]+)"[^>]*>/);
    assert.ok(icon && Object.hasOwn(topicIcons, icon[1]), file + ': missing topic illustration');
    assert.ok(icon[0].includes('aria-hidden="true"'), file + ': decorative icon needs a text label');
    assert.equal(row.match(/<svg /g)?.length, 1, file + ': expected one icon per topic');
    const count = row.match(/<span>(\d+) (\w+)<\/span>/);
    assert.ok(count, file + ': missing activity count');
    const units = file === '/themen.html' ? ['Bild', 'Bilder'] : ['picture', 'pictures'];
    assert.equal(count[2], units[count[1] === '1' ? 0 : 1], file + ': localized activity count');
    pictured.add(icon[1]);
  }
  assert.deepEqual([...pictured].sort(), Object.keys(topicIcons).sort(), file + ': missing directory topics');
  const nav = page.slice(page.indexOf('class="categoryNav"'), page.indexOf('class="topicDirectory"'));
  const navLinks = [...nav.matchAll(/<a class="topicLink" href="[^"]+">([\s\S]*?)<\/a>/g)];
  assert.equal(navLinks.length, 7, file + ': expected all seven category links');
  for (const [, link] of navLinks)
    assert.match(link, /<svg class="icon i-[a-z]+"[^>]+aria-hidden="true"/, file + ': category icon');
}
if (contentArg) {
  const catalogTopics = JSON.parse(readFileSync(join(contentArg, 'topics.json'), 'utf8')).topics;
  assert.deepEqual(catalogTopics.map((topic) => topic.id).sort(), Object.keys(topicIcons).sort(),
    'catalogue and illustrations must cover the same topics');
}
// Crawl surface: the legal pages and the GSC proof exist in both modes;
// the sitemap and open indexing exist only in production builds.
assert.equal(
  read('/google7e69cee667102729.html'),
  readFileSync(new URL('../../google7e69cee667102729.html', import.meta.url), 'utf8'),
  'GSC verification file must be copied verbatim',
);
for (const [file, markers] of Object.entries({
  '/impressum.html': ['<h1>Impressum</h1>', 'Andris Rožkalns', 'Meylantstraße 10'],
  '/datenschutz.html': ['<h1>Datenschutzerklärung</h1>', 'Andris Rožkalns'],
  '/en/legal-notice.html': ['<h1>Legal notice</h1>', 'Provider and contact details', 'Andris Rožkalns'],
  '/en/privacy-policy.html': ['<h1>Privacy policy</h1>', '1. Data controller', 'Andris Rožkalns'],
})) {
  assert(files.has(file), file);
  const body = read(file);
  for (const marker of markers) assert(body.includes(marker), file + ' missing: ' + marker);
}
const routesFile = JSON.parse(read('/_routes.json'));
const robots = read('/robots.txt');
const headersFile = read('/_headers');
const workerFile = read('/_worker.js');
assert.equal(workerFile.includes('withPageNonce(await detailWorker.fetch(request, env))'), production);
const redirectsFile = read('/_redirects');
// Census parity invariant: the build ships an advanced-mode _worker.js,
// where a functions/ directory is ignored, so the unique visitor census
// must be embedded in the worker itself and the worker must see every
// page route. A build without these silently serves 404 on /api/uniques
// and stops counting (the 2026-12-30 production cutover regression).
assert(routesFile.include.includes('/*'), '_routes.json must route /* through the worker (census)');
for (const excluded of ['/assets/*', '/media/*', '/api/stats/*'])
  assert(routesFile.exclude.includes(excluded), '_routes.json must exclude ' + excluded);
for (const marker of ['/api/uniques', 'function recordUnique', 'function readUniques', 'server-side-hmac-census'])
  assert(workerFile.includes(marker), '_worker.js is missing the embedded census: ' + marker);
// Closed statistics pages: /traffic and /stats existed on the old site but
// statistics live only in the admin panel now (decision 2026-12-30). The
// build must not ship them as files or sitemap entries, and the worker
// must answer them with the styled 404 (which the census never counts,
// since it only records 200 responses).
assert(workerFile.includes('routeClosed'), '_worker.js is missing the closed-page route');
for (const closed of ['/traffic', '/traffic/', '/stats', '/stats/', '/traffic.html', '/stats.html']) {
  const r = routeClosed(new URL(closed, origin));
  assert(r && r.status === 404 && r.path === '/404', closed + ' must route to the DE 404');
}
for (const closed of ['/en/traffic', '/en/stats']) {
  const r = routeClosed(new URL(closed, origin));
  assert(r && r.status === 404 && r.path === '/en/404', closed + ' must route to the EN 404');
}
for (const file of files)
  assert(!/^\/(?:en\/)?(?:traffic|stats)(?:\.html|\/)/.test(file), 'closed statistics page in build: ' + file);
const redirectMap = new Map<string, string>();
for (const rule of redirectsFile.trim().split('\n')) {
  const [from, to, status] = rule.split(' ');
  assert(!redirectMap.has(from), 'Duplicate source in _redirects: ' + from);
  assert(files.has(route(to)), 'Redirect target missing: ' + to);
  redirectMap.set(from, to + ' ' + status);
}
for (const [from, to] of Object.entries(manifest.legacyPaths))
  assert.equal(redirectMap.get(from), to + ' 301', from);
for (const [from, to] of [
  ['/en/datenschutz', '/en/privacy-policy'],
  ['/en/impressum', '/en/legal-notice'],
  ['/en/kalender', '/en/calendar'],
  ['/kita-herbst', '/kita/herbst'],
  ['/kita-winter', '/kita/winter'],
  ['/en/kita-herbst', '/en/preschool/autumn'],
  ['/en/kita-winter', '/en/preschool/winter'],
]) {
  for (const suffix of ['', '/', '.html'])
    assert.equal(redirectMap.get(from + suffix), to + ' 301', from + suffix);
  assert(!redirectMap.has(to), 'Redirect chain: ' + to);
}
for (const path of ['/kita', '/kita/herbst', '/kita/winter'])
  assert.equal(redirectMap.get(path + '/'), path + ' 308');
if (production) {
  assert(robots.includes('Allow: /') && !robots.includes('Disallow'), 'production robots must open indexing');
  assert(robots.includes('Sitemap: ' + origin + '/sitemap.xml'), 'production robots must name the sitemap');
  assert(!headersFile.includes('X-Robots-Tag'), 'production _headers must not noindex');
  const headerBlocks = new Map<string, string>();
  {
    let head = '';
    for (const line of headersFile.split('\n')) {
      if (line && !line.startsWith(' ')) head = line;
      else if (line.startsWith('  ') && head)
        headerBlocks.set(head, (headerBlocks.get(head) ?? '') + line.trim() + '\n');
    }
  }
  const star = headerBlocks.get('/*') ?? '';
  assert(star.includes('X-Content-Type-Options: nosniff'), 'production /* keeps the security headers');
  assert(star.includes('Referrer-Policy: same-origin'), 'production /* keeps the security headers');
  assert(star.includes('Content-Security-Policy:'), 'production /* keeps the CSP');
  assert(!star.includes('Cache-Control'), 'production /* must not carry Cache-Control');
  const revalidate = 'Cache-Control: public, max-age=0, must-revalidate\n';
  for (const path of [
    '/',
    '/en/',
    '/:page',
    '/en/:page',
    '/kita/*',
    '/en/preschool/*',
    '/assets/:file',
    '/data/:file',
  ])
    assert.equal(headerBlocks.get(path), revalidate, 'cache rule for ' + path);
  for (const json of ['/catalog.json', '/topics.json', '/categories.json', '/category-topics.json'])
    assert(!headerBlocks.has(json), 'duplicate revalidation for ' + json);
  const immutable = 'Cache-Control: public, max-age=31536000, immutable\n';
  assert.equal(headerBlocks.get('/media/*'), immutable, 'cache rule for /media/*');
  assert.equal(headerBlocks.get('/assets/fonts/*'), immutable, 'cache rule for /assets/fonts/*');
  assert(!headerBlocks.has('/assets/*'), 'font caching must not overlap with unversioned assets');
  assert.equal(headerBlocks.get('/sitemap.xml'), '! Cache-Control\nCache-Control: public, max-age=3600\n', 'cache rule for /sitemap.xml');
  assert(!headersFile.includes('/css/') && !headersFile.includes('/js/'), 'no legacy asset rules');
  assert(
    !workerFile.includes("'X-Robots-Tag': 'noindex, nofollow'"),
    'production worker must not noindex pages (the census JSON noindex header is fine)',
  );
  assert(files.has('/sitemap.xml'), 'production build must contain sitemap.xml');
  const xml = read('/sitemap.xml');
  const locs = [...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
  assert(locs.length > 1700, 'sitemap URL count too low: ' + locs.length);
  assert.equal(locs.length, indexed.size, 'sitemap must list every built page exactly once');
  for (const loc of locs)
    assert(!/\/(?:traffic|stats)(?:\/|$)/.test(new URL(loc).pathname), 'closed statistics page in sitemap: ' + loc);
  const entries = [...xml.matchAll(/<url><loc>([^<]+)<\/loc>([\s\S]*?)<\/url>/g)];
  assert.equal(entries.length, locs.length);
  for (const [, loc, cluster] of entries) {
    const alternates = Object.fromEntries(
      [...cluster.matchAll(/hreflang="(de|en|x-default)" href="([^"]+)"/g)].map(([, l, href]) => [l, href]),
    );
    assert.deepEqual(alternates, indexed.get(loc), loc);
  }
} else {
  assert(robots.includes('Disallow: /'), 'test robots must close indexing');
  assert(!files.has('/sitemap.xml'), 'test build must not contain sitemap.xml');
  assert(headersFile.includes('X-Robots-Tag'), 'test _headers must noindex');
  assert(
    headersFile.startsWith('/*\n') && headersFile.includes('Cache-Control: no-cache'),
    'test _headers stays the single closed block',
  );
  assert(!headersFile.includes('/media/*'), 'test _headers has no production cache rules');
  assert(workerFile.includes('noindex'), 'test worker must noindex');
}
console.log(
  JSON.stringify({
    activities: ids.size,
    pages: reachable.size,
    languagePairs: indexed.size / 2,
    media: linked.size,
    checkedFiles: Boolean(manifest.report.embedded || contentArg),
  }),
);
