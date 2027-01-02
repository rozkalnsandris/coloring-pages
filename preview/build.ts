import {
  constants,
  copyFileSync,
  existsSync,
  lstatSync,
  mkdirSync,
  readFileSync,
  readdirSync,
  realpathSync,
  writeFileSync,
} from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { execFileSync } from 'node:child_process';
import { parseArgs } from 'node:util';
import { fileURLToPath } from 'node:url';
import { readSnapshot, view, localPath } from './lib/catalog.ts';
import { headersTxt, missing, robotsTxt, sitemapXml, urlFor } from './lib/shell.ts';
import { legalPage } from './lib/legal.ts';
import { allTopics, gallery, icons } from './lib/gallery.ts';
import { topicSprite } from './lib/topic-art.ts';
import { detail } from './lib/detail.ts';
import { calendar, preschool, preschoolPack } from './lib/explore.ts';
import { HOME_GRID, INITIAL, STEP } from './assets/shared.mjs';

const project = dirname(fileURLToPath(import.meta.url));
const options = {
  content: { type: 'string' },
  out: { type: 'string' },
  'with-media': { type: 'boolean' },
  production: { type: 'boolean' },
  at: { type: 'string' },
} as const;

function validSize(file: string): number {
  const stat = lstatSync(file);
  if (!stat.isFile() || !stat.size || stat.size > 25 * 1024 * 1024)
    throw Error('Invalid Pages asset ' + file);
  return stat.size;
}

export function build({
  content,
  out,
  at,
  'with-media': embedded = false,
  production = false,
}: {
  content?: string;
  out?: string;
  at?: string;
  'with-media'?: boolean;
  production?: boolean;
}): Record<string, unknown> {
  if (!content || !out)
    throw Error(
      'Use --content <public input folder> --out <new folder> [--with-media] [--production] [--at <ISO timestamp>]',
    );
  const input = realpathSync(content);
  const target = resolve(out);
  const manifest = target + '.manifest.json';
  if (!relative(input, target).startsWith('..') || existsSync(target) || existsSync(manifest)) {
    throw Error('Use a new output directory outside the input snapshot');
  }
  const instant = at ? new Date(at) : new Date();
  const data = readSnapshot(input, instant);
  const media = [...data.media].sort();
  if (embedded) {
    for (const path of media) {
      const file = join(input, path);
      if (realpathSync(file) !== file) throw Error('Media must be regular files');
      validSize(file);
    }
  }
  mkdirSync(target, { recursive: true });
  const sitemapPages = new Map();
  const files = [];
  function write(path, bytes) {
    const file = join(target, path);
    if (!path.startsWith('/') || path.includes('..') || files.includes(path))
      throw Error('Conflicting output ' + path);
    mkdirSync(dirname(file), { recursive: true });
    writeFileSync(file, bytes, { flag: 'wx' });
    validSize(file);
    files.push(path);
  }
  const html = (path, body) =>
    write(
      path + (path.endsWith('/') ? 'index' : '') + '.html',
      body.replace(/>\n[ \t]*</g, '><').trim() + '\n',
    );
  for (const lang of ['de', 'en'] as const) {
    const v = view(data, lang, production);
    const notePage = (page) => sitemapPages.set(urlFor('de', page), page);
    const prefix = v.home;
    const search = v.items.map(({ id, title, n, age, level, thumb, words, groups }) => ({
      id,
      title,
      n,
      age,
      level,
      thumb,
      words,
      groups,
    }));
    const selection = Object.fromEntries(
      v.items.map(({ id, title, pages, thumb }) => [id, { title, thumb, pages }]),
    );
    write('/data/' + lang + '.json', JSON.stringify(search));
    write('/data/' + lang + '-print.json', JSON.stringify(selection));
    const lists = [['', v.homeItems], ...Object.values(v.groups).map((g) => [g.id, g.members] as const)] as const;
    for (const [key, list] of lists) {
      if (key && !list.length) continue;
      const firstSize = key ? INITIAL : HOME_GRID;
      const pages = Math.ceil(Math.max(0, list.length - firstSize) / STEP) + 1;
      for (let number = 1; number <= pages; number++) {
        html(urlFor(lang, { key, number }), gallery(v, key, number));
        notePage({ key, number });
      }
    }
    for (const item of v.items) {
      html('/_sheets/' + lang + '/' + item.id, detail(v, item));
      notePage({ item });
    }
    html(v.path('themen'), allTopics(v));
    notePage({ key: 'themen' });
    html(v.path('kalender'), calendar(v));
    notePage({ key: 'kalender' });
    html(v.path('kita'), preschool(v));
    notePage({ key: 'kita' });
    for (const pack of v.packs) {
      html(v.path('kita/' + pack.slug), preschoolPack(v, pack));
      notePage({ key: 'kita/' + pack.slug });
    }
    for (const key of ['impressum', 'datenschutz'] as const) {
      html(v.path(key), legalPage(v, key));
      notePage({ key });
    }
    html(prefix + '404', missing(v));
  }

  for (const name of readdirSync(join(project, 'assets')).sort()) {
    if (/\.(mjs|css|webp|svg)$/.test(name))
      write('/assets/' + name, readFileSync(join(project, 'assets', name)));
  }
  write('/assets/topics.svg', topicSprite(icons));
  const common = join(project, '../assets');
  for (const name of [
    'favicon.svg',
    ...readdirSync(join(common, 'fonts'))
      .filter((f) => /^(?:OFL-[\w-]+\.txt|[\w-]+\.woff2)$/.test(f))
      .map((f) => 'fonts/' + f),
  ]) {
    write('/assets/' + name, readFileSync(join(common, name)));
  }

  const ids = data.items.map((x) => x.id);
  let worker = readFileSync(join(project, 'lib/route.ts'), 'utf8')
    .replace(/\/\*PUBLISHED_IDS\*\/\s*\[\]/, JSON.stringify(ids))
    .replace(/\/\*ACTIVE_ALIASES\*\/\s*\{\}/, JSON.stringify(data.aliases));
  if (
    worker.includes('/*PUBLISHED_IDS') ||
    worker.includes('/*ACTIVE_ALIASES') ||
    !worker.includes(JSON.stringify(ids))
  )
    throw Error('Pages router generation failed');
  if (production) {
    // The test deployment hides itself behind X-Robots-Tag; production must not.
    const open = worker.replace(/ *'X-Robots-Tag': 'noindex, nofollow',\n/, '');
    if (open === worker || open.includes('X-Robots-Tag'))
      throw Error('Pages router production transform failed');
    worker = open;
  }
  // Send every retired spelling straight to the published, extensionless URL.
  // Share this map with the LAN server so both surfaces resolve old bookmarks.
  const legacyPaths: Record<string, string> = {};
  function remember(from: string, to: string) {
    if (from === to || !files.includes(to + '.html')) return;
    for (const suffix of ['', '/', '.html']) legacyPaths[from + suffix] = to;
  }
  const legacyKeys = [
    'kita',
    'kalender',
    'themen',
    'impressum',
    'datenschutz',
    ...data.packs.map((p) => 'kita/' + p.slug),
    ...[...data.categories, ...data.topics].map((g) => g.id),
  ];
  for (const key of legacyKeys) remember('/en' + localPath('de', key), localPath('en', key));
  for (const { slug } of data.packs) {
    remember('/kita-' + slug, localPath('de', 'kita/' + slug));
    remember('/en/kita-' + slug, localPath('en', 'kita/' + slug));
  }
  // The pre-2025 site nested topic pages under their category
  // (/tiere/katzen/, /feste/ostern/). Those URLs still earn search
  // impressions but answer 404 today, so send each one to the closest
  // current page instead of dropping the signal (2027-01 SEO fixes, #1).
  const hierarchicalLegacy: Record<string, string> = {
    '/feste': '/jahreszeiten',
    '/feste/ostern': '/ostern',
    '/feste/halloween': '/halloween',
    '/feste/weihnachten': '/weihnachten',
    '/tiere/katzen': '/haustiere',
    '/tiere/hunde': '/haustiere',
    '/tiere/bienen': '/tiere',
    '/en/feste': '/en/seasons',
    '/en/feste/ostern': '/en/easter',
    '/en/feste/halloween': '/en/halloween',
    '/en/feste/weihnachten': '/en/christmas',
    '/en/tiere/katzen': '/en/pets',
    '/en/tiere/hunde': '/en/pets',
    '/en/tiere/bienen': '/en/animals',
  };
  for (const [from, to] of Object.entries(hierarchicalLegacy)) remember(from, to);
  write(
    '/_redirects',
    [
      '/kita/ /kita 308',
      ...data.packs.map(({ slug }) => '/kita/' + slug + '/ /kita/' + slug + ' 308'),
      ...Object.entries(legacyPaths).map(([from, to]) => from + ' ' + to + ' 301'),
    ].join('\n') + '\n',
  );
  // The output is a Pages advanced-mode deployment (a _worker.js at the
  // root), where a functions/ directory is ignored entirely. The unique
  // visitor census therefore has to live inside the worker: the builder
  // embeds functions/_unique-visitors.js verbatim (only its `export`
  // keywords are stripped, so the census logic stays single-sourced) and
  // wraps the detail worker with the /api/uniques endpoint and the
  // pageview counter that mirror functions/api/uniques.js and
  // functions/_middleware.js. Dropping this composition silently kills
  // the census, as the 2026-12-30 production cutover proved.
  const census = readFileSync(join(project, '../functions/_unique-visitors.js'), 'utf8').replace(
    /^export /gm,
    '',
  );
  if (/^export /m.test(census) || !census.includes('function recordUnique') || !census.includes('function readUniques'))
    throw Error('Census module embedding failed');
  if (!worker.includes('export default {')) throw Error('Detail worker composition failed');
  const censusGlue = '\n' +
    'const detailWorker = ' + worker.slice(worker.indexOf('export default {') + 'export default '.length) +
    '\n' + census + '\n' + `
const censusHosts = new Set(['ausmalwiese.de', 'www.ausmalwiese.de']);
const censusExcludedPaths = new Set(['/traffic', '/traffic.html', '/stats', '/stats.html']);
function censusJson(body, status) {
  return new Response(JSON.stringify(body), {
    status: status || 200,
    headers: {
      'content-type': 'application/json; charset=utf-8',
      'cache-control': 'no-store',
      'cdn-cache-control': 'no-store',
      'cloudflare-cdn-cache-control': 'no-store',
      'x-robots-tag': 'noindex',
    },
  });
}
async function handleUniquesRequest(request, env) {
  if (request.method !== 'GET') return censusJson({ error: 'method_not_allowed' }, 405);
  if (!env || !env.DB) return censusJson({ error: 'uniques_not_configured' }, 503);
  try {
    return censusJson(await readUniques(env, new Date()));
  } catch {
    return censusJson({ error: 'uniques_unavailable' }, 500);
  }
}
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/uniques') return handleUniquesRequest(request, env);
    const response = ${production ? 'withPageNonce(await detailWorker.fetch(request, env))' : 'await detailWorker.fetch(request, env)'};
    try {
      const userAgent = request.headers.get('user-agent') || '';
      const ip = request.headers.get('cf-connecting-ip') || '';
      const purpose = [
        request.headers.get('purpose') || '',
        request.headers.get('sec-purpose') || '',
        request.headers.get('x-moz') || '',
      ].join(' ').toLowerCase();
      const contentType = response.headers.get('content-type') || '';
      const countable =
        env && env.DB && env.VISITOR_HMAC_KEY &&
        request.method === 'GET' &&
        censusHosts.has(url.hostname) &&
        !url.pathname.startsWith('/api/') &&
        !censusExcludedPaths.has(url.pathname) &&
        response.status === 200 &&
        contentType.includes('text/html') &&
        !/(prefetch|prerender)/.test(purpose) &&
        !(request.cf && request.cf.botManagement && request.cf.botManagement.verifiedBot === true) &&
        userAgent !== '' &&
        ip !== '';
      if (countable && ctx && typeof ctx.waitUntil === 'function')
        ctx.waitUntil(recordUnique(env, { ip, userAgent, headers: request.headers, cf: request.cf, now: new Date() }).catch(() => {}));
    } catch {
      // Census counting must never affect the served response.
    }
    return response;
  },
};
`;
  const detailHead = worker.slice(0, worker.indexOf('export default {'));
  write('/_worker.js', detailHead + censusGlue);
  write(
    '/_routes.json',
    JSON.stringify({
      version: 1,
      include: ['/*'],
      exclude: [
        '/assets/*',
        '/media/*',
        '/data/*',
        '/_sheets/*',
        '/api/stats/*',
        '/favicon.ico',
        '/robots.txt',
        '/sitemap.xml',
        '/catalog.json',
        '/topics.json',
        '/categories.json',
        '/category-topics.json',
        '/legacy-id-aliases.json',
        '/google7e69cee667102729.html',
      ],
    }),
  );
  // Google Search Console ownership proof, copied verbatim in both modes.
  write(
    '/google7e69cee667102729.html',
    readFileSync(join(project, '../google7e69cee667102729.html')),
  );
  write('/_headers', headersTxt(production));
  write('/robots.txt', robotsTxt(production));
  if (production) {
    const refs = [...sitemapPages.values()];
    write('/sitemap.xml', sitemapXml([...refs.filter((r) => !r.item), ...refs.filter((r) => r.item)]));
  }
  if (files.length + media.length > 20000) throw Error('Pages file budget exceeded');
  if (embedded) {
    for (const path of media) {
      const dest = join(target, path);
      mkdirSync(dirname(dest), { recursive: true });
      copyFileSync(join(input, path), dest, constants.COPYFILE_EXCL);
    }
  }
  let watermarked = 0;
  if (embedded && production) {
    // Production previews carry the tile watermark (the info card on every
    // detail page promises prints and downloads without it): regenerate each
    // embedded preview copy from its clean print sibling with
    // preview/tools/tile-watermark.py. Test builds keep source previews
    // verbatim. Fail closed: a production build must never ship an
    // unwatermarked or skipped preview.
    const python = process.env.TILE_WATERMARK_PYTHON || 'python3';
    try {
      execFileSync(python, ['-c', 'import PIL'], { stdio: 'pipe' });
    } catch {
      throw Error(
        'Tile watermark needs a Python with Pillow (requirements-build.txt); ' +
          'set TILE_WATERMARK_PYTHON to a suitable interpreter. Tried: ' +
          python,
      );
    }
    const watermarkArgs = [join(project, 'tools', 'tile-watermark.py'), '--root', target, '--content', input];
    if (process.env.TILE_WATERMARK_CACHE_DIR)
      watermarkArgs.push('--cache-dir', process.env.TILE_WATERMARK_CACHE_DIR);
    const output = execFileSync(python, watermarkArgs, {
      encoding: 'utf8',
      maxBuffer: 16 * 1024 * 1024,
    });
    const summary = /processed=(\d+) skipped=(\d+)/.exec(output);
    if (!summary || Number(summary[2]) > 0 || Number(summary[1]) === 0)
      throw Error('Tile watermark step failed: ' + output.trim());
    watermarked = Number(summary[1]);
  }
  const report = {
    built: instant.toISOString(),
    catalog: data.revision,
    activities: ids.length,
    sheets: data.items.reduce((n, x) => n + x.files.de.pages.length, 0),
    categories: data.categories.length,
    topics: data.topics.length,
    details: ids.length * 2,
    html: files.filter((x) => x.endsWith('.html')).length,
    media: media.length,
    pagesFiles: files.length + media.length,
    embedded,
    production,
    watermarked,
    sitemap: production ? sitemapPages.size * 2 : 0,
  };
  writeFileSync(manifest, JSON.stringify({ report, files, media, ids, aliases: data.aliases, legacyPaths }), {
    flag: 'wx',
  });
  return report;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  console.log(JSON.stringify(build(parseArgs({ options }).values)));
}
