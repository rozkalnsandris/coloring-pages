# Shared A4 print QR and anonymous link-visit counts — #180

Status: `/q` redirect and aggregate D1 counting accepted LIVE on 2026-10-11; owner-confirmed physical 20 × 20 mm A4 QR scan PASS. Browser print QR activation is **pending separate exact owner MERGE and bounded application auto-LIVE**; this source PR is not deployed.

The existing `assets/ausmalwiese-qr-dots.svg` is a real QR with four-module white quiet zone; its decoded payload is `https://ausmalwiese.de/q`. **One SVG/URL is used for every activity and every printed page**. The original `source.png`, clean `print.png` download and 300-dpi canvas pixels are unchanged. The browser print footer still reserves a 22mm branding lane and 20×20mm QR geometry, 15mm from paper edges for both A4 orientations. A physical printer/phone scan is an acceptance gate, not presumed from source tests.

The existing Stats Worker `/api/stats/*` remains intact. After owner authorization, the same Worker can serve only the **additional** hostname/path `https://ausmalwiese.de/q` and redirect 302 to the current actual homepage `https://coloring.rozkalns.net/`. The printed QR MUST NOT be enabled until that exact endpoint has been proven working in LIVE. `HEAD` and prefetch/verified bots are not counted. No user IDs, cookie or per-page marker is collected; one count is an approximate QR link GET, not a verified scan by a unique human. `GET /api/stats/overview` exposes aggregate totals and last-seven-UTC-day counts, visible in English `/stats.html` after the D1/Worker gate.

Activation order: separately owner-authorized D1 schema and Worker `/q` routing were accepted LIVE before QR print activation. Acceptance evidence included HTTPS, HTTP 302, one GET incrementing the aggregate D1 count (1 → 2), and successful physical A4 phone scanning confirmed by the owner on 2026-10-11. This scoped source activation changes only print QR gating, cache fingerprint, regression tests and docs; no Cloudflare, DNS, Drive, RPi5, production PNG or catalogue mutations are included. QR image-load failures still produce a text-only footer; the print master is not watermarked. This source change requires separate exact owner MERGE; only then may the existing bounded application auto-LIVE flow apply. Preserve existing multi-page A4 printing.

Primary references: https://developers.cloudflare.com/workers/examples/redirect/ and https://developers.cloudflare.com/d1/worker-api/prepared-statements/.

English print sheets use `assets/ausmalwiese-qr-dots-en.svg`, decoded payload
`https://ausmalwiese.de/en/q`, redirecting to `https://ausmalwiese.de/en/`
with the same aggregate count.

## Per-language QR split (source, pending LIVE activation)

`/q` keeps writing the shared `daily_print_qr_scans` total, and additionally
writes `daily_print_qr_scans_by_lang` (`de` for `/q`, `en` for `/en/q`), so the
two print languages can be told apart without losing the historical total.
The by-lang write fails soft: before the additive migration
(`cloudflare/stats-qr-by-lang-migration.sql`) is applied to D1, the shared
count and the redirect still work, and `GET /api/stats/overview` simply omits
the new `qr_scan_count_de|en` / `recent_qr_scans_de|en` fields. The overview
also reports 30-day windows: `qr_scan_count_30d` (+ `_de|en`) and
`print_count_30d`. Pre-migration
history is not split retroactively — the shared table mixed both languages.
 The Worker route is source-only here; it must
be deployed and proven LIVE before English print sheets rely on it, and a
physical scan remains the acceptance gate.

## Basket combined print ("Meine Drucksammlung" → "Alles drucken"), 2026-12-23

The same QR now also appears in the basket/book combined-print footer. The
owner printed five basket sheets LIVE and reported the QR missing (the basket
footer was deliberately text-only). The basket pipeline now mirrors print.js:
the session layer (`loadBasketPrintQr` in `print-basket-print-session.mjs`,
used by both the basket session and the book output session) preloads the
shared asset — the `PRINT_QR_ASSET` literal lives once in
`print-basket-print-footer.mjs`, byte-identical to print.js, so the English
build rewrites it to the EN asset — before any footer is staged, because the
print host prints synchronously after staging. Staging additionally settles
the footer `<img>` nodes themselves (`settleStagedBasketPrintQr`): a live
check on 2026-12-23 showed a preloaded asset alone is not enough — the fresh
footer image had not reported loaded at the synchronous `print()` moment —
so the staged document is handed over only once every QR image reports
loaded, and any failure downgrades the whole job to text-only in place. On success every sheet gets
the `has-qr` footer with `Einfach scannen!` and the 20 × 20 mm QR image
(`has-brand-qr` sheet class, accepted by the print lifecycle alongside
`has-text-footer`); on any load failure the whole job falls back to the
text-only footer and printing is never blocked. No new asset, route or count
was introduced: DE sheets use `/q`, EN sheets use `/en/q`, both already
verified LIVE. A physical scan from an actual basket printout remains the
owner's post-release check and has **not** been performed yet.
