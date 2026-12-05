# GoatCounter SIMPLE (#442) — minimized first-party consent transport

Purpose: count consented page loads, acquisition sources, approved Instagram campaigns and catalog destinations without changing Like/Print/QR or any other Stats metric.

## Application contract

- index.html, detail.html, kita.html, kita-herbst.html and datenschutz.html load the local js/goatcounter-simple.js wrapper in consent mode. The former external count.v5.js load is removed.
- Keep the existing ausmalwiese.analytics-consent.v1 choice (granted/denied only), reopen/withdrawal controls and fail-closed missing-control behavior. No analytics request before consent or after withdrawal on a new document. Ordinary browse, download, print and Like work independently.
- At most one eligible attempt per document: HTTPS same-origin GET /count, credentials omitted, no HTTP Referer, no browser cache, no redirects and no retry/fallback. Only p (normalized path), t (bounded catalog title), r (origin or approved Instagram label), and optionally q (exact allowlisted Instagram source/medium/campaign triple). No screen size, device identifier, arbitrary query, event tracking or external analytics script.
- Existing routes remain /, /ausmalbild/<7-digit-id> after catalog confirmation, /kita and /kita/herbst. Other routes, invalid IDs, preview hosts, frames, prerender and WebDriver are excluded. Respect existing skipgc=t browser exclusion; the explicit legacy #toggle-goatcounter URL toggles the boolean without counting that document. If browser exclusion storage is unavailable, skip measurement. Backend bot filtering is not complete bot-proofing.
- See [GoatCounter /count parameters](https://www.goatcounter.com/help/pixel), [session semantics](https://www.goatcounter.com/help/sessions) and [browser exclusions](https://www.goatcounter.com/help/skip-dev).

## Configuration and reporting

Owner reported on 2026-12-05 that the existing self-hosted site was saved with Sessions, Individual pageviews, User-Agent, Size, Region and Language disabled; Referrer and Country enabled; native retention 365 days. This is owner-reported settings evidence, not independent runtime readback. With sessions off, counts represent measured pageviews rather than unique people. Historical figures may have different counting semantics; no backfill or deletion. Country depends on existing trusted proxy and geolocation; missing data is not zero. Standard HTTP IP/UA headers still reach the ingress; the v2.7.0 bot-UA persistence risk documented in #633 is not eliminated by this client change.

The German notice describes the first-party request and configured aggregation. It does not claim that all IP/UA persistence is ruled out or that consent is unnecessary. The existing consent mode remains enforced; the broader consent-free server-side objective from #630/#633 remains separately gated. This is a reduced browser transport, not server-side HTML request measurement. No new service, Cloudflare analytics, API token, database changes or public endpoint.

## Release boundary

This change is source/tests/docs only and an application-image input. The RPi5 and Cloudflare runtime, the public /count route, actual Collect configuration, country attribution and the private admin boundary are not established by this PR. Exact owner MERGE is required. Only the existing reviewed bounded application release flow may run after an approved merge. No unrelated LIVE mutation. Focused offline tests assert consent, one-attempt behavior, query minimization, source exclusions and exact cache-busting references. No real visitor events are emitted by the tests. Before any eventual consent-free transition, separately resolve legal/privacy gates and prior choices; see #633.
