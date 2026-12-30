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
import { parseArgs } from 'node:util';
import { fileURLToPath } from 'node:url';
import { readSnapshot, view, localPath } from './lib/catalog.ts';
import { headersTxt, missing, robotsTxt, sitemapXml, urlFor } from './lib/shell.ts';
import { legalPage } from './lib/legal.ts';
import { allTopics, gallery } from './lib/gallery.ts';
import { detail } from './lib/detail.ts';
import { calendar, preschool, preschoolPack } from './lib/explore.ts';
import { INITIAL, STEP } from './assets/shared.mjs';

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
    const lists = [['', v.items], ...Object.values(v.groups).map((g) => [g.id, g.members] as const)] as const;
    for (const [key, list] of lists) {
      if (!list.length) continue;
      const pages = Math.ceil(Math.max(0, list.length - INITIAL) / STEP) + 1;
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
  // Keep the old German slugs under /en/ usable. The standard Pages HTML
  // redirects handle .html on normal page paths, including both calendars.
  const legacyPaths = {};
  const legacyKeys = [
    'kita',
    'kalender',
    'themen',
    ...data.packs.map((p) => 'kita/' + p.slug),
    ...[...data.categories, ...data.topics].map((g) => g.id),
  ];
  for (const key of legacyKeys) {
    const from = '/en' + localPath('de', key);
    const to = localPath('en', key);
    if (from === to || !files.includes(to + '.html')) continue;
    for (const suffix of ['', '/', '.html']) legacyPaths[from + suffix] = to;
  }
  // The live Pages pilot serves five rules the generated legacy map does
  // not produce (two 308 trailing-slash rules, three .html targets in full
  // form). They go first: the first matching _redirects rule wins, so the
  // pilot form beats the generated '/en/kalender.html -> /en/calendar'.
  const pilotRules = [
    '/en/datenschutz.html /en/privacy-policy.html 301',
    '/en/impressum.html /en/legal-notice.html 301',
    '/en/kalender.html /en/calendar.html 301',
    '/kita/ /kita 308',
    '/kita/herbst/ /kita/herbst 308',
  ];
  const generatedRules = Object.entries(legacyPaths).map(
    ([from, to]) => from + ' ' + to + ' 301',
  );
  write(
    '/_redirects',
    [...pilotRules.filter((rule) => !generatedRules.includes(rule)), ...generatedRules].join(
      '\n',
    ) + '\n',
  );
  write('/_worker.js', worker);
  // The worker is the only server-side hook left in advanced mode, so it
  // must see every HTML page: it carries the detail guard, the /api/uniques
  // census endpoint and the census counting hook (the retired Pages
  // Functions middleware counted page views the same way). Pure static
  // payloads stay excluded so assets keep the direct Pages fast path.
  write(
    '/_routes.json',
    JSON.stringify({
      version: 1,
      include: ['/*', '/api/uniques'],
      exclude: [
        '/assets/*',
        '/media/*',
        '/_sheets/*',
        '/data/*',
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
