import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const source = readFileSync(new URL("../js/popular-topics.js", import.meta.url), "utf8");
const context = vm.createContext({ globalThis: {} });
context.globalThis = context;
vm.runInContext(source, context);
const api = context.AusmalPopularTopics;
assert.ok(api, "popular topics helper must register globally");

const topics = [
  { id: "weihnachten", label: "Weihnachten" },
  { id: "winter", label: "Winter" },
  { id: "ausschneiden", label: "Ausschneiden" },
  { id: "menschen", label: "Menschen" },
  { id: "halloween", label: "Halloween" },
  { id: "fasching", label: "Fasching" },
];
const counts = new Map([
  ["weihnachten", 118], ["winter", 65], ["ausschneiden", 10],
  ["menschen", 27], ["halloween", 83], ["fasching", 0],
]);

// Aggregation: a page's prints land on every topic of that page; pages
// without window prints or unknown ids contribute nothing.
const topicsByPage = new Map([
  ["p1", ["weihnachten"]],
  ["p2", ["weihnachten", "winter"]],
  ["p3", ["ausschneiden"]],
]);
const prints = api.aggregateTopicPrints([
  { page_id: "p1", window_prints: 5 },
  { page_id: "p2", window_prints: 3 },
  { page_id: "p3", window_prints: 7 },
  { page_id: "p4", window_prints: 0 },
  { page_id: "unknown", window_prints: 9 },
], topicsByPage);
assert.equal(JSON.stringify([...prints.entries()].sort()), JSON.stringify([
  ["ausschneiden", 7], ["weihnachten", 8], ["winter", 3],
]));
assert.equal(api.aggregateTopicPrints(null, topicsByPage).size, 0);
assert.equal(api.aggregateTopicPrints([], null).size, 0);

// Ranking with real prints: demand wins over catalogue size, zero-page
// topics never appear, and the result is capped by the limit.
const ranked = api.rankPopularTopics(topics, counts, prints, 3);
assert.equal(JSON.stringify(ranked.map((topic) => topic.id)), JSON.stringify(["weihnachten", "ausschneiden", "winter"]));

// Ranking fills short strips by page count after printed topics.
const sparse = api.rankPopularTopics(topics, counts, new Map([["menschen", 2]]), 3);
assert.equal(JSON.stringify(sparse.map((topic) => topic.id)), JSON.stringify(["menschen", "weihnachten", "halloween"]));

// Fallback without stats: pure page-count order, zero-page topic excluded.
const fallback = api.rankPopularTopics(topics, counts, null);
assert.equal(JSON.stringify(fallback.map((topic) => topic.id)), JSON.stringify([
  "weihnachten", "halloween", "winter", "menschen", "ausschneiden",
]));
assert.equal(api.rankPopularTopics(topics, counts, prints).length, 5);

console.log("popular-topics: all assertions passed");
