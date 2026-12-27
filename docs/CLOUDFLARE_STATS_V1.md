# Cloudflare engagement stats v1

> **Historical model, not the current frontend target (2026-10-19):** descriptions below of reversible visitor-ID Likes, visitor HMACs and old deployment hosts document earlier source/design states. The current owner-selected target is [simple aggregate hearts without persistent visitor recognition](SIMPLE_PRIVACY_RULES_V1.md) ([#256](https://github.com/rozkalnsandris/coloring-pages/issues/256)). The backend source has changed, but the frontend and legacy-data transition are separate release gates. Do not treat this historical design text or GitHub CI as current Worker/D1/LIVE evidence.

> **Privacy transition:** daily visitor HMAC collection is retired from the new Worker/source schema. Removing the legacy LIVE `daily_visitors` table is a separate Cloudflare owner gate; source changes and CI do not apply that cleanup or deploy the Worker.

## Purpose
Keep Coloring Pages analytics off the Raspberry Pi while supporting:
- all-time print-click counts;
- one reversible like per browser/page;
- **Beliebte Malvorlagen** ranked by all-time `Drucken` clicks;
- **Trending** ranked by `Drucken` clicks from the current day plus the previous six UTC days.

A print count means **print intent** (the user pressed the print action), not proof that paper was physically printed.

## Runtime split
- Cloudflare Web Analytics remains the preferred aggregate source for page views/referrers/device data.
- One same-origin Cloudflare Worker owns `/api/stats/*`.
- One D1 database owns the small engagement state plus short-lived day-scoped visitor HMACs.
- The Raspberry Pi application remains static and does not host an analytics database or API.
- The browser creates a first-party random visitor ID only when the user first likes or prints. D1 stores only its SHA-256 hash for likes.
- Public page loads call the Stats Worker once; the Worker uses Cloudflare's request IP only transiently to derive an HMAC from UTC day + public hostname + IP. Raw IP addresses are never written to D1 or returned by the API.
- An optional Workers Rate Limiting binding uses the random engagement visitor ID rather than IP address.

## API
- `GET /api/stats/rankings?limit=6`
- `GET /api/stats/page?page_id=<id>&visitor_id=<optional>`
- `POST /api/stats/print` with `{"page_id":"...","visitor_id":"..."}`
- `POST /api/stats/like` with the same body; toggles the browser's like
- `POST /api/stats/visit` with an empty body; records one day-scoped host visitor HMAC

Write endpoints require same-origin browser traffic. D1 uniqueness on `(page_id, visitor_hash)` prevents a browser from storing multiple likes for one page.

## Ranking contract
- Popular: `page_stats.print_count DESC`.
- Trending: summed `daily_prints.print_count` over seven UTC calendar days.
- Likes are displayed as an independent signal and are not mixed into either ranking.
- The frontend maps returned page IDs against live `catalog.json`; unknown IDs are not rendered.

## Cloudflare owner gate
Repository source does **not** create or mutate Cloudflare resources. Activation requires separate explicit owner authorization:
1. create/bind one D1 database and apply `cloudflare/stats-schema.sql`;
2. deploy `cloudflare/stats-worker.js`;
3. bind the Worker to `/api/stats/*` on `coloring.rozkalns.net`;
4. set `PUBLIC_ORIGIN=https://coloring.rozkalns.net`;
5. set a separate random secret `VISITOR_HMAC_KEY` (at least 32 characters) for day-scoped visitor HMACs;
6. optionally bind a Worker Rate Limiter and use existing Cloudflare bot protections;
7. enable Cloudflare Web Analytics separately for aggregate views if it is not already enabled.

No RPi5 service, database, restart, package or host mutation is part of this design.

## Internal statistics dashboards

`/stats.html` is the read-only internal **engagement** dashboard. `/traffic.html` is the separate read-only **traffic and crawler analytics** dashboard linked from `/stats.html`. Both use the same design system as the public application and read only aggregate Stats V1 data.

- `GET /api/stats/overview` returns aggregate totals plus per-page print, like and anonymous page-view counters.
- `/stats.html` renders print actions, likes, Popular, Trending and the engagement catalog table.
- `/traffic.html` renders the Stats Worker’s latest available daily privacy-preserving unique-IP count, Cloudflare website visits (explicitly labelled as not unique people), total/seven-day page views, Most viewed, crawler activity and a page-view catalog table.
- Both dashboards read the public `catalog.json` to map page IDs to titles, thumbnails and categories.
- Neither dashboard returns visitor IDs, visitor hashes, raw `likes` rows, IP addresses or Cloudflare credentials.
- Both pages carry `noindex,nofollow,noarchive` and are intentionally absent from public navigation.
- `Drucken` remains print intent: a click on the A4 print action, not proof of a physical print.

The source pages contain no authentication secret. Before production exposure, protect both exact internal paths (`/stats.html` and `/traffic.html`) or an equivalently bounded pattern with Cloudflare Access. That Access setting is a separate owner-gated Cloudflare mutation; it is not created by repository source or SIMPLE-DEPLOY.

The aggregate read-only API responses intentionally contain no visitor-level data.

## Host-scoped unique visitors

The production site is `coloring.rozkalns.net` inside the shared `rozkalns.net` Cloudflare zone. Cloudflare's GraphQL rollups expose `uniq { uniques }` for unique IP counts, while hostname filtering is documented on `httpRequestsAdaptiveGroups`; AdaptiveGroups does not expose the same unique-IP aggregate. A zone-level rollup therefore cannot safely be presented as a host-scoped Coloring Pages metric.

Coloring Pages keeps the metric host-scoped without storing raw IP addresses:

- Public `index.html` and `detail.html` loads call `POST /api/stats/visit`. Internal admin pages do not call this endpoint.
- The browser sends this visit with same-origin `fetch(..., { keepalive: true })`; `sendBeacon()` is intentionally not used for this metric because its boolean result only indicates that the request was queued, not that the Worker accepted it.
- The Worker reads `CF-Connecting-IP` only in memory and derives `HMAC-SHA-256(VISITOR_HMAC_KEY, UTC-day + hostname + IP)`.
- D1 stores only `day` and the HMAC in `daily_visitors`, unique on `(day, visitor_hash)`.
- Each successful visit also removes rows older than yesterday; the read path ignores anything older than yesterday.
- `GET /api/stats/traffic` returns the latest available daily count plus its UTC date. It never returns visitor hashes or raw IP addresses.
- The metric is approximate rather than a count of people: shared NAT can merge several people, changing IPs can split one person, clients that never execute the public JavaScript are not counted, and automated clients that execute JavaScript can be counted.

The HMAC key is a dedicated Worker runtime secret and must never be committed to GitHub.

## Admin traffic and crawler analytics

The separate `/traffic.html` dashboard uses a bounded traffic extension:

- `POST /api/stats/visit` records one host-scoped daily unique-IP HMAC without persisting the raw IP address.
- `POST /api/stats/view` records one anonymous coloring-page detail view for a validated `page_id`.
- `daily_views` stores only `page_id`, UTC day and aggregate `view_count`. It stores no IP address, User-Agent, fingerprint or visitor ID.
- `GET /api/stats/traffic?days=7` (or `30`) combines the latest D1 daily unique-visitor count with fixed read-only Cloudflare analytics queries for visits and crawlers.
- Visits and crawler rows use separate `httpRequestsAdaptiveGroups` GraphQL queries. The visits query follows Cloudflare's hostname analytics pattern with a `$filter: filter` variable, hourly `dimensions { datetimeHour }`, and client-side summation of `sum.visits`; crawler path/User-Agent aggregation uses its own fixed filter/query shape.
- Cloudflare `sum.visits` is shown as **Website visits (not unique people)**. A visit is not an identified or unique person; one person can create multiple visits. `crawler_requests` is a separate request-count metric and must not be subtracted from visits to estimate humans.
- Crawler rows aggregate User-Agent, request count and top requested paths. URL query strings are intentionally not returned.
- Crawler names are labelled **User-Agent heuristic** because User-Agent strings can be spoofed. This is not equivalent to Cloudflare Bot Management verification.
- Adaptive Analytics data can be sampled; the dashboard marks sampled results.

Required Worker runtime configuration for the traffic endpoint:

- secret `CF_ANALYTICS_API_TOKEN` for Cloudflare visits/crawler analytics;
- secret `VISITOR_HMAC_KEY` (at least 32 characters) for the day-scoped visitor HMAC;
- variable `CF_ZONE_TAG`;
- optional `CF_ANALYTICS_HOST` (defaults to the `PUBLIC_ORIGIN` hostname).

Use a least-privilege Cloudflare API token with Analytics read access scoped to the relevant zone. The token is a runtime secret and must never be committed to GitHub or returned to the browser.

Activation is a separate Cloudflare owner gate. Applying the `daily_visitors` D1 schema, adding `VISITOR_HMAC_KEY` or other Worker secret/variables, deploying the updated Worker, and changing Cloudflare Access or analytics settings are **not** authorized by repository source work or by an application merge.


## Kita pilot campaign counters

The Dortmund Kita letter pilot adds one allowlisted aggregate campaign:
`dortmund-01`. It does not accept arbitrary campaign names or recipient identifiers.

`daily_campaign_events` stores only `campaign`, one of
`landing|catalog|detail|print`, optional validated `page_id`, UTC day and an
aggregate event count. It stores no IP address, visitor ID, visitor hash, User-Agent or
recipient identity.

- `GET /api/stats/campaigns?days=30` returns aggregate campaign funnel totals.
- `POST /api/stats/visit` may include the allowlisted `campaign` plus
  `stage=landing|catalog`.
- Existing `view` and `print` writes may include the same allowlisted campaign;
  their existing page-view/print behavior is unchanged.
- `/stats.html` displays the four Dortmund pilot counters and remains tolerant if
  the campaign endpoint has not yet been activated.

These numbers measure events, not unique Kitas. The existing day-scoped unique-IP HMAC
is intentionally not joined to campaign events, so returning use across days remains
unmeasured. Applying the additive D1 schema and deploying the matching Worker remain a
separate Cloudflare owner-gated activation; an application-image deployment alone does
not activate these counters.

## Shared printed QR link visits (#180)

The approved print-footer SVG encodes exactly `https://ausmalwiese.de/q` on **every** A4 page. Its fixed QR is not per-activity or per-visitor. The existing `PRINT_QR_ROUTE_VERIFIED = false` in `js/print.js` remains unchanged until the separate owner-gated route activation has been verified. During that period, the browser print footer remains text-only, so no unverified QR gets printed.

The same Stats Worker can accept `GET /q` **only** when the request hostname is `ausmalwiese.de`; the Cloudflare route must be explicitly provisioned for precisely `ausmalwiese.de/q`, alongside the existing `coloring.rozkalns.net/api/stats/*`. Its 302 points to the fixed home `https://coloring.rozkalns.net/`, without accepting a destination parameter. HEAD, prefetch and verified-bot requests do not increment the counter. Response and browser caches must not cache the redirect. A D1 write failure does not prevent visitors reaching home.

The additive `daily_print_qr_scans` table holds **only aggregate day and request count**. It never stores IP addresses, cookies, visitor IDs, page IDs, User-Agent strings or QR-specific identifiers. These metrics count successful GET requests to the QR link, **not unique people or guaranteed physical scans**; scanner previews, unverified bots and repeat navigations can affect the count. The read-only `GET /api/stats/overview` adds `totals.qr_scan_count` and `totals.recent_qr_scans` (UTC today + prior six days). The English `/stats.html` dashboard displays both; an older Worker returns no such keys, shown as `–` rather than a misleading zero.

**Owner gates / activation order:** source PR CI and exact-head MERGE do **not** grant Cloudflare authority. A separate owner approval must first apply the additive D1 schema (before deploying the new Worker so `/overview` remains healthy), deploy `cloudflare/stats-worker.js`, and register precisely the `ausmalwiese.de/q` route with its existing verified D1 bindings and zone authority. This is **not** permission for DNS, tunnel, Access, unrelated routes, secrets or settings mutation. Validate origin hostname, 302 target, no-cache headers, HEAD without counting and GET aggregate increment without PII. Only after independent LIVE acceptance and a physical A4 scan test may a second exact-head PR switch the print QR flag true; that print.js merge uses the existing bounded application auto-LIVE flow.

Official references: [Cloudflare Worker redirects](https://developers.cloudflare.com/workers/examples/redirect/), [D1 prepared statements](https://developers.cloudflare.com/d1/worker-api/prepared-statements/), [MDN URLSearchParams](https://developer.mozilla.org/en-US/docs/Web/API/URLSearchParams).


## Multi-host Stats API source gate (#190)

Read-only Cloudflare and public HTTP evidence on 2026-10-12 established:

- Existing Worker route: `coloring.rozkalns.net/api/stats/*`; its GET rankings API returned 200 with six Popular and six Trending entries.
- Existing independent QR route: `ausmalwiese.de/q` (preserve it unchanged).
- No Stats API route exists on the new zone: GET `ausmalwiese.de/api/stats/rankings` and `www.ausmalwiese.de/api/stats/rankings` returned 404.

The Worker source now explicitly allows browser **writes on each request's own exact HTTPS origin**, limited to `https://coloring.rozkalns.net`, `https://ausmalwiese.de` and `https://www.ausmalwiese.de`. An `Origin` header, when present, must equal that request's target origin; `Sec-Fetch-Site: cross-site` or `same-site` is rejected. One approved hostname never authorizes a cross-origin request to another approved hostname. Existing clients without Fetch Metadata headers retain the old compatibility behavior; the origin restriction does not replace rate limiting or application-level validation.

The separate `PUBLIC_ORIGIN` binding remains `https://coloring.rozkalns.net` for pre-existing analytics/legacy host-scoped visitor bookkeeping. Do not change `PUBLIC_ORIGIN`, `CF_ANALYTICS_HOST`, D1, QR, or the existing legacy route as part of the source patch. Future multi-host unique-visitor reporting needs its own privacy/analytics review; it is not silently generalized here.

**Separate explicit LIVE authorization is still required** to deploy the reviewed Worker source and add precisely these two routes in the existing `ausmalwiese.de` zone:

- `ausmalwiese.de/api/stats/*` → `coloring-pages-stats-v1`.
- `www.ausmalwiese.de/api/stats/*` → `coloring-pages-stats-v1`.

No source commit or application auto-LIVE path creates those routes. Verify route coexistence, HTTPS GET rankings, same-origin Like/Print acceptance, rejection of cross-host/cross-site writes and QR 302 before declaring the issue fixed. This requires Cloudflare owner authorization; do not probe by making production engagement writes without separately scoped test authority.

**Pair PR #183:** its proposed `eraseLikes` route directly compares `Origin` to the single `PUBLIC_ORIGIN`. Before deploying or merging that later privacy feature for the new domains, reconcile that separate erasure-specific check to the same strict per-target-host semantics under its own existing source/review authority. This issue does not edit #183, activate deletion, or bypass privacy consent.

## Instagram UTM landing attribution (#216, source-only)

The official Instagram bio can point to:
`https://ausmalwiese.de/?utm_source=instagram&utm_medium=social&utm_campaign=profile`.
Use `utm_campaign=story` and `utm_campaign=reel` for separately shared Stories/Reels links.
These are explicit tagged URL parameters; an untagged Instagram in-app browser or
suppressed `Referer` does not become an inferred Instagram arrival.

The public home/detail JS accepts only the exact allowlist
`utm_source=instagram`, `utm_medium=social`, and
`utm_campaign=profile|story|reel` on `ausmalwiese.de` / `www.ausmalwiese.de`.
Multiple copies of an attribution key, unknown values, same-site referrers and
browser reloads are excluded. A first public landing submits one
`POST /api/stats/visit` with fixed campaign `instagram-profile|story|reel`
and stage `landing`. The original daily visitor aggregate still runs.
Dortmund `campaign=dortmund-01` precedence and its funnel remain intact.

The Worker allowlists these three IDs for landing events only, refuses their
detail/catalog/print attribution, and excludes marked prefetch/prerender
requests and Cloudflare-verified bots from Instagram campaign inserts.
No Instagram-specific tables, cookies, additional visitor identity, raw
referrers, IPs, URLs or individual user data are stored. Existing
`daily_campaign_events` retains aggregate campaign/day/event counts.
`GET /api/stats/campaigns?days=7|30` is the read-only source for the
7/30-day Instagram dashboard and 30-day profile/story/reel breakdown.
An older/unavailable Worker is rendered as `–` rather than false zero.
The campaign GET response includes an explicit `instagram_attribution_version:1` capability
marker; older Worker versions may return an empty `campaigns` array for Dortmund
without Instagram support, so the dashboard must **not** show zero without the marker.

**Interpretation:** These are tagged **landing events**, not verified Instagram
clicks, sessions or unique human visitors. URLs can be copied/shared or
manually forged; some browsers lose UTM parameters; detectable reloads and
same-site navigation are excluded, but repeated external landings remain
separate events. No client storage is added for deduplication.

**Separate activation gate:** Merge of the reviewed app changes cannot
deploy `cloudflare/stats-worker.js`.

## Instagram /ig redirects with per-language server counting

The Instagram bio links are short Worker routes on the same host lock as
`/q`: `GET /ig` counts a `daily_campaign_events` landing for
`instagram-profile-de` and 302-redirects to
`https://ausmalwiese.de/?utm_source=instagram&utm_medium=social&utm_campaign=profile-de`;
`GET /en/ig` does the same with `instagram-profile-en` and
`https://ausmalwiese.de/en/?utm_source=instagram&utm_medium=social&utm_campaign=profile-en`.
Counting happens server-side at the redirect (HEAD, prefetch and verified
bots excluded), so it does not depend on browser JS, consent or UTM survival
in the Instagram app; the UTM on the destination remains for downstream
analytics. Direct tagged links in posts/stories keep working through
`js/stats.js`, which now accepts an optional `-de` / `-en` suffix on
`utm_campaign=profile|story|reel` and otherwise derives the language from
the landing path (`/en/` → `en`), and the English home page (`/en/`) now
fires its landing visit like the German one. Older unsuffixed campaign IDs
remain valid.

**Activation order (LIVE phase, separate owner gate):** (1) apply the
additive D1 migration `cloudflare/stats-qr-by-lang-migration.sql`;
(2) deploy the reviewed Worker; (3) in the Cloudflare zone remove the
legacy Single Redirect for `/ig` — Single Redirects execute before
Workers, so it would shadow the Worker route — and add Worker routes
`ausmalwiese.de/ig` and `ausmalwiese.de/en/ig` to
`coloring-pages-stats-v1`; (4) verify HEAD counts nothing and one GET per
path increments only its own language; (5) point the English Instagram
bio to `https://ausmalwiese.de/en/ig` (the German bio keeps `/ig`).
 The Worker must be deployed with
separately authorized Cloudflare LIVE changes after confirming correct
`ausmalwiese.de/api/stats/*` / `www` routes and whether
`CF_ANALYTICS_HOST` / `CF_ZONE_TAG` represent the canonical host
instead of the legacy `coloring.rozkalns.net`; do not silently
retarget legacy metrics. The GitHub source is not LIVE evidence.
Before activation review the German Datenschutz notice/legal basis
under GDPR/TDDDG and verify Cloudflare Access protection for
`/traffic.html`. Instagram profile editing and publication are separately
authorized account actions.
