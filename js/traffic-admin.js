(() => {
  // Cloudflare numbers on this page come only from the fixed read-only
  // /api/stats/traffic proxy (fail-closed on hostname proof). Unique visitor
  // numbers are separate: they come from our own server-side census at
  // /api/uniques (Andris decision 2026-12-29) and are loaded independently,
  // so a Cloudflare failure never hides or overwrites them.
  const els = {
    status: document.querySelector("[data-traffic-page-status]"),
    range: document.querySelector("[data-traffic-days]"),
    rangeLabel: document.querySelector("[data-traffic-range-label]"),
    refresh: document.querySelector("[data-traffic-refresh]"),
    unique: document.querySelector("[data-traffic-unique]"),
    uniqueWeek: document.querySelector("[data-traffic-unique-week]"),
    uniqueMonth: document.querySelector("[data-traffic-unique-month]"),
    uniqueAvailability: document.querySelector("[data-traffic-unique-availability]"),
    uniqueHistory: document.querySelector("[data-traffic-unique-history]"),
    uniqueHistoryEmpty: document.querySelector("[data-traffic-unique-history-empty]"),
    visits: document.querySelector("[data-stats-visits]"),
    requests: document.querySelector("[data-traffic-requests]"),
    visitsAvailability: document.querySelector("[data-traffic-visits-availability]"),
    requestsAvailability: document.querySelector("[data-traffic-requests-availability]"),
    crawlers: document.querySelector("[data-stats-crawler-requests]"),
    crawlerStatus: document.querySelector("[data-traffic-status]"),
    crawlerTable: document.querySelector("[data-stats-crawlers]"),
    crawlerEmpty: document.querySelector("[data-stats-crawlers-empty]"),
    note: document.querySelector("[data-traffic-visits-note]"),
  };
  const fmt = new Intl.NumberFormat("en-GB");
  let requestNumber = 0;
  const validCount = value => Number.isSafeInteger(value) && value >= 0;

  function renderCrawlerRow(crawler) {
    const tr = document.createElement("tr");
    const name = document.createElement("td");
    const count = document.createElement("td");
    const paths = document.createElement("td");
    name.textContent = typeof crawler.name === "string" ? crawler.name : "Other crawler";
    count.className = "stats-number";
    count.textContent = fmt.format(crawler.requests);
    paths.textContent = (Array.isArray(crawler.paths) ? crawler.paths : [])
      .filter(item => item && typeof item.path === "string" && validCount(item.requests))
      .map(item => item.path + " (" + fmt.format(item.requests) + ")")
      .join(" · ");
    tr.append(name, count, paths);
    return tr;
  }

  function resetTraffic(status, note) {
    // Unique visitor cards are owned by loadUniques() and must not be
    // overwritten here: Cloudflare state says nothing about the census.
    els.visits.textContent = "–";
    els.requests.textContent = "–";
    els.crawlers.textContent = "–";
    els.visitsAvailability.textContent = "Unavailable";
    els.requestsAvailability.textContent = "Unavailable";
    els.crawlerTable.replaceChildren();
    els.crawlerEmpty.hidden = false;
    els.crawlerStatus.textContent = "Data unavailable";
    els.note.textContent = note;
    els.status.textContent = status;
  }

  function render(data, days) {
    if (data?.range_days !== days || !validCount(data.visits)
        || !validCount(data.crawler_requests) || !Array.isArray(data.crawlers)
        || typeof data.sampled !== "boolean") {
      throw new Error("invalid Cloudflare traffic analytics response");
    }
    // A legacy Worker can return valid-looking zone or wrong-host metrics.
    // Fail closed for ALL Cloudflare traffic numbers without the exact-host
    // source marker. The unique visitor census is a separate own source and
    // is not affected by this gate.
    const hostProof = data.analytics_host === "ausmalwiese.de" && data.cloudflare_traffic_version === 1;
    if (!hostProof) {
      resetTraffic(
        "Cloudflare analytics hostname not verified.",
        "The active Worker's Cloudflare analytics hostname is not independently verified. No Cloudflare traffic numbers are displayed. Unique visitors are counted separately by our own server-side census."
      );
      return;
    }
    els.visits.textContent = fmt.format(data.visits);
    const requestsAvailable = validCount(data.http_requests);
    els.requests.textContent = requestsAvailable ? fmt.format(data.http_requests) : "N/A";
    els.crawlers.textContent = fmt.format(data.crawler_requests);
    els.visitsAvailability.textContent = data.sampled
      ? "Returned · sampled · host declared by Worker" : "Returned · host declared by Worker";
    els.requestsAvailability.textContent = requestsAvailable
      ? (data.sampled ? "Returned · sampled · host declared by Worker" : "Returned · host declared by Worker")
      : "Unavailable · missing provider field";
    els.rangeLabel.textContent = "Last " + days + " days";
    els.crawlerStatus.textContent = data.sampled
      ? "Cloudflare · sampled · User-Agent heuristic"
      : "Cloudflare · User-Agent heuristic";
    const validRows = data.crawlers.filter(row => row && validCount(row.requests));
    els.crawlerTable.replaceChildren(...validRows.map(renderCrawlerRow));
    els.crawlerEmpty.hidden = validRows.length !== 0;
    els.note.textContent =
      "Unique visitors come from our own server-side census (cards above), not from Cloudflare. " +
      "Cloudflare Website visits are not unique people; crawler request counts must not be subtracted from visits. " +
      (data.sampled ? "Provider sampling is active. " : "Provider data may be sampled. ") +
      (hostProof ? "Hostname: ausmalwiese.de (Worker-declared)."
        : "The active Worker's Cloudflare analytics hostname is not independently verified.");
    const clock = new Intl.DateTimeFormat("en-GB", {hour:"2-digit",minute:"2-digit"}).format(new Date());
    els.status.textContent = "Updated at " + clock + (data.sampled ? " · sampled analytics" : "");
  }

  function renderUniqueHistoryRow(row) {
    const tr = document.createElement("tr");
    const day = document.createElement("td");
    const count = document.createElement("td");
    day.textContent = row.period_key;
    count.className = "stats-number";
    count.textContent = fmt.format(row.unique);
    tr.append(day, count);
    return tr;
  }

  function renderUniques(data) {
    if (!data || typeof data !== "object"
        || !validCount(data.today?.unique) || typeof data.today?.period_key !== "string"
        || !validCount(data.week?.unique) || typeof data.week?.period_key !== "string"
        || !validCount(data.month?.unique) || typeof data.month?.period_key !== "string"
        || !Array.isArray(data.daily)) {
      throw new Error("invalid unique visitor census response");
    }
    els.unique.textContent = fmt.format(data.today.unique);
    if (els.uniqueWeek) els.uniqueWeek.textContent = fmt.format(data.week.unique);
    if (els.uniqueMonth) els.uniqueMonth.textContent = fmt.format(data.month.unique);
    if (els.uniqueAvailability) els.uniqueAvailability.textContent = "Returned · own server-side census";
    if (els.uniqueHistory) {
      const rows = data.daily.filter(row => row && typeof row.period_key === "string" && validCount(row.unique));
      els.uniqueHistory.replaceChildren(...rows.map(renderUniqueHistoryRow));
      if (els.uniqueHistoryEmpty) els.uniqueHistoryEmpty.hidden = rows.length !== 0;
    }
  }

  function resetUniques() {
    els.unique.textContent = "Unavailable";
    if (els.uniqueWeek) els.uniqueWeek.textContent = "Unavailable";
    if (els.uniqueMonth) els.uniqueMonth.textContent = "Unavailable";
    if (els.uniqueAvailability) els.uniqueAvailability.textContent = "Unavailable";
    if (els.uniqueHistory) els.uniqueHistory.replaceChildren();
    if (els.uniqueHistoryEmpty) els.uniqueHistoryEmpty.hidden = false;
  }

  async function loadUniques() {
    try {
      if (typeof fetch !== "function") throw new Error("fetch unavailable");
      const response = await fetch(`/api/uniques?ts=${Date.now()}`, {
        credentials: "same-origin",
        cache: "no-store",
        headers: { "Accept": "application/json" },
      });
      if (!response.ok) throw new Error("unique visitor census failed: " + response.status);
      renderUniques(await response.json());
    } catch (error) {
      resetUniques();
      console.error(error);
    }
  }

  async function load() {
    const token = ++requestNumber;
    const days = els.range.value === "30" ? 30 : 7;
    els.refresh.disabled = true;
    resetTraffic("Loading Cloudflare analytics …", "Awaiting Cloudflare analytics for the selected period. Unique visitors load separately from our own server-side census.");
    els.visitsAvailability.textContent = "Loading";
    els.requestsAvailability.textContent = "Loading";
    try {
      const data = await window.ColoringStats.getTraffic(days);
      if (token === requestNumber) render(data, days);
    } catch (error) {
      if (token === requestNumber) {
        resetTraffic(
          "Cloudflare traffic analytics unavailable.",
          "Cloudflare did not return a valid response for this period. No Cloudflare traffic counts are available. Unique visitors are counted separately by our own server-side census."
        );
        console.error(error);
      }
    } finally {
      if (token === requestNumber) els.refresh.disabled = false;
    }
  }

  els.range.addEventListener("change", load);
  els.refresh.addEventListener("click", load);
  els.refresh.addEventListener("click", loadUniques);
  loadUniques();
  if (typeof window.ColoringStats?.getTraffic === "function") load();
  else resetTraffic(
    "Cloudflare traffic analytics API unavailable.",
    "A Cloudflare-only source is required for visits and requests; no fallback Cloudflare counts are displayed. Unique visitors are counted separately by our own server-side census."
  );
})();
