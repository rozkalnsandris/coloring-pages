# Shared A4 print QR and anonymous link-visit counts — #180

Status: `/q` redirect and aggregate D1 counting accepted LIVE on 2026-10-11; owner-confirmed physical 20 × 20 mm A4 QR scan PASS. Browser print QR activation is **pending separate exact owner MERGE and bounded application auto-LIVE**; this source PR is not deployed.

The existing `assets/ausmalwiese-qr-dots.svg` is a real QR with four-module white quiet zone; its decoded payload is `https://ausmalwiese.de/q`. **One SVG/URL is used for every activity and every printed page**. The original `source.png`, clean `print.png` download and 300-dpi canvas pixels are unchanged. The browser print footer still reserves a 22mm branding lane and 20×20mm QR geometry, 15mm from paper edges for both A4 orientations. A physical printer/phone scan is an acceptance gate, not presumed from source tests.

The existing Stats Worker `/api/stats/*` remains intact. After owner authorization, the same Worker can serve only the **additional** hostname/path `https://ausmalwiese.de/q` and redirect 302 to the current actual homepage `https://coloring.rozkalns.net/`. The printed QR MUST NOT be enabled until that exact endpoint has been proven working in LIVE. `HEAD` and prefetch/verified bots are not counted. No user IDs, cookie or per-page marker is collected; one count is an approximate QR link GET, not a verified scan by a unique human. `GET /api/stats/overview` exposes aggregate totals and last-seven-UTC-day counts, visible in English `/stats.html` after the D1/Worker gate.

Activation order: separately owner-authorized D1 schema and Worker `/q` routing were accepted LIVE before QR print activation. Acceptance evidence included HTTPS, HTTP 302, one GET incrementing the aggregate D1 count (1 → 2), and successful physical A4 phone scanning confirmed by the owner on 2026-10-11. This scoped source activation changes only print QR gating, cache fingerprint, regression tests and docs; no Cloudflare, DNS, Drive, RPi5, production PNG or catalogue mutations are included. QR image-load failures still produce a text-only footer; the print master is not watermarked. This source change requires separate exact owner MERGE; only then may the existing bounded application auto-LIVE flow apply. Preserve existing multi-page A4 printing.

Primary references: https://developers.cloudflare.com/workers/examples/redirect/ and https://developers.cloudflare.com/d1/worker-api/prepared-statements/.

English print sheets use `assets/ausmalwiese-qr-dots-en.svg`, decoded payload
`https://ausmalwiese.de/en/q`, redirecting to `https://ausmalwiese.de/en/`
with the same aggregate count. The Worker route is source-only here; it must
be deployed and proven LIVE before English print sheets rely on it, and a
physical scan remains the acceptance gate.
