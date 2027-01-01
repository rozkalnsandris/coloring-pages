import test from "node:test";
import assert from "node:assert/strict";
import { periodKeys, hmacHex, isBotUserAgent, isBotRequest } from "../functions/_unique-visitors.js";

// periodKeys vectors (Europe/Berlin calendar, ISO weeks).
test("periodKeys ISO week vectors", () => {
  assert.equal(periodKeys(new Date("2026-01-01T12:00:00Z")).week, "2026-W01");
  assert.equal(periodKeys(new Date("2025-12-29T12:00:00Z")).week, "2026-W01");
  assert.equal(periodKeys(new Date("2026-12-29T12:00:00Z")).week, "2026-W53");
  assert.equal(periodKeys(new Date("2027-01-01T12:00:00Z")).week, "2026-W53");
});

test("periodKeys Berlin day boundary", () => {
  // 23:30 UTC in winter is already 00:30 CET on the next Berlin day.
  assert.equal(periodKeys(new Date("2026-12-29T23:30:00Z")).day, "2026-12-30");
  // 22:30 UTC in summer is already 00:30 CEST on the next Berlin day.
  assert.equal(periodKeys(new Date("2026-06-01T22:30:00Z")).day, "2026-06-02");
});

test("periodKeys day, week and month keys agree", () => {
  const keys = periodKeys(new Date("2026-12-29T12:00:00Z"));
  assert.equal(keys.day, "2026-12-29");
  assert.equal(keys.month, "2026-12");
  assert.equal(keys.week, "2026-W53");
  const summer = periodKeys(new Date("2026-06-01T22:30:00Z"));
  assert.equal(summer.day, "2026-06-02");
  assert.equal(summer.month, "2026-06");
});

test("hmacHex is deterministic and period-scoped", async () => {
  const a = await hmacHex("secret", "day:2026-12-29|203.0.113.7|UA");
  const b = await hmacHex("secret", "day:2026-12-29|203.0.113.7|UA");
  assert.equal(a, b);
  assert.match(a, /^[0-9a-f]{64}$/);
  const otherPeriod = await hmacHex("secret", "week:2026-W53|203.0.113.7|UA");
  assert.notEqual(a, otherPeriod);
  const otherKey = await hmacHex("other-secret", "day:2026-12-29|203.0.113.7|UA");
  assert.notEqual(a, otherKey);
});

test("isBotUserAgent flags known and generic bots only", () => {
  assert.equal(isBotUserAgent("Mozilla/5.0 (compatible; Googlebot/2.1)"), true);
  assert.equal(isBotUserAgent("Mozilla/5.0 facebookexternalhit/1.1"), true);
  assert.equal(isBotUserAgent("SomeHeadlessClient/1.0"), true);
  assert.equal(isBotUserAgent(""), true);
  assert.equal(
    isBotUserAgent("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Safari/604.1"),
    false,
  );
  assert.equal(isBotUserAgent("Mozilla/5.0 (compatible; AhrefsBot/7.0; +http://ahrefs.com/robot/)"), true);
  assert.equal(isBotUserAgent("python-requests/2.32.3"), true);
  assert.equal(isBotUserAgent("curl/8.5.0"), true);
});

const CHROME_UA =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36";
const chromeHeaders = {
  accept: "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
  "accept-language": "de-DE,de;q=0.9",
  "sec-fetch-dest": "document",
  "sec-fetch-mode": "navigate",
  "sec-fetch-site": "none",
  "sec-fetch-user": "?1",
  "upgrade-insecure-requests": "1",
  "sec-ch-ua": '"Chromium";v="141", "Google Chrome";v="141"',
};
const SAFARI_UA =
  "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15";
const safariHeaders = {
  accept: "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
  "accept-language": "de-DE",
  "sec-fetch-dest": "document",
  "sec-fetch-mode": "navigate",
  "sec-fetch-site": "none",
};
const FIREFOX_UA =
  "Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0";
const firefoxHeaders = {
  accept: "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
  "accept-language": "de,en;q=0.5",
  "sec-fetch-dest": "document",
  "sec-fetch-mode": "navigate",
  "sec-fetch-site": "none",
  "sec-fetch-user": "?1",
  "upgrade-insecure-requests": "1",
};

test("isBotRequest counts real browser navigations", () => {
  assert.equal(isBotRequest({ userAgent: CHROME_UA, headers: chromeHeaders, cf: { asOrganization: "Deutsche Telekom AG" } }), false);
  assert.equal(isBotRequest({ userAgent: SAFARI_UA, headers: safariHeaders, cf: { asOrganization: "Vodafone GmbH" } }), false);
  assert.equal(isBotRequest({ userAgent: FIREFOX_UA, headers: firefoxHeaders, cf: {} }), false);
  // Headers instances (what the worker actually passes) work too.
  assert.equal(isBotRequest({ userAgent: CHROME_UA, headers: new Headers(chromeHeaders), cf: {} }), false);
});

test("isBotRequest filters spoofed and non-browser clients", () => {
  // Chrome UA but a plain HTTP client header set (no language, no fetch metadata).
  assert.equal(
    isBotRequest({ userAgent: CHROME_UA, headers: { accept: "*/*" }, cf: {} }),
    true,
  );
  // Chrome UA + browser Accept, but no Accept-Language and no navigation signals.
  assert.equal(
    isBotRequest({
      userAgent: CHROME_UA,
      headers: { accept: "text/html,application/xhtml+xml" },
      cf: {},
    }),
    true,
  );
  // Real browser headers, but the request comes from a hosting network.
  assert.equal(
    isBotRequest({ userAgent: CHROME_UA, headers: chromeHeaders, cf: { asOrganization: "Hetzner Online GmbH" } }),
    true,
  );
  assert.equal(
    isBotRequest({ userAgent: CHROME_UA, headers: chromeHeaders, cf: { asOrganization: "DigitalOcean, LLC" } }),
    true,
  );
  // Cloudflare signals, when present, win.
  assert.equal(
    isBotRequest({ userAgent: CHROME_UA, headers: chromeHeaders, cf: { botManagement: { verifiedBot: true } } }),
    true,
  );
  assert.equal(
    isBotRequest({ userAgent: CHROME_UA, headers: chromeHeaders, cf: { botManagement: { score: 10 } } }),
    true,
  );
  assert.equal(
    isBotRequest({ userAgent: CHROME_UA, headers: chromeHeaders, cf: { botManagement: { score: 85 } } }),
    false,
  );
  // A fetch/XHR-shaped request for HTML is not a page visit.
  assert.equal(
    isBotRequest({
      userAgent: CHROME_UA,
      headers: { ...chromeHeaders, "sec-fetch-mode": "cors", "sec-fetch-dest": "empty" },
      cf: {},
    }),
    true,
  );
  // Known crawlers stay out even with perfect browser headers.
  assert.equal(
    isBotRequest({
      userAgent: "Mozilla/5.0 (compatible; SemrushBot/7~bl; +http://www.semrush.com/bot.html)",
      headers: chromeHeaders,
      cf: {},
    }),
    true,
  );
});
