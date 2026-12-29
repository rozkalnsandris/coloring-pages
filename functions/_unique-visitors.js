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

const BERLIN_TZ = "Europe/Berlin";
const PERIOD_TYPES = ["day", "week", "month"];

const KNOWN_BOTS = [
  "googlebot", "bingbot", "duckduckbot", "yandexbot", "baiduspider",
  "applebot", "oai-searchbot", "gptbot", "chatgpt-user",
  "claude-searchbot", "claudebot", "perplexitybot", "bytespider",
  "facebookexternalhit",
];
const GENERIC_BOT = /(bot|crawler|spider|slurp|headless|mediatoolkit)/;

export function isBotUserAgent(userAgent) {
  const ua = String(userAgent || "").toLowerCase();
  if (!ua) return true;
  if (KNOWN_BOTS.some((needle) => ua.includes(needle))) return true;
  return GENERIC_BOT.test(ua);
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

export async function recordUnique(env, { ip, userAgent, now = new Date() } = {}) {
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
