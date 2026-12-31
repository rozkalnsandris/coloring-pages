# Ausmalwiese mobile preview

A separate bilingual UI experiment for [the mobile audit](https://github.com/rozkalnsandris/coloring-pages/issues/511#issuecomment-8156731891). Read [the decisions and measurements](UI-izvertejums.md) for what changed and why.

The source in this directory has no release hook. It leaves the existing application, importer, data and public services untouched. **All preview builds carry noindex.** They include a top-level 404, a crawler exclusion file and response headers. A crawler directive does not restrict access. Keep the experiment private.

## Run locally

Use Node 24 and a read-only public content snapshot. Node-side modules are TypeScript run directly by Node 24 type stripping (erasable syntax only, no bundler, no dependencies); browser modules in `assets/` stay plain `.mjs` with JSDoc types. `lib/route.ts` is embedded verbatim as the Pages worker, so it carries JSDoc types instead of annotations. No package installation is required. Run from the repository root. Replace the sample path with a directory containing a matched set of `catalog.json`, `categories.json`, `topics.json`, `category-topics.json` and their public `media/` derivatives. Only published paths are used. Keep the input and both generated outputs outside Git.

```sh
node preview/tests/core.test.ts
node preview/build.ts --content /path/to/public --out /tmp/aw-demo
node preview/tests/verify-build.ts /tmp/aw-demo /path/to/public
node preview/server.ts --root /tmp/aw-demo --content /path/to/public
```

A plain build is a closed test build: `robots.txt` disallows everything, every page carries a `noindex` meta and the detail worker answers with an `X-Robots-Tag` header. Adding `--production` flips the whole build to the open production surface instead: an allowing `robots.txt` that names the sitemap, no `noindex` anywhere, and a generated `sitemap.xml` with one entry per built page and language, each with the full de/en/x-default hreflang cluster. Production `_headers` mirrors the live Pages pilot: a security-only `/*` block (Pages merges the `Cache-Control` of all matching rules, so a catch-all cache value would pollute the asset rules), HTML and the unhashed `/assets/*` files revalidating on every visit, `/media/*` and the content-hashed fonts immutable, the registry JSON files revalidating and the sitemap cached for an hour; `_redirects` additionally carries the pilot's five rules the generated legacy map does not produce. Verify a production build with the matching flag so the checks assert the open surface: `node preview/tests/verify-build.ts /tmp/aw-live /path/to/public --production`. A production build made with `--with-media` also regenerates every embedded preview copy from its clean print sibling with the repeating tile watermark (`preview/tools/tile-watermark.py`, needs a Python with Pillow from `requirements-build.txt` on the build host - point `TILE_WATERMARK_PYTHON` at it when the default `python3` has none; the build fails if any preview is skipped), because the detail-page info card promises prints and PNG downloads without a watermark while previews carry one. Thumbnails and print files are copied byte for byte, and the production verify asserts that no built preview equals its source. Both modes contain the legal pages (their text is lifted from the live `impressum.html`/`datenschutz.html` at build time) and the Google Search Console verification file.

Set `TILE_WATERMARK_CACHE_DIR` to a persistent directory to reuse watermarked previews across production builds: each result is cached under a content hash of the print source, the preview size and the watermark parameters, so only new or changed works are re-rendered (without the variable, every preview is regenerated as before).

Open [the German home](http://127.0.0.1:18765/) or [the English home](http://127.0.0.1:18765/en/). Each build needs a new output directory. The builder writes a sibling manifest, for example `/tmp/aw-demo.manifest.json`. Use `--at 2026-12-29T10:00:00Z` to reproduce time-dependent choices. The preview server accepts GET and HEAD only. Its default address is loopback. An explicitly chosen private IPv4 address restricts clients to the same /24 and checks the Host header. It never binds a wildcard.

## Source checks

[Node 24 runs erasable TypeScript without checking types](https://nodejs.org/docs/latest-v24.x/api/typescript.html). CI therefore runs a separate, non-strict type check on every pull request and push to `main` (the `preview` job in `.github/workflows/ci.yml`, together with `preview/tests/core.test.ts`). The checker installs TypeScript 5.9 and the Node 24 type definitions into a throwaway directory, so the repository itself stays dependency-free. The browser modules are checked separately so the legacy app outside this preview stays out of the browser check. To reproduce the check locally, install the same two packages in a development environment and run:

```sh
tsc --noEmit --target esnext --module preserve --moduleResolution bundler --resolveJsonModule --allowImportingTsExtensions --erasableSyntaxOnly --allowJs --checkJs false --skipLibCheck --types node preview/*.ts preview/tests/*.ts
tsc --noEmit --target esnext --module preserve --moduleResolution bundler --allowJs --checkJs --skipLibCheck --types node preview/assets/*.mjs
```

## What is in a snapshot

- HTML is pre-rendered in German and English. The first 12 cards, paging links, topic directories, calendar, preschool packs, localized metadata and individual pages work without client routing. Search, filters, collection and the direct print action use JavaScript. PNG links also work without scripts.
- The builder reuses the repository's media grammar, title fallback, English URL registry, weekly selector, calendar topic assignments and preschool package definitions. It checks matching taxonomy digests, unique IDs, translation availability and page order. A missing required preschool activity stops the build.
- The home page shows the first four activities from [the newest-first catalogue](../metadata/README.md#catalogue-order) under **Neu hinzugefügt** or **Recently added**. Each build refreshes the selection. IDs and optional timestamps do not determine the order. The four count towards the first 12 cards. The grid continues with the editorial picks and the remaining activities, skipping any already shown. Topic and category pages keep their existing order.
- Compact screens show all four thumbnail links in one row. **Details** expands them into cards with collection controls. Search and filters return one grid with matching recent activities first. The optional statistics choice appears inline after the new pictures on the home page. Opening it from the footer brings the choice into view.
- The weekly choice uses Berlin time and the repository's Monday 00:10 rule. Its schedule covers 13 weeks from the build. The dated popular selection stores six public IDs and no counts. Refresh that editorial snapshot separately when appropriate.
- The topic picker keeps a regular link to the topic directory as a fallback. The filter dialog previews the number of matches with the current search text. A reset keeps that text, and individual filter tags can be cleared.
- Multi-page previews support horizontal swipes, numbered buttons and a deep link such as `/en/detail?id=9876845#p2`. The PNG link follows the selected page. The print button prepares the entire activity.
- The search and collection files load on demand. Only the chosen sheet IDs and page indices are stored in session storage. Language changes keep the selection in the same tab. The limit is five physical sheets. An undo button restores the last removed sheet at its former position while the dialog remains open. No reactions, accounts or remote scripts are used. The one analytics piece is the legacy GoatCounter client ported as assets/analytics.mjs: consent-gated like js/goatcounter-simple.js, active only on the production host, it sends a single first-party GET to /count with nothing but the canonical path of the home, preschool or detail page being viewed. Contact and public legal links are explicit destinations. The one form is the detail page report: it posts the activity ID, page number and a fixed reason code to the existing /api/report endpoint, exactly like the live client.
- Printing loads the chosen full-resolution PNGs, measures the ink bounds in small strips, reserves the footer, decodes local QR images and calls the browser print dialog once. Each page has its own A4 orientation. A failed download cancels the entire job and exposes PNG links. A job of several pages can need more memory on older phones. Print dialog settings and supported orientations depend on the browser and printer.
- The preview includes no production catalogue or coloring media in Git. Its three responsive fox files are UI artwork. Print footers mirror the live site: brand identity, a scan prompt and the same dotted QR assets, whose payloads are the counted redirects https://ausmalwiese.de/q and https://ausmalwiese.de/en/q. The public thumbnails and print files remain provider-owned data.

## Portable Pages trial

Create a self-contained snapshot from the same authorized public input. This step only copies the allowlisted derivatives and writes files locally.

```sh
node preview/build.ts --content /path/to/public --out /tmp/aw-portable --with-media
node preview/tests/verify-build.ts /tmp/aw-portable
wrangler pages dev /tmp/aw-portable --ip 127.0.0.1 --port 8788 --compatibility-date 2026-08-08
```

Only the output folder is the Pages artifact. The sibling manifest, Node server, raw input and repository stay outside. Use an isolated working directory for the emulator so production project configuration is never used. The output supplies `_routes.json`, `_worker.js`, `_redirects` and `_headers`. The module only resolves the two detail route families and their legacy spellings. Static [Pages redirects](https://developers.cloudflare.com/pages/configuration/redirects/) cannot choose a file by the value of an incoming query parameter. The [Pages module](https://developers.cloudflare.com/pages/functions/advanced-mode/) checks exact IDs and asks the built-in asset binding for a pre-rendered page. Invalid or repeated IDs return a localized 404. Retired IDs redirect only when the target exists and the original ID is absent. Existing nonnumeric IDs and leading zeros survive.

This is a point-in-time preview. Subsequent public imports continue independently. Before any future public migration, design a content-only refresh path compatible with the importer, verify [Pages limits](https://developers.cloudflare.com/pages/platform/limits/), domain ownership, public URL aliases, current legal pages, sitemap and indexability. Test the final browser print dialog on real phones and printers. Keep test indexing protections in place until a separately approved release. No deploy command or credential is needed here.

## Review checklist

1. Check both home pages at 320, 390 and desktop widths. Match the four newest links to the start of the input catalogue. Toggle **Details** on a phone, save a sheet and return from a detail page. Verify 12 distinct cards before **Show more** and 36 after it. Check the first-visit statistics panel below the new pictures and reopen it from the footer in an isolated browser with external requests blocked.
2. Open More, pick Animals, then Dinosaurs and a picture. Go back and check the topic and count. Search for `einhoerner`, switch language, clear the search and show more. Try a zero-match filter combination and reset the filters without losing the search.
3. Save a two-page activity plus a three-page activity. Check the five-sheet boundary, reorder an individual sheet, remove and restore a sheet, change language and reopen the collection. Check the print button at 320 × 568 and in landscape. A horizontal swipe should change the page and PNG link. Vertical scrolling should leave the page number alone.
4. In a test browser intercept `window.print` before navigating. Verify one call per action, no PNG traffic before the click and unchanged sheet order. Exercise a failed PNG response and cancellation. Check a mixed-orientation PDF using the CSS page sizes.
5. Check every month and both preschool packs. Adding a pack to a nonempty selection should ask before replacing it. Direct pack printing should preserve the current selection.
6. Verify keyboard focus after search and dialog dismissal, zoom, missing results, absent IDs, static next-page links and the no-JavaScript PNG fallback.
