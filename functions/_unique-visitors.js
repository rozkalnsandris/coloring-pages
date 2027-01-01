// Server-side unique visitor census (Andris decision 2026-12-29, reversing
// the #182 removal for this narrowly defined configuration only).
//
// Zensus counting: no cookies, no localStorage access, no fingerprinting.
// The raw IP address is never stored. A visitor is recognised only as an
// HMAC-SHA-256 hash of IP + User-Agent, keyed with the VISITOR_HMAC_KEY
// secret and with the period itself inside the HMAC message, so the day,
// ISO-week and month hash sets are not comparable with each other. When a
// period ends, its hashes are deleted (lazy rollover) and only the period
// total remains. Legal basis: Art. 6(1)(f) GDPR; § 25 TDDDG is not engaged
// because nothing is stored on or read from the visitor's device.
//
// Bot filtering (Andris, 2027-01-01: "Botus vajag filtrēt ārā"): a UA-only
// filter let spoofed-Chrome scrapers through, so counting now also requires
// a browser-like navigation request. The extra signals (request headers and
// Cloudflare cf properties) are evaluated in memory only for that decision
// and are never stored; the stored hash remains IP + User-Agent as before.

const BERLIN_TZ = "Europe/Berlin";
const PERIOD_TYPES = ["day", "week", "month"];

const KNOWN_BOTS = [
  // Search engines and AI crawlers
  "googlebot", "googleother", "google-inspectiontool", "adsbot-google",
  "storebot-google", "google-read-aloud", "feedfetcher-google",
  "bingbot", "bingpreview", "msnbot", "adidxbot", "duckduckbot",
  "yandexbot", "yandex", "baiduspider", "sogou", "exabot", "seznambot",
  "yeti", "daumoa", "coccocbot", "applebot", "petalbot",
  "oai-searchbot", "gptbot", "chatgpt-user", "claude-searchbot",
  "claudebot", "claude-user", "perplexitybot", "perplexity-user",
  "bytespider", "tiktokspider", "amazonbot", "ccbot", "cohere-ai",
  "ai2bot", "diffbot", "omgili", "timpibot", "imagesiftbot",
  "webzio-extended", "meta-externalagent", "meta-webindexer",
  "deepseekbot", "mistralai-user",
  // SEO / analytics crawlers and link tools
  "ahrefsbot", "semrushbot", "mj12bot", "dotbot", "blexbot",
  "dataforseobot", "serpstatbot", "ia_archiver", "archive.org_bot",
  "builtwith", "wappalyzer", "netcraft", "dataprovider.com",
  // Social / preview fetchers
  "facebookexternalhit", "facebookcatalog", "twitterbot", "linkedinbot",
  "pinterestbot", "redditbot", "discordbot", "telegrambot", "whatsapp",
  "slackbot", "slack-imgproxy", "skypeuripreview", "mastodon",
  "iframely", "embedly", "outbrain", "taboola",
];
const GENERIC_BOT = /(bot|robot|crawler|crawl|spider|slurp|scraper|scraping|headless|phantomjs|selenium|puppeteer|playwright|lighthouse|pagespeed|gtmetrix|pingdom|uptime|monitoring|validator|scanner|fetcher|preview|archiver|mediatoolkit|curl|wget|python|aiohttp|httpx|urllib|go-http-client|java\/|okhttp|libwww|httpclient|axios|node-fetch|mechanize|zgrab|censys|shodan|leakix)/;

export function isBotUserAgent(userAgent) {
  const ua = String(userAgent || "").toLowerCase();
  if (!ua) return true;
  // Real browser UAs never contain a URL; crawler UAs routinely do
  // ("Mozilla/5.0 (compatible; FooBot/1.0; +https://example.com/bot)").
  if (ua.includes("http")) return true;
  if (KNOWN_BOTS.some((needle) => ua.includes(needle))) return true;
  return GENERIC_BOT.test(ua);
}

// Pure hosting / cloud networks whose addresses are servers, not people's
// browsers. Matched as substrings of Cloudflare's asOrganization. Consumer
// ISPs and VPN brands are deliberately absent: a parent on a VPN is still a
// visitor. Amazon's own Silk browser (real people on Kindle Fire) is the
// one exception and is checked in isBotRequest.
const DATACENTER_ORGS = [
  "hetzner", "ovh", "digitalocean", "contabo", "leaseweb", "vultr",
  "choopa", "linode", "akamai connected cloud", "datacamp", "m247",
  "scaleway", "kamatera", "upcloud", "hostinger", "amazon technologies",
  "amazon.com", "amazon web services", "oracle", "alibaba", "tencent",
];

function headerValue(headers, name) {
  if (!headers) return "";
  if (typeof headers.get === "function") return String(headers.get(name) || "");
  return String(headers[name] || headers[name.toLowerCase()] || "");
}

// Full bot decision for one page request. `headers` is the request's
// Headers object (or a plain lower-case-key object in tests); `cf` is
// request.cf when the platform provides it. Returns true when the request
// must NOT be counted.
export function isBotRequest({ userAgent, headers, cf } = {}) {
  if (isBotUserAgent(userAgent)) return true;

  const botManagement = (cf && cf.botManagement) || {};
  if (botManagement.verifiedBot === true) return true;
  // Bot score exists only on plans that provide it; use it when present.
  if (typeof botManagement.score === "number" && botManagement.score < 30) return true;

  // Datacenter egress: spoofed-Chrome and headless scrapers overwhelmingly
  // run on hosting networks, real visitors on consumer ISPs.
  const org = String((cf && cf.asOrganization) || "").toLowerCase();
  const uaLower = String(userAgent || "").toLowerCase();
  if (org && !uaLower.includes("silk/") && DATACENTER_ORGS.some((needle) => org.includes(needle))) {
    return true;
  }

  // Browser navigation fingerprint. Every current browser (Chrome, Edge,
  // Firefox, Safari) sends Accept with text/html, an Accept-Language and
  // Fetch Metadata on a page navigation; plain HTTP clients and scraper
  // libraries send some or none of these.
  const accept = headerValue(headers, "accept").toLowerCase();
  if (!accept.includes("text/html")) return true;
  if (!headerValue(headers, "accept-language").trim()) return true;

  const fetchDest = headerValue(headers, "sec-fetch-dest").toLowerCase();
  const fetchMode = headerValue(headers, "sec-fetch-mode").toLowerCase();
  // Fetch Metadata present but describing something other than a page
  // navigation (a fetch/XHR/subresource load) is not a visit.
  if (fetchMode && fetchMode !== "navigate") return true;
  if (fetchDest && fetchDest !== "document" && fetchMode !== "navigate") return true;

  let signals = 0;
  if (fetchDest === "document") signals += 2;
  if (fetchMode === "navigate") signals += 2;
  if (headerValue(headers, "sec-fetch-site")) signals += 1;
  if (headerValue(headers, "sec-fetch-user")) signals += 1;
  if (headerValue(headers, "upgrade-insecure-requests") === "1") signals += 1;
  if (headerValue(headers, "sec-ch-ua")) signals += 1;
  if (accept.includes("application/xhtml+xml")) signals += 1;
  // Modern browsers score 4+; a lone generic Accept header scores 0-1.
  return signals < 3;
}

const berlinParts = new Intl.DateTimeFormat("en-CA", {
  timeZone: BERLIN_TZ,
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
});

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
  const week = 1 + Math.round((thursday - firstThursday) / (7 * 86400000));
  return `${isoYear}-W${String(week).padStart(2, "0")}`;
}

export function periodKeys(date = new Date()) {
  const parts = {};
  for (const part of berlinParts.formatToParts(date)) {
    if (part.type !== "literal") parts[part.type] = part.value;
  }
  const year = Number(parts.year);
  const month = Number(parts.month);
  const day = Number(parts.day);
  const mm = String(month).padStart(2, "0");
  const dd = String(day).padStart(2, "0");
  return {
    day: `${year}-${mm}-${dd}`,
    week: isoWeekKey(year, month, day),
    month: `${year}-${mm}`,
  };
}

export async function hmacHex(key, message) {
  const encoder = new TextEncoder();
  const cryptoKey = await crypto.subtle.importKey(
    "raw",
    encoder.encode(String(key)),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const signature = await crypto.subtle.sign("HMAC", cryptoKey, encoder.encode(String(message)));
  return [...new Uint8Array(signature)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

let schemaReady = false;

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

export async function recordUnique(env, { ip, userAgent, headers, cf, now = new Date() } = {}) {
  if (!env?.DB || !env?.VISITOR_HMAC_KEY) return;
  if (!ip || !userAgent || isBotRequest({ userAgent, headers, cf })) return;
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
    if (row && typeof row.period_key === "string" && Number.isSafeInteger(row.unique_count)) {
      byKey.set(row.period_key, row.unique_count);
    }
  }
  if (currentKey) byKey.set(currentKey, currentCount);
  return [...byKey.entries()]
    .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))
    .slice(-limit)
    .map(([period_key, unique]) => ({ period_key, unique }));
}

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

  const totalsByType = {};
  for (const [type, limit] of [["day", 30], ["week", 12], ["month", 12]]) {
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
    basis: "server-side-hmac-census",
    generated_at: now.toISOString(),
  };
}
