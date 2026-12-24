"use strict";

const assert = require("node:assert/strict");
require("../js/search.js");

const search = globalThis.AusmalSearch;
assert.ok(search, "search helper must register globally");

assert.equal(search.normalizeGerman("Schäferhund"), "schaeferhund");
assert.equal(search.normalizeGerman("Schaeferhund"), "schaeferhund");
assert.equal(search.normalizeGerman("Fußball"), "fussball");
assert.equal(search.normalizeGerman("Gemüse"), "gemuese");

assert.equal(search.matches("Schäferhund", ["Deutscher Schaeferhund"]), true);
assert.equal(search.matches("Schaeferhund", ["Deutscher Schäferhund"]), true);
assert.equal(search.matches("bauernhof kuh", ["Kuh", "Bauernhof"]), true);
assert.equal(search.matches("bauernhof wal", ["Kuh", "Bauernhof"]), false);

const registry = [
  { id: "bauernhof", label: "Bauernhof", legacy_terms: ["traktor", "kuh", "ziege"], search_terms: ["bauernhof"] },
  { id: "gemuese", label: "Gemüse", legacy_terms: ["möhre", "moehre"] },
  { id: "haustiere", label: "Haustiere", legacy_terms: ["haustier", "haustiere", "hund", "katze", "kaninchen"], search_terms: ["haustier", "haustiere"] },
];
const farmTerms = search.topicTerms(["bauernhof"], registry);
assert.ok(farmTerms.includes("Bauernhof"));
// legacy_terms name individual members: they must not expand search,
// otherwise one member query matches the whole topic.
assert.ok(!farmTerms.includes("traktor"));
assert.equal(search.matches("Traktor", ["Kuh", ...farmTerms]), false);
assert.equal(search.matches("Traktor", ["Traktor", ...farmTerms]), true);
assert.equal(search.matches("Gemüse", search.topicTerms(["gemuese"], registry)), true);
assert.equal(search.matches("Gemuese", search.topicTerms(["gemuese"], registry)), true);
// Whole-topic search_terms expand to every member; member terms do not.
const petTerms = search.topicTerms(["haustiere"], registry);
assert.equal(search.matches("Hund", ["Kätzchen", ...petTerms]), false);
assert.equal(search.matches("Hund", ["Kaninchen", ...petTerms]), false);
assert.equal(search.matches("Hund", ["Fröhlicher Hund", ...petTerms]), true);
assert.equal(search.matches("Katze", ["Fröhlicher Hund", ...petTerms]), false);
assert.equal(search.matches("Haustiere", ["Kätzchen", ...petTerms]), true);
assert.equal(search.matches("Haustiere", ["Kaninchen", ...petTerms]), true);

console.log("Search helper #513: PASS");
