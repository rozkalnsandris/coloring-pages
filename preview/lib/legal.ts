import { readFileSync } from 'node:fs';
import { translate } from '../assets/shared.mjs';
import type { Lang, View } from './catalog.ts';
import { shell } from './shell.ts';
import { privacy } from './privacy.ts';

const source = (path: string): string =>
  readFileSync(new URL('../../' + path, import.meta.url), 'utf8');
const copy: Record<string, string> = JSON.parse(source('tools/en.json'));

// Reuse the provider's address and the public email_off markers from the
// imprint. Pages has a different data flow from the legacy application.
function extract(file: string): string {
  const match = source(file).match(/<main[^>]*>\s*<div class="container">([\s\S]*)<\/div>\s*<\/main>/);
  if (!match) throw Error('Legal content not found in ' + file);
  return match[1].trim();
}

const entities: Record<string, string> = {
  amp: '&',
  lt: '<',
  gt: '>',
  quot: '"',
  apos: "'",
  nbsp: ' ',
};
const unescapeHtml = (value: string): string =>
  value.replace(/&(#x?[0-9a-fA-F]+|\w+);/g, (whole, body: string) => {
    if (body.startsWith('#')) {
      const code =
        body[1] === 'x' || body[1] === 'X'
          ? parseInt(body.slice(2), 16)
          : parseInt(body.slice(1), 10);
      return Number.isFinite(code) ? String.fromCodePoint(code) : whole;
    }
    return entities[body] ?? whole;
  });
const escapeHtml = (value: string): string =>
  value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;');

// The same text-node translation the live English build applies: a text node
// is replaced only when its full normalised text has a tools/en.json entry.
function translateFragment(fragment: string): string {
  return fragment
    .split(/(<[^>]+>)/g)
    .map((part) => {
      if (part.startsWith('<')) return part;
      const key = unescapeHtml(part).replace(/\s+/g, ' ').trim();
      if (!key || !(key in copy)) return part;
      return part.replace(part.trim(), () => escapeHtml(copy[key]));
    })
    .join('');
}

export type LegalKey = 'impressum' | 'datenschutz';

export function legalContent(lang: Lang, key: LegalKey): string {
  const fragment = extract('impressum.html');
  const imprint = lang === 'en' ? translateFragment(fragment) : fragment;
  if (key === 'impressum') return imprint;
  const contact = imprint.match(/<p><strong>[^<]+<\/strong>[\s\S]*?<\/p>/)?.[0];
  if (!contact?.includes('href="mailto:')) throw Error('Missing data controller contact');
  return privacy(lang, contact);
}

const pages: Record<LegalKey, { title: [string, string]; description: [string, string] }> = {
  impressum: {
    title: ['Impressum', 'Legal notice'],
    description: [
      'Anbieterkennzeichnung und Kontakt für Ausmalwiese.',
      'Provider details and contact information for Ausmalwiese.',
    ],
  },
  datenschutz: {
    title: ['Datenschutz', 'Privacy policy'],
    description: [
      'Datenschutzhinweise für Ausmalwiese.',
      'Privacy information for Ausmalwiese.',
    ],
  },
};

export function legalPage(v: View, key: LegalKey): string {
  const page = pages[key];
  const t = translate(v.lang);
  return shell(
    v,
    { key, kind: 'inside', title: t(...page.title), description: t(...page.description) },
    `<article class="legalText">${legalContent(v.lang, key)}</article>`,
  );
}
