# Ausmalwiese mobile UI for Cloudflare Pages

The German and English site grew out of [the mobile audit](https://github.com/rozkalnsandris/coloring-pages/issues/511#issuecomment-8156731891). See [the original design decisions and measurements](UI-izvertejums.md).

The default build is a closed preview. It includes a localized 404, crawler exclusions, `noindex` metadata and response headers. A crawler directive does not restrict access. Keep previews private. The explicit `--production` flag builds an indexable site locally. Neither build command deploys anything.

## Run locally

Use Node 24 and a read-only public content snapshot. Node-side modules are TypeScript run directly by Node 24 type stripping (erasable syntax only, no bundler, no dependencies); browser modules in `assets/` stay plain `.mjs` with JSDoc types. `lib/route.ts` is embedded verbatim as the Pages worker, so it carries JSDoc types instead of annotations. No package installation is required. Run from the repository root. Replace the sample path with a directory containing a matched set of `catalog.json`, `categories.json`, `topics.json`, `category-topics.json` and their public `media/` derivatives. Only published paths are used. Keep the input and both generated outputs outside Git.

```sh
node preview/tests/core.test.ts
node preview/build.ts --content /path/to/public --out /tmp/aw-demo
node preview/tests/verify-build.ts /tmp/aw-demo /path/to/public
node preview/server.ts --root /tmp/aw-demo --content /path/to/public
```

With `--production`, the builder removes preview labels, the private-network sharing warning and indexing exclusions. It generates `robots.txt` and `sitemap.xml` with DE, EN and x-default alternatives. Verify the production surface with `node preview/tests/verify-build.ts /tmp/aw-live /path/to/public --production`.

Production assets and public JSON registries revalidate on each visit. Hashed fonts and media have a one-year immutable lifetime. The stylesheet URL includes its content version. Pages combines matching rules, so we [detach the inherited cache header](https://developers.cloudflare.com/pages/configuration/headers/#detach-a-header) before setting the sitemap lifetime to one hour. The production Pages module adds a fresh script nonce to HTML responses that carry the application's CSP and makes these responses private with revalidation. Verify [JavaScript Detections with CSP](https://developers.cloudflare.com/cloudflare-challenges/challenge-types/javascript-detections/#if-you-have-a-content-security-policy-csp) separately on the public domain. The local emulator cannot reproduce edge injection.

A production build with `--with-media` regenerates every embedded preview from the clean print file with a repeating tile watermark. The script `preview/tools/tile-watermark.py` needs Pillow from `requirements-build.txt`. Set `TILE_WATERMARK_PYTHON` if `python3` lacks Pillow. Skipped previews fail the build. With the original input directory supplied, production verification compares embedded previews to the source files. Thumbnails and print files are copied byte for byte.

Both modes include the Google Search Console verification file. The legal notice and controller contact come from `impressum.html`, preserving the public email links and their [Cloudflare exclusion markers](https://developers.cloudflare.com/waf/tools/scrape-shield/email-address-obfuscation/). The bilingual Pages privacy text lives in `lib/privacy.ts`. Review it against actual visitor counting, service settings and mailbox handling before release.

Set `TILE_WATERMARK_CACHE_DIR` to a persistent directory to reuse watermarked previews across production builds: each result is cached under a content hash of the print source, the preview size and the watermark parameters, so only new or changed works are re-rendered (without the variable, every preview is regenerated as before).

Open [the German home](http://127.0.0.1:18765/) or [the English home](http://127.0.0.1:18765/en/). Each build needs a new output directory. The builder writes a sibling manifest, for example `/tmp/aw-demo.manifest.json`. Use `--at 2026-12-29T10:00:00Z` to reproduce time-dependent choices. The preview server accepts GET and HEAD only. Its default address is loopback. An explicitly chosen private IPv4 address restricts clients to the same /24 and checks the Host header. It never binds a wildcard.

## Source checks

[Node 24 runs erasable TypeScript without checking types](https://nodejs.org/docs/latest-v24.x/api/typescript.html). CI therefore runs a separate, non-strict type check on every pull request and push to `main` (the `preview` job in `.github/workflows/ci.yml`, together with `preview/tests/core.test.ts`). The checker installs TypeScript 5.9 and the Node 24 type definitions into a throwaway directory, so the repository itself stays dependency-free. The browser modules are checked separately so the legacy app outside this preview stays out of the browser check. To reproduce the check locally, install the same two packages in a development environment and run:

```sh
tsc --noEmit --target esnext --module preserve --moduleResolution bundler --resolveJsonModule --allowImportingTsExtensions --erasableSyntaxOnly --allowJs --checkJs false --skipLibCheck --types node preview/*.ts preview/tests/*.ts
tsc --noEmit --target esnext --module preserve --moduleResolution bundler --allowJs --checkJs --skipLibCheck --types node preview/assets/*.mjs
```

## What is in a snapshot

- HTML is pre-rendered in German and English. The first gallery cards, paging links, topic directories, calendar, preschool packs, localized metadata and individual pages work without client routing. Search, filters, collection and the direct print action use JavaScript. PNG links also work without scripts.
- The builder reuses the repository's media grammar, title fallback, English URL registry, weekly selector, calendar topic assignments and preschool package definitions. It checks matching taxonomy digests, unique IDs, translation availability and page order. A missing required preschool activity stops the build.
- The home page renders the first ten activities in [publication order](../metadata/README.md#catalogue-order). The first four are visible on both desktop and mobile. **Details** reveals the other six. Without scripts all ten links remain available. The [disclosure button](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/) keeps its state when returning from a picture. The optional statistics choice follows the entire section.
- The separate gallery starts with eight cards. Its static HTML and [pagination links](https://developers.google.com/search/docs/specialty/ecommerce/pagination-and-incremental-page-loading) cover the remaining catalogue exactly once. With scripts enabled the browser chooses eight cards from a small translated sample drawn across categories at build time. The sample skips recent, weekly and popular picks. The sample shifts daily on rebuild. No catalogue request is needed to show the first grid. The last eight IDs are kept in [session storage](https://developer.mozilla.org/en-US/docs/Web/API/Window/sessionStorage) to avoid immediate repeats and retain the selection during a language change. Back uses the history entry. With storage blocked, pictures still vary but repeats across visits are possible.
- **Show more** adds 24 different activities to the gallery. The count beneath it refers to the gallery alone. Searches and filters use the whole catalogue with matching recent activities first. Category and topic pages retain their order.
- Detail pages link to up to ten other activities from the displayed topic, or the displayed category for an activity without a topic. **Show more** appends ten at a time from the same group. Without scripts that link opens the group page. Suggestions use [lazy thumbnails](https://web.dev/articles/browser-level-image-lazy-loading).
- The weekly choice uses Berlin time and the repository's Monday 00:10 rule. Its schedule covers 13 weeks from the build. The dated popular selection stores six public IDs and no counts. Refresh that editorial snapshot separately when appropriate.
- The topic picker keeps a regular link to the topic directory as a fallback. The filter dialog previews the number of matches with the current search text. A reset keeps that text, and individual filter tags can be cleared.
- Multi-page activities support horizontal swipes, numbered buttons and a deep link such as `/en/detail?id=9876845#p2`. The client also understands the `&page=2` links in older report emails. Sharing, language changes and the PNG link follow the selected page. The print button prepares the entire activity.
- The search and collection files load on demand. The collection stores just the chosen sheet IDs and page indices in session storage, separately from the home picks. Language changes keep the selection in the same tab. The limit is five physical sheets. An undo button restores the last removed sheet at its former position while the dialog remains open. There are no reactions or accounts in this UI. The Pages module incorporates the server-side visitor counter from `functions/_unique-visitors.js`. Counting depends on production hosts, the configured bindings and the request filters in `build.ts`. The legacy statistics pages return localized 404s. The one analytics piece is the legacy GoatCounter client ported as `assets/analytics.mjs`: consent-gated like js/goatcounter-simple.js, active only on the production host, it sends a single first-party GET to /count with nothing but the canonical path of the home, preschool or detail page being viewed.
- The [report dialog](../docs/REPORT_ERRORS_V1.md) sends the activity ID, page and reason. Only the last reason offers an optional note of up to 200 characters. Test with an intercepted endpoint and a simulated response. Never send live mail as part of local verification.
- Printing loads the chosen full-resolution PNGs, measures the ink bounds in small strips, reserves the footer, decodes local QR images and calls the browser print dialog once. Each page has its own A4 orientation. A failed download cancels the entire job and exposes PNG links. A job of several pages can need more memory on older phones. Print dialog settings and supported orientations depend on the browser and printer.
- The preview includes no production catalogue or coloring media in Git. Its three responsive fox files are UI artwork. Print footers mirror the live site: brand identity, a scan prompt and the same dotted QR assets, whose payloads are the counted redirects https://ausmalwiese.de/q and https://ausmalwiese.de/en/q. The public thumbnails and print files remain provider-owned data.

## Portable Pages trial

Create a self-contained closed snapshot from the same authorized public input. This step copies only allowlisted media derivatives and writes files locally.

```sh
node preview/build.ts --content /path/to/public --out /tmp/aw-portable --with-media
node preview/tests/verify-build.ts /tmp/aw-portable
wrangler pages dev /tmp/aw-portable --ip 127.0.0.1 --port 8788 --compatibility-date 2026-08-08
```

Only the output folder is the Pages artifact. The sibling manifest, Node server, raw input and repository stay outside. Use an isolated working directory for the emulator. The output supplies `_routes.json`, `_worker.js`, `_redirects` and `_headers`. [Static redirects](https://developers.cloudflare.com/pages/configuration/redirects/) map old public aliases directly to their canonical destinations. Query-string detail IDs are handled by the [Pages module](https://developers.cloudflare.com/pages/functions/advanced-mode/), which checks the published IDs before requesting pre-rendered pages from the asset binding. Invalid or repeated IDs return a localized 404. Retired IDs redirect only when the target exists and the original ID is absent. Existing nonnumeric IDs and leading zeros survive.

Each build captures one snapshot. Subsequent public imports continue independently. Check [Pages limits](https://developers.cloudflare.com/pages/platform/limits/), domain ownership, public URL aliases, current legal pages, sitemap and indexability for a separately approved release. Verify the print dialog on real phones and printers. No deploy command or credential is needed here.

## Review checklist

1. In both languages check 320, 390 and desktop widths. Match the first four links and all ten expanded links to the catalogue. Test the choice panel below both states, keyboard toggling and return from a card. Check that the eight gallery cards change on a fresh visit, stay put on language switch or Back and remain distinct after loading 24 more. Follow the topic link on a detail page and check that all additional suggestions stay in that group. Test empty and full collections with classic scrollbars and on short screens.
2. Open More, pick Animals, then Dinosaurs and a picture. Go back and check the topic and count. Search for `einhoerner`, switch language, clear the search and show more. Try a zero-match filter combination and reset the filters without losing the search.
3. Save a two-page activity plus a three-page activity. Check the five-sheet boundary, reorder an individual sheet, remove and restore a sheet, change language and reopen the collection. Check the print button at 320 × 568 and in landscape. A horizontal swipe should change the page and PNG link. Vertical scrolling should leave the page number alone.
4. In a test browser intercept `window.print` before navigating. Verify one call per action, no PNG traffic before the click and unchanged sheet order. Exercise a failed PNG response and cancellation. Check a mixed-orientation PDF using the CSS page sizes.
5. Check every month and both preschool packs. Adding a pack to a nonempty selection should ask before replacing it. Direct pack printing should preserve the current selection.
6. Verify keyboard focus after search and dialog dismissal, zoom, missing results, absent IDs, static next-page links and the no-JavaScript PNG fallback.
7. Open a shared second sheet and the same sheet from an old report link. Check that sharing, switching language and reporting all retain the selected sheet. With a mocked endpoint, try an empty note, a full note, changing the reason, a failure, a retry and cancellation. Confirm that sending is disabled on preview origins.
8. Compare production and closed builds. Check the footer, sharing text, robots directives, legal pages, legacy redirects and cache headers. Confirm that two production HTML requests get distinct script nonces.
