// Static Pages redirects cannot select an HTML file by query string.
// The builder embeds only the published identifiers and active redirects.
//
// Dual-use module: build.ts embeds this file verbatim as the Cloudflare
// Pages _worker.js, so it must remain valid plain JavaScript - erasable
// TypeScript only (no annotations). Types are documented with JSDoc.
/**
 * @param {URL} url
 * @param {Set<string>} ids - published activity IDs
 * @param {Record<string, string>} aliases - retired ID -> current ID
 * @returns {{ status: number, path?: string, location?: string } | null}
 */
export function routeDetail(url, ids, aliases) {
  const match = url.pathname.match(/^\/(en\/)?detail(?:\.html|\/)?$/);
  if (!match) return null;
  const lang = match[1] ? 'en' : 'de';
  const base = lang === 'en' ? '/en/' : '/';
  const args = url.searchParams.getAll('id');
  const id = args[0];
  const missing = { status: 404, path: base + '404' };
  if (args.length !== 1 || !/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(id) || id.length > 80) return missing;
  if (!ids.has(id)) {
    if (!Object.hasOwn(aliases, id) || !ids.has(aliases[id])) return missing;
    url.searchParams.set('id', aliases[id]);
  }
  if (url.pathname !== base + 'detail' || !ids.has(id)) {
    return { status: 301, location: base + 'detail' + url.search };
  }
  return { status: 200, path: '/_sheets/' + lang + '/' + id };
}

// ---------------------------------------------------------------------------
// Unique visitor census, ported verbatim in behaviour from the retired
// Pages Functions (functions/_unique-visitors.js, functions/api/uniques.js
// and functions/_middleware.js). Andris decision 2026-12-29: server-side
// HMAC census - no cookies, no localStorage access, no fingerprinting. The
// raw IP address is never stored. A visitor is recognised only as an
// HMAC-SHA-256 hash of IP + User-Agent, keyed with the VISITOR_HMAC_KEY
// secret and with the period itself inside the HMAC message, so the day,
// ISO-week and month hash sets are not comparable with each other. When a
// period ends, its hashes are deleted (lazy rollover) and only the period
// total remains. Storage is the D1 binding DB, tables unique_visitor_hashes
// and unique_period_totals - the same binding and schema the Functions used,
// so the existing Pages project binding keeps working unchanged.
// ---------------------------------------------------------------------------

const BERLIN_TZ = 'Europe/Berlin';
const PERIOD_TYPES = ['day', 'week', 'month'];

const KNOWN_BOTS = [
  'googlebot', 'bingbot', 'duckduckbot', 'yandexbot', 'baiduspider',
  'applebot', 'oai-searchbot', 'gptbot', 'chatgpt-user',
  'claude-searchbot', 'claudebot', 'perplexitybot', 'bytespider',
  'facebookexternalhit',
];
const GENERIC_BOT = /(bot|crawler|spider|slurp|headless|mediatoolkit)/;

/**
 * @param {string} userAgent
 * @returns {boolean}
 */
export function isBotUserAgent(userAgent) {
  const ua = String(userAgent || '').toLowerCase();
  if (!ua) return true;
  if (KNOWN_BOTS.some((needle) => ua.includes(needle))) return true;
  return GENERIC_BOT.test(ua);
}

const berlinParts = new Intl.DateTimeFormat('en-CA', {
  timeZone: BERLIN_TZ,
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
});

/**
 * @param {number} year
 * @param {number} month
 * @param {number} day
 * @returns {string}
 */
function isoWeekKey(year, month, day) {
  // ISO-8601 week date of the Berlin calendar day, computed in UTC so the
  // host timezone cannot skew the result.
  const date = new Date(Date.UTC(year, month - 1, day));
  const dayNum = (date.getUTCDay() + 6) % 7; // Monday = 0
  const thursday = new Date(date.getTime() + (3 - dayNum) * 86400000);
  const isoYear = thursday.getUTCFullYear();
  const jan4 = new Date(Date.UTC(isoYear, 0, 4));
  const jan4DayNum = (jan4.getUTCDay() + 6) % 7;
  const firstThursday = new Date(jan4.getTime() + (3 - jan4DayNum) * 86400000);
  const week = 1 + Math.round((thursday.getTime() - firstThursday.getTime()) / (7 * 86400000));
  return `${isoYear}-W${String(week).padStart(2, '0')}`;
}

/**
 * @param {Date} date
 * @returns {{ day: string, week: string, month: string }}
 */
export function periodKeys(date = new Date()) {
  const parts = { year: '', month: '', day: '' };
  for (const part of berlinParts.formatToParts(date)) {
    if (part.type !== 'literal') parts[part.type] = part.value;
  }
  const year = Number(parts.year);
  const month = Number(parts.month);
  const day = Number(parts.day);
  const mm = String(month).padStart(2, '0');
  const dd = String(day).padStart(2, '0');
  return {
    day: `${year}-${mm}-${dd}`,
    week: isoWeekKey(year, month, day),
    month: `${year}-${mm}`,
  };
}

/**
 * @param {string} key
 * @param {string} message
 * @returns {Promise<string>}
 */
export async function hmacHex(key, message) {
  const encoder = new TextEncoder();
  const cryptoKey = await crypto.subtle.importKey(
    'raw',
    encoder.encode(String(key)),
    { name: 'HMAC', hash: 'SHA-256' },
    false,
    ['sign'],
  );
  const signature = await crypto.subtle.sign('HMAC', cryptoKey, encoder.encode(String(message)));
  return [...new Uint8Array(signature)].map((b) => b.toString(16).padStart(2, '0')).join('');
}

let schemaReady = false;

/**
 * @param {any} env
 */
export async function ensureSchema(env) {
  if (schemaReady) return;
  try {
    await env.DB.batch([
      env.DB.prepare(
        `CREATE TABLE IF NOT EXISTS unique_visitor_hashes (
           period_type TEXT NOT NULL,
           period_key TEXT NOT NULL,
           visitor_hash TEXT NOT NULL,
           PRIMARY KEY (period_type, period_key, visitor_hash)
         )`,
      ),
      env.DB.prepare(
        `CREATE INDEX IF NOT EXISTS idx_unique_visitor_hashes_period
           ON unique_visitor_hashes (period_type, period_key)`,
      ),
      env.DB.prepare(
        `CREATE TABLE IF NOT EXISTS unique_period_totals (
           period_type TEXT NOT NULL,
           period_key TEXT NOT NULL,
           unique_count INTEGER NOT NULL DEFAULT 0 CHECK (unique_count >= 0),
           closed_at TEXT,
           PRIMARY KEY (period_type, period_key)
         )`,
      ),
    ]);
    schemaReady = true;
  } catch (error) {
    schemaReady = false;
    throw error;
  }
}

function rolloverStatements(env, keys) {
  const statements = [];
  for (const type of PERIOD_TYPES) {
    statements.push(
      env.DB.prepare(
        `INSERT INTO unique_period_totals (period_type, period_key, unique_count, closed_at)
         SELECT period_type, period_key, COUNT(*), datetime('now')
         FROM unique_visitor_hashes
         WHERE period_type = ? AND period_key <> ?
         GROUP BY period_type, period_key
         ON CONFLICT (period_type, period_key)
         DO UPDATE SET unique_count = excluded.unique_count, closed_at = excluded.closed_at`,
      ).bind(type, keys[type]),
      env.DB.prepare(
        `DELETE FROM unique_visitor_hashes WHERE period_type = ? AND period_key <> ?`,
      ).bind(type, keys[type]),
    );
  }
  return statements;
}

async function closeStalePeriods(env, keys) {
  await env.DB.batch(rolloverStatements(env, keys));
}

/**
 * @param {any} env
 * @param {any} hit - { ip, userAgent, now? }
 */
export async function recordUnique(env, hit) {
  const { ip, userAgent, now = new Date() } = hit ?? {};
  if (!env?.DB || !env?.VISITOR_HMAC_KEY) return;
  if (!ip || !userAgent || isBotUserAgent(userAgent)) return;
  await ensureSchema(env);
  const keys = periodKeys(now);
  const statements = [];
  for (const type of PERIOD_TYPES) {
    const hash = await hmacHex(
      env.VISITOR_HMAC_KEY,
      `${type}:${keys[type]}|${ip}|${userAgent}`,
    );
    statements.push(
      env.DB.prepare(
        `INSERT OR IGNORE INTO unique_visitor_hashes (period_type, period_key, visitor_hash)
         VALUES (?, ?, ?)`,
      ).bind(type, keys[type], hash),
    );
  }
  statements.push(...rolloverStatements(env, keys));
  await env.DB.batch(statements);
}

function mergeSeries(totalsRows, currentKey, currentCount, limit) {
  const byKey = new Map();
  for (const row of totalsRows || []) {
    if (row && typeof row.period_key === 'string' && Number.isSafeInteger(row.unique_count)) {
      byKey.set(row.period_key, row.unique_count);
    }
  }
  if (currentKey) byKey.set(currentKey, currentCount);
  return [...byKey.entries()]
    .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))
    .slice(-limit)
    .map(([period_key, unique]) => ({ period_key, unique }));
}

/**
 * @param {any} env
 * @param {Date} now
 */
export async function readUniques(env, now = new Date()) {
  await ensureSchema(env);
  const keys = periodKeys(now);
  await closeStalePeriods(env, keys);

  const currentRows = await env.DB.prepare(
    `SELECT period_type, COUNT(*) AS c FROM unique_visitor_hashes
     WHERE (period_type = 'day' AND period_key = ?)
        OR (period_type = 'week' AND period_key = ?)
        OR (period_type = 'month' AND period_key = ?)
     GROUP BY period_type`,
  ).bind(keys.day, keys.week, keys.month).all();
  const current = { day: 0, week: 0, month: 0 };
  for (const row of currentRows.results || []) {
    if (row.period_type in current) current[row.period_type] = Number(row.c) || 0;
  }

  const totalsByType = { day: [], week: [], month: [] };
  for (const [type, limit] of [['day', 30], ['week', 12], ['month', 12]]) {
    const rows = await env.DB.prepare(
      `SELECT period_key, unique_count FROM unique_period_totals
       WHERE period_type = ? ORDER BY period_key DESC LIMIT ?`,
    ).bind(type, limit).all();
    totalsByType[type] = rows.results || [];
  }

  return {
    today: { period_key: keys.day, unique: current.day },
    week: { period_key: keys.week, unique: current.week },
    month: { period_key: keys.month, unique: current.month },
    daily: mergeSeries(totalsByType.day, keys.day, current.day, 30),
    weekly: mergeSeries(totalsByType.week, keys.week, current.week, 12),
    monthly: mergeSeries(totalsByType.month, keys.month, current.month, 12),
    basis: 'server-side-hmac-census',
    generated_at: now.toISOString(),
  };
}

function uniquesJson(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'content-type': 'application/json; charset=utf-8',
      'cache-control': 'no-store',
      // The zone cache rule caches responses despite origin no-store
      // (observed live 2026-12-29: cf-cache-status HIT with a frozen
      // generated_at). The Cloudflare-specific headers below instruct the
      // edge itself not to store this response.
      'cdn-cache-control': 'no-store',
      'cloudflare-cdn-cache-control': 'no-store',
      'x-robots-tag': 'noindex',
    },
  });
}

// Read-only endpoint for the Traffic dashboard: unique visitor census
// totals (today / this ISO week / this calendar month + history). No
// visitor-level data is ever returned. Behaviour matches the retired
// functions/api/uniques.js exactly, including its error contract.
/**
 * @param {Request} request
 * @param {any} env
 * @returns {Promise<Response>}
 */
export async function uniquesResponse(request, env) {
  if (request.method !== 'GET') return uniquesJson({ error: 'method_not_allowed' }, 405);
  if (!env?.DB) return uniquesJson({ error: 'uniques_not_configured' }, 503);
  try {
    return uniquesJson(await readUniques(env, new Date()));
  } catch {
    return uniquesJson({ error: 'uniques_unavailable' }, 500);
  }
}

// Counting hook, ported from the retired functions/_middleware.js: a page
// view counts when the final response is a 200 HTML document on a counted
// host. Fail-open by design: counting runs in waitUntil after the response
// is produced and can never change, delay or break the response itself.
const COUNTED_HOSTS = new Set(['ausmalwiese.de', 'www.ausmalwiese.de']);
const EXCLUDED_PATHS = new Set(['/traffic', '/traffic.html', '/stats', '/stats.html']);

/**
 * @param {Request} request
 * @param {any} env
 * @param {Response} response
 * @returns {{ ip: string, userAgent: string } | null}
 */
export function censusHit(request, env, response) {
  const url = new URL(request.url);
  const userAgent = request.headers.get('user-agent') || '';
  const ip = request.headers.get('cf-connecting-ip') || '';
  const purpose = [
    request.headers.get('purpose') || '',
    request.headers.get('sec-purpose') || '',
    request.headers.get('x-moz') || '',
  ].join(' ').toLowerCase();
  const contentType = response.headers.get('content-type') || '';
  // `cf` is a Cloudflare extension of the Request object, absent elsewhere.
  const cf = /** @type {any} */ (request).cf;

  const countable =
    env?.DB && env?.VISITOR_HMAC_KEY &&
    request.method === 'GET' &&
    COUNTED_HOSTS.has(url.hostname) &&
    !url.pathname.startsWith('/api/') &&
    !EXCLUDED_PATHS.has(url.pathname) &&
    response.status === 200 &&
    contentType.includes('text/html') &&
    !/(prefetch|prerender)/.test(purpose) &&
    cf?.botManagement?.verifiedBot !== true &&
    userAgent !== '' &&
    ip !== '';

  return countable ? { ip, userAgent } : null;
}

const published = new Set(/*PUBLISHED_IDS*/ []);
const redirects = /*ACTIVE_ALIASES*/ {};
export const protection = {
  'X-Robots-Tag': 'noindex, nofollow',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'same-origin',
  'Cache-Control': 'no-cache',
  'Content-Security-Policy':
    "default-src 'self'; img-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'; object-src 'none'",
};

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/uniques') return uniquesResponse(request, env);
    const route = routeDetail(url, published, redirects);
    let response;
    if (!route) {
      response = await env.ASSETS.fetch(request);
    } else if (!['GET', 'HEAD'].includes(request.method)) {
      response = new Response(null, { status: 405, headers: { ...protection, Allow: 'GET, HEAD' } });
    } else if ('location' in route) {
      response = new Response(null, { status: route.status, headers: { ...protection, Location: route.location } });
    } else {
      const file = await env.ASSETS.fetch(new Request(new URL(route.path, url), { method: request.method }));
      const headers = new Headers(file.headers);
      for (const [k, v] of Object.entries(protection)) headers.set(k, v);
      response = file.status !== 200
        ? new Response(null, { status: 502, headers: protection })
        : new Response(file.body, { status: route.status, headers });
    }
    try {
      const hit = censusHit(request, env, response);
      if (hit && ctx) {
        ctx.waitUntil(
          recordUnique(env, { ip: hit.ip, userAgent: hit.userAgent, now: new Date() }).catch(() => {}),
        );
      }
    } catch {
      // Census counting must never affect the served response.
    }
    return response;
  },
};
