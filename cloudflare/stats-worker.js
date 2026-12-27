const DEFAULT_ORIGIN = "https://coloring.rozkalns.net";
// Fixed public hostnames; do not accept a different hostname merely because
// another allowed site supplied it as its Origin header.
const STATS_WRITE_ORIGINS = new Set([
  DEFAULT_ORIGIN,
  "https://ausmalwiese.de",
  "https://www.ausmalwiese.de",
]);
const PAGE_ID_RE = /^[a-z0-9][a-z0-9_-]{0,79}$/i;
const VISITOR_ID_RE = /^[a-z0-9][a-z0-9._:-]{5,127}$/i;
const V2_ERASURE_RE = /^v2-[0-9a-f]{64}$/;
const ANALYTICS_API = "https://api.cloudflare.com/client/v4/graphql";
const ANALYTICS_RANGE_DAYS = new Set([7, 30]);
const CAMPAIGN_IDS = new Set(["dortmund-01"]);
const INSTAGRAM_CAMPAIGN_IDS = new Set(["instagram-profile", "instagram-story", "instagram-reel",
  "instagram-profile-de", "instagram-profile-en", "instagram-story-de", "instagram-story-en",
  "instagram-reel-de", "instagram-reel-en"]);
const CAMPAIGN_STAGES = new Set(["landing", "catalog"]);
const CAMPAIGN_EVENTS = new Set(["landing", "catalog", "detail", "print"]);
// One shared QR URL for all printed sheets. No page/user identifiers or open redirects.
const PRINT_QR_HOST = "ausmalwiese.de";
const PRINT_QR_DESTINATION = "https://ausmalwiese.de/";
const PRINT_QR_DESTINATION_EN = "https://ausmalwiese.de/en/";
// Instagram bio links: same server-side counting pattern as the print QR.
// The language is fixed by the path, never by a request parameter.
const INSTAGRAM_DESTINATION = "https://ausmalwiese.de/?utm_source=instagram&utm_medium=social&utm_campaign=profile-de";
const INSTAGRAM_DESTINATION_EN = "https://ausmalwiese.de/en/?utm_source=instagram&utm_medium=social&utm_campaign=profile-en";

function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "content-type": "application/json; charset=utf-8",
      "cache-control": "no-store",
      "x-content-type-options": "nosniff",
    },
  });
}
function printQrRedirect(destination = PRINT_QR_DESTINATION) {
  return new Response(null, {
    status: 302,
    headers: {
      "location": destination,
      "cache-control": "no-store, max-age=0",
      "referrer-policy": "no-referrer",
      "x-robots-tag": "noindex, nofollow",
      "x-content-type-options": "nosniff",
    },
  });
}

function qrPrefetchOrVerifiedBot(request) {
  const purpose = [request.headers.get("purpose"), request.headers.get("sec-purpose"),
    request.headers.get("x-moz")].filter(Boolean).join(" ");
  return /\bprefetch\b/i.test(purpose) || request.cf?.botManagement?.verifiedBot === true;
}

async function printQrVisit(env, request, destination, lang) {
  // Let a person reach home even if analytics is temporarily unavailable.
  if (!qrPrefetchOrVerifiedBot(request)) {
    try {
      await env.DB.prepare(
        `INSERT INTO daily_print_qr_scans (day, scan_count)
         VALUES (date('now'), 1)
         ON CONFLICT(day) DO UPDATE SET scan_count=scan_count+1`
      ).run();
    } catch {
      // Count unavailable; don't block the QR link or leak database details.
    }
    // Additive per-language split; the shared table above stays the total.
    // A missing by-lang table (migration not applied yet) must not break
    // the shared count or the redirect.
    try {
      await env.DB.prepare(
        `INSERT INTO daily_print_qr_scans_by_lang (day, lang, scan_count)
         VALUES (date('now'), ?, 1)
         ON CONFLICT(day, lang) DO UPDATE SET scan_count=scan_count+1`
      ).bind(lang).run();
    } catch {
      // By-lang split unavailable yet; shared total above still counted.
    }
  }
  return printQrRedirect(destination);
}

async function instagramVisit(env, request, campaign, destination) {
  // Counted server-side at the redirect, like the print QR: no browser JS,
  // no consent banner and no UTM survival through the Instagram app needed.
  if (!qrPrefetchOrVerifiedBot(request)) {
    try {
      const statement = campaignEventStatement(env, campaign, "landing");
      if (statement) await statement.run();
    } catch {
      // Count unavailable; don't block the visitor or leak database details.
    }
  }
  return printQrRedirect(destination);
}

const LEGACY_PERSONALIZED_RETIRED_ERROR = "legacy_personalized_api_retired";
function legacyPersonalizedRetired() {
  return json({error:LEGACY_PERSONALIZED_RETIRED_ERROR},410);
}

function validPageId(value) { return typeof value === "string" && PAGE_ID_RE.test(value); }
function validVisitorId(value) { return typeof value === "string" && VISITOR_ID_RE.test(value); }
function validErasureProof(value) { return typeof value === "string" && V2_ERASURE_RE.test(value); }
function validCampaign(value) {
  return typeof value === "string" && (CAMPAIGN_IDS.has(value) || INSTAGRAM_CAMPAIGN_IDS.has(value));
}

async function sha256(value) {
  const bytes = new TextEncoder().encode(value);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(digest)].map((byte)=>byte.toString(16).padStart(2,"0")).join("");
}
async function parseBody(request) {
  const body = await request.json().catch(()=>null);
  if (!body || !validPageId(body.page_id)) return null;
  return body;
}
function allowedWriteOrigin(request, env) {
  // Check the actual request target as well as the browser-supplied Origin:
  // the three public hosts share one Worker but are not same-origin with each other.
  const targetOrigin = new URL(request.url).origin;
  if (!STATS_WRITE_ORIGINS.has(targetOrigin)) return false;
  const origin = request.headers.get("origin");
  const fetchSite = request.headers.get("sec-fetch-site");
  if (origin && origin !== targetOrigin) return false;
  return !fetchSite || fetchSite === "same-origin" || fetchSite === "none";
}
async function rateLimit(env, visitorId, action) {
  if (!env.RATE_LIMITER || !visitorId) return true;
  const {success} = await env.RATE_LIMITER.limit({key:`${action}:${visitorId}`});
  return success;
}
function campaignEventStatement(env, campaign, event, pageId = "") {
  if (!validCampaign(campaign) || !CAMPAIGN_EVENTS.has(event)) return null;
  // Instagram is landing attribution only; it cannot increment details or prints.
  if (INSTAGRAM_CAMPAIGN_IDS.has(campaign) && event !== "landing") return null;
  const pageEvent = event === "detail" || event === "print";
  if (pageEvent ? !validPageId(pageId) : pageId !== "") return null;
  return env.DB.prepare(
    `INSERT INTO daily_campaign_events (campaign, event, page_id, day, event_count)
     VALUES (?, ?, ?, date('now'), 1)
     ON CONFLICT(campaign, event, page_id, day)
     DO UPDATE SET event_count=event_count+1`
  ).bind(campaign,event,pageId);
}
async function rankings(env, request) {
  const url = new URL(request.url);
  const limit = Math.min(20, Math.max(1, Number(url.searchParams.get("limit")) || 6));
  const popular = await env.DB.prepare(
    `SELECT p.page_id,p.print_count,p.like_count+COALESCE(a.like_count,0) AS like_count
     FROM page_stats p
     LEFT JOIN archived_like_totals a ON a.page_id=p.page_id
     WHERE p.print_count>0
     ORDER BY p.print_count DESC,like_count DESC,p.page_id ASC
     LIMIT ?`
  ).bind(limit).all();
  const trending = await env.DB.prepare(
    `SELECT d.page_id,
            SUM(d.print_count) AS recent_prints,
            COALESCE(p.print_count, 0) AS print_count,
            COALESCE(p.like_count,0)+COALESCE(a.like_count,0) AS like_count
     FROM daily_prints d
     LEFT JOIN page_stats p ON p.page_id=d.page_id
     LEFT JOIN archived_like_totals a ON a.page_id=d.page_id
     WHERE d.day >= date('now', '-6 days')
     GROUP BY d.page_id
     HAVING recent_prints > 0
     ORDER BY recent_prints DESC, print_count DESC, d.page_id ASC
     LIMIT ?`
  ).bind(limit).all();
  return json({popular:popular.results||[],trending:trending.results||[],window_days:7});
}
async function overviewStats(env, request) {
  // Optional additive window: ?days=7|30 adds per-page window_prints summed
  // from daily_prints over exactly that many UTC days (today included).
  // Without a valid days parameter the response is unchanged.
  const requestedWindow = Number(new URL(request.url).searchParams.get("days"));
  const windowDays = ANALYTICS_RANGE_DAYS.has(requestedWindow) ? requestedWindow : 0;
  const totals = await env.DB.prepare(
    `SELECT COALESCE(SUM(p.print_count),0) AS print_count,
            COALESCE(SUM(p.like_count+COALESCE(a.like_count,0)),0) AS like_count,
            COUNT(*) AS tracked_pages
     FROM page_stats p
     LEFT JOIN archived_like_totals a ON a.page_id=p.page_id`
  ).first();
  const engagement = await env.DB.prepare(
    `SELECT p.page_id,
            p.print_count,
            p.like_count+COALESCE(a.like_count,0) AS like_count,
            COALESCE(r.recent_prints, 0) AS recent_prints
     FROM page_stats p
     LEFT JOIN archived_like_totals a ON a.page_id=p.page_id
     LEFT JOIN (
       SELECT page_id, SUM(print_count) AS recent_prints
       FROM daily_prints
       WHERE day >= date('now', '-6 days')
       GROUP BY page_id
     ) r ON r.page_id = p.page_id`
  ).all();
  const views = await env.DB.prepare(
    `SELECT page_id,
            SUM(view_count) AS view_count,
            SUM(CASE WHEN day >= date('now', '-6 days') THEN view_count ELSE 0 END) AS recent_views
     FROM daily_views
     GROUP BY page_id`
  ).all();
  const pageMap = new Map();
  for (const row of engagement.results || []) {
    pageMap.set(String(row.page_id), {
      page_id: String(row.page_id),
      print_count: Number(row.print_count || 0),
      like_count: Number(row.like_count || 0),
      recent_prints: Number(row.recent_prints || 0),
      view_count: 0,
      recent_views: 0,
    });
  }
  if (windowDays) {
    const windowPrints = await env.DB.prepare(
      `SELECT page_id, SUM(print_count) AS window_prints
       FROM daily_prints
       WHERE day >= date('now', ?)
       GROUP BY page_id`
    ).bind("-" + String(windowDays - 1) + " days").all();
    const byPage = new Map((windowPrints.results || []).map((row) => [String(row.page_id), Number(row.window_prints || 0)]));
    for (const page of pageMap.values()) page.window_prints = byPage.get(page.page_id) || 0;
  }
  for (const row of views.results || []) {
    const pageId = String(row.page_id);
    const current = pageMap.get(pageId) || {
      page_id: pageId,
      print_count: 0,
      like_count: 0,
      recent_prints: 0,
      view_count: 0,
      recent_views: 0,
    };
    current.view_count = Number(row.view_count || 0);
    current.recent_views = Number(row.recent_views || 0);
    pageMap.set(pageId, current);
  }

  const qrTotals = await env.DB.prepare(
    `SELECT COALESCE(SUM(scan_count), 0) AS qr_scan_count,
            COALESCE(SUM(CASE WHEN day >= date('now', '-6 days')
                         THEN scan_count ELSE 0 END), 0) AS recent_qr_scans,
            COALESCE(SUM(CASE WHEN day >= date('now', '-29 days')
                         THEN scan_count ELSE 0 END), 0) AS qr_scans_30d
     FROM daily_print_qr_scans`
  ).first();
  const prints30 = await env.DB.prepare(
    `SELECT COALESCE(SUM(print_count), 0) AS prints_30d
     FROM daily_prints
     WHERE day >= date('now', '-29 days')`
  ).first();
  // Per-language QR split exists only after the additive by-lang migration;
  // before that the fields are omitted instead of failing the overview.
  let qrByLang = null;
  try {
    const rows = await env.DB.prepare(
      `SELECT lang,
              COALESCE(SUM(scan_count), 0) AS scan_count,
              COALESCE(SUM(CASE WHEN day >= date('now', '-6 days')
                           THEN scan_count ELSE 0 END), 0) AS recent_scans,
              COALESCE(SUM(CASE WHEN day >= date('now', '-29 days')
                           THEN scan_count ELSE 0 END), 0) AS month_scans
       FROM daily_print_qr_scans_by_lang
       GROUP BY lang`
    ).all();
    qrByLang = {de: {total: 0, recent: 0, month: 0}, en: {total: 0, recent: 0, month: 0}};
    for (const row of rows.results || []) {
      if (row.lang === "de" || row.lang === "en") {
        qrByLang[row.lang] = {total: Number(row.scan_count || 0), recent: Number(row.recent_scans || 0), month: Number(row.month_scans || 0)};
      }
    }
  } catch {
    qrByLang = null;
  }
  const pages = [...pageMap.values()].sort((a, b) =>
    b.view_count - a.view_count
    || b.print_count - a.print_count
    || a.page_id.localeCompare(b.page_id)
  );
  return json({
    totals: {
      print_count: Number(totals?.print_count || 0),
      like_count: Number(totals?.like_count || 0),
      tracked_pages: pages.length,
      qr_scan_count: Number(qrTotals?.qr_scan_count || 0),
      recent_qr_scans: Number(qrTotals?.recent_qr_scans || 0),
      qr_scan_count_30d: Number(qrTotals?.qr_scans_30d || 0),
      print_count_30d: Number(prints30?.prints_30d || 0),
      ...(qrByLang ? {
        qr_scan_count_de: qrByLang.de.total,
        qr_scan_count_en: qrByLang.en.total,
        recent_qr_scans_de: qrByLang.de.recent,
        recent_qr_scans_en: qrByLang.en.recent,
        qr_scan_count_30d_de: qrByLang.de.month,
        qr_scan_count_30d_en: qrByLang.en.month,
      } : {}),
      recent_prints: pages.reduce((sum, row) => sum + row.recent_prints, 0),
      view_count: pages.reduce((sum, row) => sum + row.view_count, 0),
      recent_views: pages.reduce((sum, row) => sum + row.recent_views, 0),
    },
    pages,
    window_days: 7,
    ...(windowDays ? { print_window_days: windowDays } : {}),
  });
}

async function campaignStats(env, request) {
  const url = new URL(request.url);
  const requestedDays = Number(url.searchParams.get("days")) || 30;
  const days = ANALYTICS_RANGE_DAYS.has(requestedDays) ? requestedDays : 30;
  const modifier = "-" + String(days - 1) + " days";
  const rows = await env.DB.prepare(
    `SELECT campaign,
            SUM(CASE WHEN event = 'landing' THEN event_count ELSE 0 END) AS landing_count,
            SUM(CASE WHEN event = 'catalog' THEN event_count ELSE 0 END) AS catalog_count,
            SUM(CASE WHEN event = 'detail' THEN event_count ELSE 0 END) AS detail_count,
            SUM(CASE WHEN event = 'print' THEN event_count ELSE 0 END) AS print_count
     FROM daily_campaign_events
     WHERE day >= date('now', ?)
     GROUP BY campaign
     ORDER BY campaign ASC`
  ).bind(modifier).all();
  return json({
    range_days:days,
    campaigns:(rows.results || []).map((row)=>({
      campaign:String(row.campaign),
      landing_count:Number(row.landing_count || 0),
      catalog_count:Number(row.catalog_count || 0),
      detail_count:Number(row.detail_count || 0),
      print_count:Number(row.print_count || 0),
    })),
    counting_basis:"aggregate-event-counts-not-unique-kitas",
    instagram_attribution_version:1,
  });
}

function crawlerName(userAgent) {
  const ua = String(userAgent || "").toLowerCase();
  const known = [
    ["googlebot", "Googlebot"],
    ["bingbot", "Bingbot"],
    ["duckduckbot", "DuckDuckBot"],
    ["yandexbot", "YandexBot"],
    ["baiduspider", "Baiduspider"],
    ["applebot", "Applebot"],
    ["oai-searchbot", "OAI-SearchBot"],
    ["gptbot", "GPTBot"],
    ["chatgpt-user", "ChatGPT-User"],
    ["claude-searchbot", "Claude-SearchBot"],
    ["claudebot", "ClaudeBot"],
    ["perplexitybot", "PerplexityBot"],
    ["bytespider", "Bytespider"],
    ["facebookexternalhit", "Facebook crawler"],
  ];
  for (const [needle, label] of known) {
    if (ua.includes(needle)) return label;
  }
  if (ua.includes("crawler")) return "Other crawler";
  if (ua.includes("spider")) return "Other spider";
  if (ua.includes("bot")) return "Other bot";
  return "Other automated client";
}

async function queryCloudflareAnalytics(env, query, variables) {
  if (!env.CF_ANALYTICS_API_TOKEN || !env.CF_ZONE_TAG) {
    return {error:"analytics_not_configured",status:503};
  }
  const response = await fetch(ANALYTICS_API, {
    method: "POST",
    headers: {
      authorization: "Bearer " + env.CF_ANALYTICS_API_TOKEN,
      "content-type": "application/json",
    },
    body: JSON.stringify({query, variables}),
  });
  if (!response.ok) return {error:"analytics_upstream_failed",status:502};
  const body = await response.json().catch(()=>null);
  if (!body || (Array.isArray(body.errors) && body.errors.length)) {
    return {error:"analytics_query_failed",status:502};
  }
  return {data:body.data,status:200};
}

async function recordVisitor(env, request) {
  if (!allowedWriteOrigin(request,env)) return json({error:"forbidden"},403);
  const body = await request.json().catch(()=>({}));
  const purpose = [request.headers.get("purpose"), request.headers.get("sec-purpose"),
    request.headers.get("x-moz")].filter(Boolean).join(" ");
  const instagramEligible = !INSTAGRAM_CAMPAIGN_IDS.has(body.campaign)
    || (!/\b(prefetch|prerender)\b/i.test(purpose)
      && request.cf?.botManagement?.verifiedBot !== true);
  if (instagramEligible && validCampaign(body.campaign) && CAMPAIGN_STAGES.has(body.stage)) {
    const campaign = campaignEventStatement(env,body.campaign,body.stage);
    if (campaign) {
      const result = await campaign.run();
      if (result?.success !== true) return json({error:"campaign_unconfirmed"},503);
    }
  }
  return json({ok:true},201);
}

async function trafficStats(env, request) {
  const url = new URL(request.url);
  const requestedDays = Number(url.searchParams.get("days")) || 7;
  const days = ANALYTICS_RANGE_DAYS.has(requestedDays) ? requestedDays : 7;
  // Traffic dashboard scope is the apex Ausmalwiese host only. Never fall back
  // to the legacy coloring.rozkalns.net binding or unverified zone-wide data.
  const host = "ausmalwiese.de";
  const end = new Date();
  const start = new Date(end.getTime() - days * 86400000);
  const commonFilter = {
    datetime_geq: start.toISOString(),
    datetime_lt: end.toISOString(),
    requestSource: "eyeball",
    clientRequestHTTPHost: host,
  };

  const visitsQuery = [
    "query AdminVisits($zoneTag: string, $filter: filter) {",
    " viewer { zones(filter: { zoneTag: $zoneTag }) {",
    "  visits: httpRequestsAdaptiveGroups(limit: 1000, orderBy: [datetimeHour_ASC], filter: $filter) {",
    "   sum { visits }",
    "   count",
    "   avg { sampleInterval }",
    "   dimensions { datetimeHour }",
    "  }",
    " } } }",
  ].join("\n");
  const visitsResult = await queryCloudflareAnalytics(env, visitsQuery, {
    zoneTag: env.CF_ZONE_TAG,
    filter: commonFilter,
  });
  if (visitsResult.error) return json({error:visitsResult.error},visitsResult.status);
  // Empty zone selection is a configuration error, not zero traffic.
  if (visitsResult.data?.viewer?.zones?.length !== 1) {
    return json({error:"analytics_zone_unavailable"},503);
  }

  // Daily IP-derived HMAC uniqueness was retired by the #182 privacy decision.
  // Keep the response fields temporarily for the internal dashboard compatibility window.
  const uniqueVisitors = null;
  const uniqueVisitorsDate = null;
  const uniqueVisitorsStatus = "removed";

  const crawlerQuery = [
    "query AdminCrawlers($zoneTag: string, $filter: filter) {",
    " viewer { zones(filter: { zoneTag: $zoneTag }) {",
    "  crawlers: httpRequestsAdaptiveGroups(limit: 500, orderBy: [count_DESC], filter: $filter) {",
    "   count",
    "   avg { sampleInterval }",
    "   dimensions { clientRequestPath userAgent }",
    "  }",
    " } } }",
  ].join("\n");
  const crawlerFilter = {
    ...commonFilter,
    edgeResponseStatus_geq: 200,
    edgeResponseStatus_lt: 400,
    OR: [
      {userAgent_like:"%bot%"},
      {userAgent_like:"%crawler%"},
      {userAgent_like:"%spider%"},
      {userAgent_like:"%slurp%"},
      {userAgent_like:"%ChatGPT-User%"},
      {userAgent_like:"%facebookexternalhit%"},
    ],
  };
  const crawlerResult = await queryCloudflareAnalytics(env, crawlerQuery, {
    zoneTag: env.CF_ZONE_TAG,
    filter: crawlerFilter,
  });
  if (crawlerResult.error) return json({error:crawlerResult.error},crawlerResult.status);

  if (crawlerResult.data?.viewer?.zones?.length !== 1) {
    return json({error:"analytics_zone_unavailable"},503);
  }
  const visitsRows = visitsResult.data.viewer.zones[0].visits || [];
  const crawlerRows = crawlerResult.data.viewer.zones[0].crawlers || [];
  const visits = visitsRows.reduce((sum, row) => sum + Number(row.sum?.visits || 0), 0);
  const httpRequests = visitsRows.reduce((sum, row) => sum + Number(row.count || 0), 0);
  let sampled = visitsRows.some((row) => Number(row.avg?.sampleInterval || 1) > 1);

  const crawlerMap = new Map();
  for (const row of crawlerRows) {
    sampled ||= Number(row.avg?.sampleInterval || 1) > 1;
    const name = crawlerName(row?.dimensions?.userAgent);
    const path = String(row?.dimensions?.clientRequestPath || "/");
    const count = Number(row?.count || 0);
    if (!crawlerMap.has(name)) crawlerMap.set(name,{name,requests:0,paths:new Map()});
    const crawler = crawlerMap.get(name);
    crawler.requests += count;
    crawler.paths.set(path,(crawler.paths.get(path)||0)+count);
  }
  const crawlers = [...crawlerMap.values()].map((crawler)=>({
    name:crawler.name,
    requests:crawler.requests,
    paths:[...crawler.paths.entries()]
      .map(([path,requests])=>({path,requests}))
      .sort((a,b)=>b.requests-a.requests||a.path.localeCompare(b.path))
      .slice(0,5),
  })).sort((a,b)=>b.requests-a.requests||a.name.localeCompare(b.name));

  return json({
    range_days:days,
    analytics_host:host,
    cloudflare_traffic_version:1,
    http_requests:httpRequests,
    http_requests_basis:"cloudflare-http-eyeball-requests",
    unique_visitors:uniqueVisitors,
    unique_visitors_date:uniqueVisitorsDate,
    unique_visitors_status:uniqueVisitorsStatus,
    unique_visitors_basis:"removed-no-persistent-visitor-metric",
    visits,
    crawler_requests:crawlers.reduce((sum,crawler)=>sum+crawler.requests,0),
    crawlers,
    sampled,
    crawler_classification:"user-agent heuristic",
  });
}

async function recordView(env, request) {
  if (!allowedWriteOrigin(request,env)) return json({error:"forbidden"},403);
  const body = await parseBody(request);
  if (!body) return json({error:"invalid request"},400);
  const statements = [
    env.DB.prepare(
      `INSERT INTO daily_views (page_id, day, view_count)
       VALUES (?, date('now'), 1)
       ON CONFLICT(page_id, day) DO UPDATE SET view_count=view_count+1`
    ).bind(body.page_id),
  ];
  const campaign = campaignEventStatement(env,body.campaign,"detail",body.page_id);
  if (campaign) statements.push(campaign);
  await env.DB.batch(statements);
  return json({ok:true},201);
}

async function pageStats(env, request) {
  const url = new URL(request.url);
  const pageId = url.searchParams.get("page_id") || "";
  if (url.searchParams.has("visitor_id")) return legacyPersonalizedRetired();
  if (!validPageId(pageId)) return json({error:"invalid page_id"},400);
  const stats = await env.DB.prepare(
    "SELECT p.print_count,p.like_count+COALESCE(a.like_count,0) AS like_count FROM page_stats p LEFT JOIN archived_like_totals a ON a.page_id=p.page_id WHERE p.page_id=?"
  ).bind(pageId).first();
  return json({page_id:pageId,print_count:Number(stats?.print_count||0),
    like_count:Number(stats?.like_count||0),liked:false});
}
function strictWrite(request) {
  const target = new URL(request.url).origin;
  return STATS_WRITE_ORIGINS.has(target)
    && request.headers.get("origin") === target
    && request.headers.get("sec-fetch-site") === "same-origin"
    && request.headers.get("content-type")?.split(";")[0] === "application/json";
}

async function eraseLikes(env, request) {
  // Only a separately confirmed, user-invoked deletion request may carry a
  // high-entropy v2 browser credential. Never accept a leaked/weak legacy ID.
  if (!allowedWriteOrigin(request, env)
      || request.headers.get("origin") !== new URL(request.url).origin
      || request.headers.get("sec-fetch-site") !== "same-origin") {
    return json({error:"forbidden"},403);
  }
  if (request.headers.get("content-type")?.split(";")[0] !== "application/json")
    return json({error:"unsupported_media_type"},415);
  const length = Number(request.headers.get("content-length") || "0");
  if (!Number.isFinite(length) || length > 256) return json({error:"too_large"},413);
  const raw = await request.text();
  if (raw.length > 256) return json({error:"too_large"},413);
  let body;
  try { body = JSON.parse(raw); } catch { return json({error:"invalid_request"},400); }
  if (!body || Array.isArray(body) || typeof body !== "object"
      || Object.keys(body).length !== 1 || !validErasureProof(body.visitor_id)) {
    return json({error:"invalid_request"},400);
  }
  if (!env.RATE_LIMITER) return json({error:"erasure_unavailable"},503);
  if (!(await rateLimit(env,body.visitor_id,"erase"))) return json({error:"rate_limited"},429);

  const hash = await sha256(body.visitor_id);
  // A successful response confirms this deletion against the current D1 table
  // only. An old credential reused by a stale client may create a new Like later.
  const result = await env.DB.prepare("DELETE FROM likes WHERE visitor_hash = ?").bind(hash).run();
  if (result?.success !== true) return json({error:"erasure_unconfirmed"},503);
  if (!result?.meta?.changes) return json({error:"no_matching_active_records"},404);
  return json({ok:true,matched:true});
}


// Legacy cookie model: creation, personal state reads and Like choices are retired.
// Keep only the existing cookie-scoped erasure path while legacy records may remain.
const LIKE_COOKIE_NAME = "__Secure-aw-like-v1";
const LIKE_COOKIE_RE = /^l1-[0-9a-f]{64}$/;
const LIKE_COOKIE_PATH = "/api/stats/like";
const RETIRED_COOKIE_PATHS = new Set([
  "/api/stats/like/session",
  "/api/stats/like/state",
  "/api/stats/like/consent",
  "/api/stats/like/choice",
]);
function readLikeCookie(request) {
  const matches = (request.headers.get("cookie") || "").split(";")
    .map(value=>value.trim())
    .filter(value=>value.startsWith(LIKE_COOKIE_NAME + "="));
  if (matches.length !== 1) return "";
  const token = matches[0].slice(LIKE_COOKIE_NAME.length + 1);
  return LIKE_COOKIE_RE.test(token) ? token : "";
}
function likeSetCookie(token, ttl = 0) {
  return LIKE_COOKIE_NAME + "=" + token + "; Path=" + LIKE_COOKIE_PATH
    + "; Max-Age=" + ttl + "; Secure; HttpOnly; SameSite=Lax";
}
function cookieJson(data, status = 200, setCookie = "") {
  const response = json(data, status);
  if (setCookie) response.headers.set("set-cookie", setCookie);
  return response;
}
async function cookieLikeSession(env, request) {
  const token = readLikeCookie(request);
  if (!token) return null;
  const hash = await sha256(token);
  const valid = await env.DB.prepare(
    "SELECT 1 AS valid FROM like_cookie_sessions WHERE cookie_hash=? AND expires_at>unixepoch()"
  ).bind(hash).first();
  return valid ? hash : null;
}
async function boundedLikeJson(request, allowedKeys) {
  const length = Number(request.headers.get("content-length") || "0");
  if (!Number.isFinite(length) || length > 256) return null;
  const raw = await request.text();
  if (raw.length > 256) return null;
  let body;
  try { body = JSON.parse(raw); } catch { return null; }
  if (!body || typeof body !== "object" || Array.isArray(body)
      || Object.keys(body).some(key=>!allowedKeys.includes(key))) return null;
  return body;
}
async function cookieLikeRoutes(env, request, path) {
  if (RETIRED_COOKIE_PATHS.has(path)) return legacyPersonalizedRetired();
  if (path !== "/api/stats/like/forget" || request.method !== "POST")
    return json({error:"not_found"},404);
  if (!strictWrite(request)) return json({error:"forbidden"},403);
  const hash = await cookieLikeSession(env,request);
  if (!hash) return json({error:"like_cookie_required"},403);
  const body = await boundedLikeJson(request,["confirm"]);
  if (!body || body.confirm !== true || Object.keys(body).length !== 1)
    return json({error:"invalid_request"},400);
  const batch = await env.DB.batch([
    env.DB.prepare("DELETE FROM likes WHERE visitor_hash=?").bind(hash),
    env.DB.prepare("DELETE FROM like_cookie_sessions WHERE cookie_hash=?").bind(hash),
  ]);
  if (batch.some(result=>result?.success !== true)
      || batch[1]?.meta?.changes !== 1)
    return json({error:"erasure_unconfirmed"},503);
  return cookieJson({ok:true,revoked:true},200,likeSetCookie("",0));
}

// Aggregate reactions (#256): no visitor credential, session or per-vote row.
async function aggregateLikeBody(request) {
  const declared = request.headers.get("content-length");
  if (declared !== null && (!/^\d+$/.test(declared) || Number(declared) > 256))
    return null;
  if (!request.body) return null;
  const reader = request.body.getReader();
  const decoder = new TextDecoder("utf-8", {fatal:true});
  let size = 0;
  let raw = "";
  try {
    while (true) {
      const {done,value} = await reader.read();
      if (done) break;
      size += value.byteLength;
      if (size > 256) {
        await reader.cancel();
        return null;
      }
      raw += decoder.decode(value, {stream:true});
    }
    raw += decoder.decode();
    const body = JSON.parse(raw);
    return body && typeof body === "object" && !Array.isArray(body)
      && Object.keys(body).length === 1 && validPageId(body.page_id) ? body : null;
  } catch {
    return null;
  } finally {
    reader.releaseLock();
  }
}

async function recordAggregateLike(env, request) {
  if (!strictWrite(request)) return json({error:"forbidden"},403);
  if (new URL(request.url).search) return json({error:"invalid_request"},400);
  const body = await aggregateLikeBody(request);
  if (!body) return json({error:"invalid_request"},400);
  const ip = request.headers.get("CF-Connecting-IP");
  if (!ip || !env.RATE_LIMITER) return json({error:"like_unavailable"},503);
  try {
    // Transient abuse control only. Never bind the IP or a cookie to D1.
    if (!(await rateLimit(env,ip,"aggregate-like")))
      return json({error:"rate_limited"},429);
    const result = await env.DB.batch([
      env.DB.prepare(
        "INSERT INTO page_stats(page_id,like_count,updated_at) VALUES (?,1,datetime('now')) ON CONFLICT(page_id) DO UPDATE SET like_count=like_count+1,updated_at=datetime('now')"
      ).bind(body.page_id),
      env.DB.prepare(
        "SELECT p.print_count,p.like_count+COALESCE(a.like_count,0) AS like_count FROM page_stats p LEFT JOIN archived_like_totals a ON a.page_id=p.page_id WHERE p.page_id=?"
      ).bind(body.page_id),
    ]);
    const stats = result?.[1]?.results?.[0];
    if (!Array.isArray(result) || result.length !== 2
        || result.some(row=>row?.success !== true)
        || result[0]?.meta?.changes !== 1
        || result[1]?.results?.length !== 1
        || !Number.isSafeInteger(stats?.like_count) || stats.like_count < 1
        || !Number.isSafeInteger(stats?.print_count) || stats.print_count < 0)
      return json({error:"like_unconfirmed"},503);
    return json({page_id:body.page_id,reacted:true,
      like_count:stats.like_count,print_count:stats.print_count},201);
  } catch {
    // The write may have committed. Do not retry or expose D1/request details.
    return json({error:"like_unconfirmed"},503);
  }
}

async function recordAggregatePrint(env, request) {
  if (!strictWrite(request)) return json({error:"forbidden"},403);
  const body = await boundedLikeJson(request,["page_id","campaign"]);
  if (!body || !validPageId(body.page_id)
      || (body.campaign !== undefined && !validCampaign(body.campaign)))
    return json({error:"invalid_request"},400);
  const ip = request.headers.get("CF-Connecting-IP");
  // IP is used transiently for abuse-limiting only: no persistent per-print ID.
  if (!ip || !env.RATE_LIMITER) return json({error:"print_unavailable"},503);
  if (!(await rateLimit(env,ip,"aggregate-print")))
    return json({error:"rate_limited"},429);
  const writes = [
    env.DB.prepare("INSERT INTO page_stats(page_id,print_count,updated_at) VALUES (?,1,datetime('now')) ON CONFLICT(page_id) DO UPDATE SET print_count=print_count+1,updated_at=datetime('now')").bind(body.page_id),
    env.DB.prepare("INSERT INTO daily_prints(page_id,day,print_count) VALUES (?,date('now'),1) ON CONFLICT(page_id,day) DO UPDATE SET print_count=print_count+1").bind(body.page_id),
  ];
  const campaign = campaignEventStatement(env,body.campaign,"print",body.page_id);
  if (campaign) writes.push(campaign);
  const result = await env.DB.batch(writes);
  if (result.some(item=>item?.success !== true)) return json({error:"print_unconfirmed"},503);
  return json({ok:true},201);
}


/* Source-only bounded expiry; this PR does NOT configure or activate a Cron.
 * D1.batch is transactional: archive page-level counts once, drop expired
 * per-browser votes (the existing DELETE trigger adjusts active count), then
 * remove expired pseudonymous sessions. Legacy votes have no session row.
 */
const EXPIRED_COOKIE_SELECTOR = "SELECT cookie_hash FROM like_cookie_sessions WHERE expires_at<=?1 ORDER BY expires_at,cookie_hash LIMIT 100";
const ARCHIVE_COOKIE_SQL = `
  INSERT INTO archived_like_totals(page_id,like_count)
  SELECT l.page_id, COUNT(*) FROM likes l
  WHERE l.visitor_hash IN (${EXPIRED_COOKIE_SELECTOR})
  GROUP BY l.page_id
  ON CONFLICT(page_id) DO UPDATE SET like_count=archived_like_totals.like_count+excluded.like_count
`;
const DELETE_EXPIRED_COOKIE_LIKES_SQL = `
  DELETE FROM likes WHERE visitor_hash IN (${EXPIRED_COOKIE_SELECTOR})
`;
const DELETE_EXPIRED_COOKIE_SESSIONS_SQL = `
  DELETE FROM like_cookie_sessions WHERE cookie_hash IN (${EXPIRED_COOKIE_SELECTOR})
`;
async function archiveExpiredCookieLikes(env) {
  // Freeze one UTC cutoff for the archive and both deletions.
  const cutoff = Math.floor(Date.now()/1000);
  const rows = await env.DB.batch([
    env.DB.prepare(ARCHIVE_COOKIE_SQL).bind(cutoff),
    env.DB.prepare(DELETE_EXPIRED_COOKIE_LIKES_SQL).bind(cutoff),
    env.DB.prepare(DELETE_EXPIRED_COOKIE_SESSIONS_SQL).bind(cutoff),
  ]);
  if (rows.length!==3 || rows.some(row=>row?.success!==true))
    throw new Error("expiry_archive_unconfirmed");
  return {expired_sessions:Number(rows[2]?.meta?.changes||0)};
}

export default {
  async scheduled(_controller, env, _ctx) {
    // Source handler only; this PR does not configure or activate a Cron trigger.
    return archiveExpiredCookieLikes(env);
  },
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;
    if ((path === "/q" || path === "/en/q") && url.hostname === PRINT_QR_HOST) {
      const isEn = path === "/en/q";
      const destination = isEn ? PRINT_QR_DESTINATION_EN : PRINT_QR_DESTINATION;
      if (request.method === "GET") return printQrVisit(env, request, destination, isEn ? "en" : "de");
      if (request.method === "HEAD") return printQrRedirect(destination);
      return new Response(null, {status:405, headers:{"allow":"GET, HEAD","cache-control":"no-store"}});
    }
    if ((path === "/ig" || path === "/en/ig") && url.hostname === PRINT_QR_HOST) {
      const isEn = path === "/en/ig";
      const destination = isEn ? INSTAGRAM_DESTINATION_EN : INSTAGRAM_DESTINATION;
      if (request.method === "GET") {
        return instagramVisit(env, request, isEn ? "instagram-profile-en" : "instagram-profile-de", destination);
      }
      if (request.method === "HEAD") return printQrRedirect(destination);
      return new Response(null, {status:405, headers:{"allow":"GET, HEAD","cache-control":"no-store"}});
    }
    if (request.method==="POST" && path==="/api/stats/like-aggregate") return recordAggregateLike(env,request);
    if (path.startsWith("/api/stats/like/")) return cookieLikeRoutes(env,request,path);
    if (request.method==="POST" && path==="/api/stats/print-aggregate") return recordAggregatePrint(env,request);
    if (request.method==="GET" && path==="/api/stats/rankings") return rankings(env,request);
    if (request.method==="GET" && path==="/api/stats/overview") return overviewStats(env,request);
    if (request.method==="GET" && path==="/api/stats/campaigns") return campaignStats(env,request);
    if (request.method==="GET" && path==="/api/stats/traffic") return trafficStats(env,request);
    if (request.method==="GET" && path==="/api/stats/page") return pageStats(env,request);
    if (request.method==="POST" && path==="/api/stats/visit") return recordVisitor(env,request);
    if (request.method==="POST" && path==="/api/stats/view") return recordView(env,request);
    if (request.method==="POST" && path==="/api/stats/erase-likes") return eraseLikes(env,request);
    // The aggregate frontend is deployed; stale personalized write routes are retired.
    if (request.method==="POST" && path==="/api/stats/print") return legacyPersonalizedRetired();
    if (request.method==="POST" && path==="/api/stats/like") return legacyPersonalizedRetired();
    return json({error:"not_found"},404);
  },
};
