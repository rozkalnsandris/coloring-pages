import test from "node:test";
import assert from "node:assert/strict";
import { periodKeys, hmacHex, isBotUserAgent } from "../functions/_unique-visitors.js";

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
});
