import { createHash } from 'node:crypto';
import { readFileSync as read } from 'node:fs';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import { indexedPages, printMedia } from '../../js/activity-media.mjs';
import '../../js/english-titles.js';
import '../../js/english.js';
import { KITA_PACKAGES, resolveKitaPackage } from '../../js/kita-packages.mjs';
import { RECENT, homeOrder, normalize, root } from '../assets/shared.mjs';
import ideas from './ideas.json' with { type: 'json' };

export type Lang = 'de' | 'en';
type Taxon = { id: string; label: string };
type Relation = { category: string; topic: string };
interface Activity {
  id: string;
  category: string;
  categories?: string[];
  topics?: string[];
  age: string;
  difficulty: string;
  title: string;
  published_at?: string;
  character?: string;
  thumb: string;
  preview: string;
  print: string;
}
interface Group extends Taxon {
  href: string;
  members: ViewItem[];
}

const source = (path) => read(new URL('../../' + path, import.meta.url), 'utf8');
const sha = (bytes) => createHash('sha256').update(bytes).digest('hex');
const validId = (id) => typeof id === 'string' && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id) && id.length <= 80;

// Match the public route registry without executing Python or consulting a live service.
const routes = Object.fromEntries(
  [
    ...source('tools/coloring-pages-sitemap')
      .split('EN_PATHS = {')[1]
      .split('}')[0]
      .matchAll(/"(\/[^"]*)": "(\/[^"]*)"/g),
  ].map(([, de, en]) => [de.replace(/\.html$/, ''), en.replace(/\.html$/, '')]),
);
const extra = {
  '/silvester': '/new-years-eve',
  '/fasching': '/carnival',
  '/muttertag': '/mothers-day',
  '/farben': '/colors',
  '/tierwissen': '/animal-facts',
  '/alltag': '/everyday-life',
  '/lebensraeume': '/habitats',
  '/kirche': '/church',
  '/monster': '/monsters',
  '/themen': '/topics',
};

export function localPath(lang: Lang, key: string): string {
  const de = '/' + (key === 'natur' ? 'essen-natur' : key);
  const en = routes[de] || extra[de];
  if (!en || !/^\/[a-z0-9/-]*$/.test(en)) throw Error('Missing route for ' + key);
  return lang === 'en' ? '/en' + en : de;
}

export const ranking = {
  // Public popularity snapshot. No counts, tracking or runtime API.
  day: '2026-12-29',
  ids: ['6239441', '4401274', '1066839', '6081808', '2326012', '4081682'],
};
const featured = [
  '3147286',
  '7613351',
  '7078476',
  '2584849',
  '4524084',
  '4207641',
  '4043987',
  '8840249',
  '9876845',
];
const examples = ['3147286', '7078476', 'cp-000008', '7884237', '2612596', '0821068'];

function localizedLabel(lang, group) {
  if (lang === 'de') return group.label;
  const label =
    { silvester: 'New Year’s Eve', natur: 'Nature & food', alphabet: 'German alphabet' }[group.id] ||
    globalThis.AusmalEnglish.categoryLabel(group.id);
  if (label === 'Coloring pages') throw Error('Missing label for ' + group.id);
  return label;
}

// Keep worksheet vocabulary as printed. English translations of the objects often
// start with a different letter, e.g. Katze and Käse on the K worksheet.
function localizedTitle(de, en) {
  if (de.category === 'alphabet' && /^[A-Z] is for /.test(en.title)) {
    const [, letter, first, last] = de.title.match(/^([A-Z]) (?:- )?(\S+) (?:und )?(\S+)$/) || [];
    if (letter) return `German ${letter} · ${first} & ${last}`;
  }
  return en.title;
}

function keywords(entry, en, groups) {
  const value = [entry.title, entry.character, en.title, ...groups].join(' ');
  const synonyms: [RegExp, string][] = [
    [/kätzchen|katze|\bcat\b|kitten/i, 'katze katzen kaetzchen cat cats kitten kitty'],
    [/hündchen|hund|dackel|welpe|\bdog\b/i, 'hund hunde welpe dog dogs puppy'],
    [/auto|feuerwehr|bagger|fahrzeug|lkw/i, 'auto autos car cars vehicle'],
    [/einhorn|unicorn/i, 'einhorn einhoerner unicorn unicorns'],
    [/dino/i, 'dino dinos dinosaurier dinosaur dinosaurs'],
    [/aus[s]+chneiden|basteln/i, 'basteln bastelvorlage schneiden craft cut paste'],
    [/pferd|pony|horse/i, 'pferd pferde horse horses pony'],
    [/hase|hasen|kaninchen|bunny|rabbit/i, 'hase hasen kaninchen bunny rabbit'],
  ];
  return [
    ...new Set(
      normalize(
        value +
          ' ' +
          synonyms
            .filter(([rx]) => rx.test(value))
            .map(([, words]) => words)
            .join(' '),
      ).split(' '),
    ),
  ].join(' ');
}

function filesFor(entry) {
  const { id, thumb, preview } = entry;
  const image = (path, role) => {
    if (
      typeof path !== 'string' ||
      !new RegExp('^/?media/' + id + '/' + role + '(?:-[a-f0-9]{64})?\\.webp$').test(path)
    )
      throw Error('Invalid WebP for ' + id);
    return '/' + path.replace(/^\//, '');
  };
  const pages = Object.hasOwn(entry, 'pages')
    ? indexedPages(entry)
    : [{ preview: image(preview, 'preview'), print: printMedia(entry.print, id, 1, 1) }];
  if (!pages.length || pages.some((x) => !x.print || !x.preview)) throw Error('Invalid page order for ' + id);
  return { thumb: image(thumb, 'thumb'), pages };
}

function weekPlan(catalog, instant) {
  // Evaluate the repository's existing browser-only selector at build time.
  type Weekly = {
    chooseEntry: (entries: Activity[], at: Date) => Activity | undefined;
    isoWeekInBerlin: (at: Date) => string;
  };
  const context = { window: {} as { AusmalWeekly?: Weekly }, document: { querySelector: () => null }, Date };
  runInNewContext(source('js/weekly-feature.js'), context);
  if (!context.window.AusmalWeekly) throw Error('Weekly selector did not load');
  const { chooseEntry, isoWeekInBerlin } = context.window.AusmalWeekly;
  const weeks: Record<string, string> = {};
  for (let i = 0; i < 14 && Object.keys(weeks).length < 13; i++) {
    // Use this instant for the first week, then sample Berlin's midweek
    // well clear of the Monday cutoff and daylight saving transitions.
    const delta = (3 - instant.getUTCDay() + 7) % 7 || 7;
    const time = i === 0 ? instant : new Date(instant.getTime() + (delta + (i - 1) * 7) * 86400000);
    const pick = chooseEntry(catalog, time);
    if (pick) weeks[isoWeekInBerlin(time)] = pick.id;
  }
  return weeks;
}

export function readSnapshot(folder: string, instant: Date = new Date()) {
  const file = (name: string) => read(join(folder, name + '.json'), 'utf8');
  const [pictures, category, topic, relation] = ['catalog', 'categories', 'topics', 'category-topics'].map(
    file,
  );
  const entries: Activity[] = JSON.parse(pictures);
  const cats = JSON.parse(category);
  const themes = JSON.parse(topic);
  const relations = JSON.parse(relation);
  if (
    relations.category_sha256 !== sha(category) ||
    relations.topic_sha256 !== sha(topic) ||
    cats.revision !== relations.category_revision ||
    themes.revision !== relations.topic_revision
  ) {
    throw Error('Category and topic revisions do not match');
  }
  const categories: Taxon[] = cats.categories,
    topics: Taxon[] = themes.topics;
  const groups = [...categories, ...topics];
  const ids = new Set<string>(),
    media = new Set<string>();
  const catIds = new Set(categories.map((x) => x.id)),
    topicIds = new Set(topics.map((x) => x.id));
  if (
    !entries.length ||
    new Set(groups.map((x) => x.id)).size !== groups.length ||
    groups.some((x) => !validId(x.id) || !x.label?.trim()) ||
    relations.links.some((x) => !catIds.has(x.category) || !topicIds.has(x.topic))
  )
    throw Error('Invalid taxonomy');

  const items = entries
    .map((de, index) => {
      const { id, age, difficulty: level } = de;
      const categories = de.categories ?? [de.category],
        topics = de.topics ?? [];
      if (
        !validId(id) ||
        ids.has(id) ||
        !de.title?.trim() ||
        !categories.includes(de.category) ||
        categories.some((x) => !catIds.has(x)) ||
        topics.some((x) => !topicIds.has(x)) ||
        !/^\d{1,2}-\d{1,2}$/.test(age) ||
        !['easy', 'normal', 'detailed'].includes(level)
      ) {
        throw Error('Invalid entry at ' + index);
      }
      ids.add(id);
      const en = globalThis.AusmalEnglish.localize(de);
      if (!en) throw Error('No validated English entry for ' + id);
      const files = { de: filesFor(de), en: filesFor(en) };
      for (const { thumb, pages } of Object.values(files)) {
        media.add(thumb);
        for (const { preview, print } of pages) {
          media.add(preview);
          media.add(print);
        }
      }
      const published =
        typeof de.published_at === 'string' &&
        /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(de.published_at)
          ? de.published_at.slice(0, 10)
          : undefined;
      const names = groups
        .filter((g) => [...categories, ...topics].includes(g.id))
        .flatMap((g) => [g.label, localizedLabel('en', g)]);
      const order = featured.indexOf(id);
      return {
        id,
        age,
        level,
        groups: [...categories, ...topics],
        topics,
        category: de.category,
        words: keywords(de, en, names),
        titles: { de: de.title, en: localizedTitle(de, en) },
        published,
        files,
        order: order >= 0 ? order : index + featured.length,
      };
    })
    .sort((a, b) => a.order - b.order);
  const aliases = Object.fromEntries(
    JSON.parse(source('metadata/legacy-id-aliases.json'))
      .aliases.filter((x) => validId(x.old_id) && !ids.has(x.old_id) && ids.has(x.new_id))
      .map((x) => [x.old_id, x.new_id]),
  );
  const resolve = (id) => aliases[id] || id;
  const packs = KITA_PACKAGES.map((pack) => {
    const def = { ...pack, activityIds: pack.activityIds.map(resolve) };
    if (!resolveKitaPackage(def, entries).complete) throw Error('Incomplete preschool pack ' + pack.slug);
    return def;
  });
  return {
    instant,
    items,
    // The importer prepends activities. Keep that publication order before
    // the editorial sort, including for entries without published_at.
    latest: entries.slice(0, RECENT).map(({ id }) => id),
    categories,
    topics,
    links: relations.links as Relation[],
    media,
    aliases,
    packs,
    weeks: weekPlan(entries, instant),
    popular: ranking.ids.map(resolve).filter((id) => ids.has(id)),
    examples: examples.map(resolve).filter((id) => ids.has(id)),
    revision: sha(pictures),
  };
}

export type Snapshot = ReturnType<typeof readSnapshot>;
export type View = ReturnType<typeof view>;
export interface ViewItem {
  id: string;
  published?: string;
  age: string;
  level: string;
  category: string;
  topics: string[];
  groups: string[];
  title: string;
  idea?: string;
  n: number;
  thumb: string;
  pages: Array<{ preview: string; print: string }>;
  words: string;
}

export function view(snapshot: Snapshot, lang: Lang, production = false) {
  const { categories, topics, links, packs, instant, weeks, examples, popular } = snapshot;
  const path = (key) => localPath(lang, key);
  const groups: Record<string, Group> = Object.fromEntries(
    [...categories, ...topics].map((g) => [
      g.id,
      { id: g.id, label: localizedLabel(lang, g), href: path(g.id), members: [] },
    ]),
  );
  const items = snapshot.items.map((x): ViewItem => {
    const { id, age, level, category, topics, words } = x;
    const { thumb, pages } = x.files[lang];
    const item = {
      id,
      published: x.published,
      age,
      level,
      category,
      topics,
      groups: x.groups,
      title: x.titles[lang],
      idea: ideas[id]?.[lang === 'en' ? 1 : 0],
      n: pages.length,
      thumb,
      pages,
      words,
    };
    for (const key of item.groups) groups[key].members.push(item);
    return item;
  });
  // A partial export may have registry topics with no published artwork.
  for (const group of Object.values(groups)) {
    if (!group.members.length) group.href = root(lang);
  }
  const byId = new Map(items.map((item) => [item.id, item] as const));
  const occurrences = new Map();
  for (const item of [...items].sort((a, b) => a.id.localeCompare(b.id))) {
    const key = item.title.toLowerCase();
    const variant = (occurrences.get(key) || 0) + 1;
    occurrences.set(key, variant);
    if (variant > 1) item.title += ' · ' + (lang === 'de' ? 'Variante ' : 'Version ') + variant;
  }
  const children = (category: string) =>
    links
      .filter((x) => x.category === category)
      .map((x) => groups[x.topic])
      .filter((g) => g.members.length)
      .sort((a, b) => a.label.localeCompare(b.label, lang));
  const take = (list: readonly string[]) => list.map((id) => byId.get(id)).filter((item) => !!item);
  const { latest, ordered } = homeOrder(items, snapshot.latest);
  return {
    lang,
    production,
    home: root(lang),
    path,
    instant,
    items,
    latest,
    homeItems: ordered.slice(latest.length),
    byId,
    groups,
    packs,
    take,
    categories: categories.map((g) => groups[g.id]).filter((g) => g.members.length),
    topics: topics.map((g) => groups[g.id]),
    children,
    weeks,
    popular: take(popular),
    examples: take(examples),
  };
}
