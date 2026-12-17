# Public activity media readers — #666

Source-only compatibility slice of [the replacement contract](ACTIVITY_PAGE_REPLACEMENT_V1.md), parent #663. Base ce097bd6cc255751689714bd84d2b1695faa5d9c. No writer capability or production replacement is enabled.

## Consumer audit and behavior

- `js/activity-media.js` is the shared exact slot grammar; the small `.mjs` adapter exposes it to print basket and book modules. Stable indexed names may retain the existing relative spelling. New indexed hashes require literal root-relative paths, a seven-digit opaque ID, exact 1–12 slot and 64 lowercase hex characters. No alternate authority, escapes, query or fragment. Legacy single print variants remain supported; an invalid numeric suffix is not a legacy repair. The reader validates path grammar and slot, not the digest of bytes; writer verification must bind actual hashes.
- `js/detail.js:entryPages` and `js/print.js:entryPrintPages` validate the complete indexed page list before exposing any page. Explicit malformed pages do not fall back to the top-level alias. Single-page behavior remains unchanged. The ordered catalogue array is authoritative; first-page aliases and thumb must be maintained atomically by the future writer. Full-size printing, watermark and layout code are unchanged.
- `js/print-basket-selection.mjs:printPages`, `js/print-basket-zip-fetch.mjs:checkedPages` and `js/book-preview-media.mjs:validatedPreviewPages` use the shared validators. Basket still caps at five sheets. Existing `print-basket-print-plan.mjs`, `book-export-plan.mjs`, `book-output-bundle.mjs`, `book-print-media.mjs`, `print-zip-store.mjs` consume exact frozen URLs or compare current selections; no filename reconstruction. Book preview refuses drift in any slot of its current activity. The final ZIP STORE writer (`js/print-zip-store.mjs:validatedArtworkFiles`) also validates exact slot URLs through `printMedia`, for both basket and covered book archives. ZIP transport and A4/PNG checks unchanged.
- `js/app.js`, `js/category.js`, `js/topic-landing.js`, `js/calendar.js`, `js/kita.js` render current catalogue thumbs (Kita hydrates through createCatalogCard); `js/kita-packages.mjs` reuses basket reconciliation. Discovery `usable` and weekly `chooseEntry` previously required literal thumb.webp; both now accept the exact same-ID full-hash thumb. Search and topic registry do not construct media paths.
- `tools/coloring-pages-sitemap:preview_urls` emits actual preview fields, enforces indexed slot order, and requires literal canonical paths for new indexed versions. Existing unindexed legacy preview hashes and same-origin absolute legacy spelling remain supported, but are not replacement-eligible. Existing XML limits and catalogue digest checks unchanged. The source-only handoff candidate pin is synchronized with this generator blob; RPi5 vendored generator, host publication/pin and verification remain separate gates.
- `deploy/nginx.conf` already revalidates JS and MJS (no-cache) and serves /media/ immutable. Dockerfile copies all js/ and HTML, so the helper ships without a new build dependency. Changed classic scripts have content-hashed entry URLs; module imports are revalidated by existing policy. No changes to nginx or Dockerfile.

## Static editorial exclusions — fail closed before writer activation

The following IDs have literal thumb URLs in initial HTML. Keep their media references intact until a separate reviewed change removes or revises the static dependency; the future writer MUST exclude them from replacement eligibility. No-JS HTML and failed-catalogue behavior are intentionally unchanged in this slice. IDs with coupled artwork require the independent whole-activity QA gate too.

| File | Ineligible IDs |
| --- | --- |
| fahrzeuge.html | 3398005, 2997759, 8100589, 8203063, 5302250, 6266418 |
| figuren.html | 0678119, 0901643, 2314419, 2775405, 2889626, 3798896 |
| herbst.html | 7297970, 6815543, 5809727, 0613080, 1377848, 2381761 |
| jahreszeiten.html | 1066839, 1182412, 2326012, 3912267 |
| kita.html | 3147286, 7078476, cp-000008, 7884237, 2612596, 0821068 |
| tiere.html | 0254850, 6573390, 8919636, 0930109, 1785175, 5710253 |

Re-audit literal media references at activation against exact deployed source; this list is source evidence, not an operator authorization or permanent eligibility registry.

## Remaining gates

The next source issue must implement a separate bounded writer, actual file hashes/identity ledger, alias and thumb update, atomic catalogue switch, failure and lifecycle invariants. RPi5 ADMIN's strict paths, protection, pin, lock, sitemap publication, backup/retention and actual rollout remain independently reviewed and owner-gated. No real media change, host QA, physical print, release or LIVE evidence is claimed here.
