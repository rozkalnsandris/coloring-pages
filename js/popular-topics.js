(() => {
  "use strict";

  // Pure helpers for the homepage "Beliebte Themen" strip: aggregate the
  // stats overview's per-page window print counts onto catalogue topics and
  // rank topics by real demand. No DOM, no fetch — app.js owns both.
  const POPULAR_TOPIC_LIMIT = 8;

  // pages: overview.pages entries ({page_id, window_prints}); topicsByPage:
  // Map<string, string[]> of catalogue entry id -> its topic ids. A page's
  // prints count once toward every topic the page belongs to.
  function aggregateTopicPrints(pages, topicsByPage) {
    const prints = new Map();
    if (!Array.isArray(pages) || typeof topicsByPage?.get !== "function") return prints;
    for (const page of pages) {
      const count = Number(page?.window_prints) || 0;
      if (count <= 0) continue;
      const topicIds = topicsByPage.get(String(page?.page_id)) || [];
      for (const topicId of topicIds) {
        prints.set(topicId, (prints.get(topicId) || 0) + count);
      }
    }
    return prints;
  }

  // Rank registry topics that have at least one catalogue page. With real
  // print data, topics order by window prints (ties: more pages first);
  // remaining slots fill by page count so the strip is never short. Without
  // print data (stats unavailable) the ranking is purely by page count.
  function rankPopularTopics(topics, counts, prints, limit = POPULAR_TOPIC_LIMIT) {
    const byLabel = (a, b) => String(a.label).localeCompare(String(b.label), "de");
    const candidates = (Array.isArray(topics) ? topics : [])
      .filter((topic) => topic && typeof counts?.get === "function" && (counts.get(topic.id) || 0) > 0);
    const byCount = [...candidates].sort((a, b) =>
      (counts.get(b.id) - counts.get(a.id)) || byLabel(a, b));
    if (typeof prints?.get !== "function") return byCount.slice(0, limit);
    const printed = candidates
      .filter((topic) => (prints.get(topic.id) || 0) > 0)
      .sort((a, b) => (prints.get(b.id) - prints.get(a.id)) ||
        (counts.get(b.id) - counts.get(a.id)) || byLabel(a, b));
    const chosen = printed.slice(0, limit);
    const chosenIds = new Set(chosen.map((topic) => topic.id));
    for (const topic of byCount) {
      if (chosen.length >= limit) break;
      if (!chosenIds.has(topic.id)) {
        chosen.push(topic);
        chosenIds.add(topic.id);
      }
    }
    return chosen;
  }

  globalThis.AusmalPopularTopics = Object.freeze({
    POPULAR_TOPIC_LIMIT,
    aggregateTopicPrints,
    rankPopularTopics,
  });
})();
