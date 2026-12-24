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


// Approved query-synonym expansion (entry-level recall): base animal terms
// also match the narrower title names for the same animal, in both
// languages. The expansion is one-way and never crosses dog <-> cat.
assert.equal(search.matches("Hund", ["Dackel"]), true);
assert.equal(search.matches("Hund", ["Welpe mit Kürbiswagen"]), true);
assert.equal(search.matches("Hund", ["Fröhlicher Welpe"]), true);
assert.equal(search.matches("Hunde", ["Dackel"]), true);
assert.equal(search.matches("Hunde", ["Fröhlicher Welpe"]), true);
assert.equal(search.matches("Katze", ["Kätzchen im Herbstlaub"]), true);
assert.equal(search.matches("Katze", ["Herbstkätzchen auf einem Kürbis"]), true);
assert.equal(search.matches("Katzen", ["Fröhliches Kätzchen"]), true);
assert.equal(search.matches("dog", ["Dachshund"]), true);
assert.equal(search.matches("dog", ["Happy puppy"]), true);
assert.equal(search.matches("dogs", ["Dachshund"]), true);
assert.equal(search.matches("cat", ["Happy kitten"]), true);
assert.equal(search.matches("cats", ["Kitten on the farm"]), true);
// No cross-group matches and no reverse expansion.
assert.equal(search.matches("Hund", ["Kätzchen im Herbstlaub"]), false);
assert.equal(search.matches("Katze", ["Dackel"]), false);
assert.equal(search.matches("dog", ["Happy kitten"]), false);
assert.equal(search.matches("cat", ["Dachshund"]), false);
assert.equal(search.matches("Dackel", ["Fröhlicher Hund"]), false);
assert.equal(search.matches("Kätzchen", ["Fröhliche Katze"]), false);
assert.equal(search.matches("Hund", ["Kaninchen"]), false);

console.log("Search helper #513: PASS");
