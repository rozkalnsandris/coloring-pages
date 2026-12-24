(() => {
  "use strict";

  function normalizeGerman(value) {
    return String(value ?? "")
      .trim()
      .toLocaleLowerCase("de")
      .normalize("NFC")
      .replaceAll("ä", "ae")
      .replaceAll("ö", "oe")
      .replaceAll("ü", "ue")
      .replaceAll("ß", "ss")
      .replace(/\s+/g, " ");
  }

  function tokens(value) {
    const normalized = normalizeGerman(value);
    return normalized ? normalized.split(" ") : [];
  }

  function topicTerms(topicIds, registry) {
    if (!Array.isArray(topicIds) || !Array.isArray(registry)) return [];
    const byId = new Map(registry.map((topic) => [topic?.id, topic]));
    const terms = [];
    for (const id of topicIds) {
      const topic = byId.get(id);
      if (!topic) continue;
      terms.push(topic.id, topic.label);
      // Search expands a topic only by terms that denote the topic as a
      // whole (search_terms). legacy_terms name individual members and are
      // reserved for legacy topic inference; using them here would match
      // every member of the topic for any single member query.
      if (Array.isArray(topic.search_terms)) terms.push(...topic.search_terms);
    }
    return terms.filter((value) => typeof value === "string" && value.trim());
  }

  // Approved entry-level recall for these animal terms only: a base-term
  // query also matches the narrower title names that denote the same animal
  // (a Dackel is a Hund, a Kätzchen is a Katze). Plurals expand to the
  // singular base plus the same narrower names. This is query expansion
  // only; it does not change topic expansion (whole-topic, above) and it
  // never crosses between the dog and cat groups.
  const QUERY_SYNONYMS = Object.freeze({
    hund: Object.freeze(["dackel", "welpe", "welpen"]),
    hunde: Object.freeze(["hund", "dackel", "welpe", "welpen"]),
    katze: Object.freeze(["kaetzchen"]),
    katzen: Object.freeze(["katze", "kaetzchen"]),
    dog: Object.freeze(["dachshund", "puppy"]),
    dogs: Object.freeze(["dog", "dachshund", "puppy"]),
    cat: Object.freeze(["kitten"]),
    cats: Object.freeze(["cat", "kitten"]),
  });

  function tokenMatches(token, haystack) {
    if (haystack.includes(token)) return true;
    const synonyms = QUERY_SYNONYMS[token];
    return Array.isArray(synonyms) &&
      synonyms.some((synonym) => haystack.includes(synonym));
  }

  function matches(query, fields) {
    const queryTokens = tokens(query);
    if (!queryTokens.length) return true;
    const values = Array.isArray(fields) ? fields : [fields];
    const haystack = normalizeGerman(values.filter((value) => value != null).join(" "));
    return queryTokens.every((token) => tokenMatches(token, haystack));
  }

  globalThis.AusmalSearch = Object.freeze({
    normalizeGerman,
    tokens,
    topicTerms,
    matches,
    querySynonyms: QUERY_SYNONYMS,
  });
})();
