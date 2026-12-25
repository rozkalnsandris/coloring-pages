# Sitemap publisher handoff v1 — source only

## Ownership and purpose

This is a **non-executable source handoff**, not deployment configuration.
The machine-readable companion is
`deploy/sitemap-publication-handoff-v1.json`. It freezes the source-side
generator identity and required safety properties for a separate
`rozkalnsandris/RPi5_main` operator review. It does not grant host filesystem
authority or make consumer-provided paths or flags trusted RPi5 runtime inputs.

The Coloring Pages repository owns the deterministic read-only
`tools/coloring-pages-sitemap` generator. Its current source-side candidate Git **blob SHA-1** is
`4d49c43b95e459233c9a0bbb9d3429425762454e` (#755), replacing the previous source-side candidate `368986a0c44249c11b5a24c1fbbe331d167a3fd9` (English public slugs, 2026-12-25).
This change updates only the consumer-side advisory identity; it is not a host repin.
The candidate must be independently reviewed and checked by the host owner before use. A
later consumer change to this blob must force an explicit review/repin; merely
merging a new `coloring-pages/main` is not an authorization to adopt a
different generator. The normal generator writes XML only to stdout; the
`--verify-sitemap` mode reads a staged XML candidate and produces no file.

## Production boundary verified on 2026-10-09 (historical evidence)

- Canonical host data: `/srv/coloring-pages-content/public/catalog.json`.
- Proposed generated filename: `/srv/coloring-pages-content/public/sitemap.xml`.
- The already-deployed nginx exact route prefers that public file and otherwise
  serves the image-bundled static two-URL fallback.
- Existing Drive ingest operator source: `RPi5_main/ops/bin/coloring-pages-drive-ingest`.
- Existing advisory lock:
  `/srv/coloring-pages-content/state/drive-ingest/.lock` acquired using
  nonblocking exclusive `fcntl.flock` by the existing ingestion operator.
- At the observed checkpoint the catalogue contained 135 unique activities;
  `public/sitemap.xml` did not exist, and the public fallback had 2 URLs.

These are point-in-time observations, **not** trusted future authorization,
source pins, assumptions about the next catalogue, or a host write plan.
A publication operator must recheck fresh identities, bytes, device IDs,
health and runtime state within its own reviewed authorization.

## Required host-owned publication sequence

1. Select only host-owned fixed paths, one reviewed execution identity,
   an independently pinned generator blob and one fixed, approved public target.
   Reject unsafe symlinks/parents, wrong UID/GID/modes, changed device IDs and
   a missing or unsafe trusted lock inode. Do not obtain executable argv, host
   paths or write authority from this consumer-side JSON.
2. Exclude **all** catalogue writers and acquire the **same** existing
   Drive-ingest advisory lock, not a newly named lock. `flock` is advisory:
   taking this lock does **not** serialize writers which ignore it. Before
   activation, RPi5_main must prove every enabled importer/publication path
   respects this lock or separately arrange a reviewed quiescent state.
3. While exclusion remains in force, read the current catalogue as a validated
   regular file and freeze its **raw-byte** SHA-256. Validate the full catalogue,
   IDs, renderability and canonical URL set using the pinned generator with
   `--catalog` and `--expected-catalog-sha256`.
4. Stage the generated XML on the **same filesystem and destination directory**
   under a fixed, operator-owned, exclusive-create temporary name. Validate
   nonempty bounded bytes, strict UTF-8/XML parsing, URL count and **exact**
   byte equality using `--verify-sitemap` with the same catalogue hash.
   No dynamic path, shell command, provider secret or external network call
   is part of the generation step.
5. Still holding writer exclusion, immediately check the published catalogue
   raw-byte SHA-256 again, plus the staged candidate identity. If anything has
   drifted, **STOP before replacement**. Flush and `fsync` the staged bytes,
   atomically replace only the approved `public/sitemap.xml` using the
   reviewed same-filesystem operation, and `fsync` the directory as required
   by the operator's durability policy. A missing old sitemap uses the already
   present static fallback until publication; no automatic rewrite, unlink,
   rollback or cleanup follows an ambiguous post-mutation failure.
6. Verify local/public `/sitemap.xml` HTTP 200, cache policy, XML, expected
   URL count and exact URL-set match to the currently published catalogue.
   A sitemap submission to Google Search Console is **not** part of this
   authority. Future catalog changes require a separately approved freshness
   strategy; a one-time generated file is not automatically kept current.

## Explicit non-authority

This source handoff cannot install an RPi5 operator, mutate production
content, schedule recurring publication, restart a container/service, change
permissions, read secrets, change Cloudflare, or submit to Google Search
Console. The host owner must review an implementation and its negative/failure
tests in `RPi5_main` and seek a new **exact owner LIVE gate** for any
installation or publication. Existing `PUBLISH` approval covers only the
approved image/manifest ingest, never this sitemap write.

## Official references

- Google Search Central:
  https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- Linux advisory `flock` behavior:
  https://man7.org/linux/man-pages/man2/flock.2.html
- Python atomic file replacement:
  https://docs.python.org/3/library/os.html#os.replace

## Image sitemap extension (#659, source only)

Google Search Central documents the image sitemap namespace
`http://www.google.com/schemas/sitemap-image/1.1` and the limit of 1,000
images per landing URL. The candidate uses only `image:image/image:loc`
under each canonical activity URL. Static page URLs and ordering are unchanged.
The generator selects the same preview fields as `js/detail.js`: ordered
`pages[].preview` when present, otherwise the single `preview`. It never
adds the unused top-level multi-page alias, thumbnail, print PNG, private
original, or fabricated filename. Exact same-origin HTTPS preview URLs
are emitted from the allowlisted activity path, stable WebP names or full
SHA-256 content-addressed derivatives. Duplicates within one landing page
are removed in first-occurrence order; malformed selected previews fail the
entire candidate. Existing page count, raw-byte catalogue hash, XML byte
limit and byte-for-byte verification remain binding.

**Host compatibility gate:** RPi5_main source
`b25d4eef005ce5e64b05c0af84b151580ebe11f1` still vendors generator blob
`b9042eddb3beaab5f04c015e328d789b600ab5ca`. Its
`ops/bin/coloring-pages-sitemap-publish` validator requires exactly one
`loc` child per URL, so this extension is NOT compatible with the current
publisher validator. A separate RPi5_main review must update and repin the
vendored generator, independent XML validation (exact page and ordered image
sets, permitted namespace and limits), relevant cutover/upgrade contracts,
writer gate and installer/test pins. Preserve the same writer exclusion,
snapshot, stage/fsync/atomic replacement and failure policy. Demonstrate
freshness after subsequent approved catalogue updates using the existing
publisher integration; do not introduce a second publisher. No host adoption
or publication from this consumer merge.

Evidence baseline 2026-12-15: public sitemap 622 URLs, catalogue 611 activities,
0 image entries; eight public preview HTTP checks succeeded. Source importer,
catalogue schema and detail UI selection agree. Actual rendered detail
src/alt sample was unavailable through the web reader (EVIDENCE_MISSING);
anonymous HTTP success is not verified Googlebot-Image access or indexing.
Before host adoption verify actual representative rendered single/multi-page
previews against the live catalogue, including a content-addressed case if
present; STOP on contradiction. No current live catalogue is committed.

After separately authorized publication, verify public XML and exact page
and image parity against one catalogue snapshot, preview HTTP status/type,
robots access, and subsequent freshness. Separately observe Search Console
processing and available sanitized verified Googlebot-Image fetch evidence.
Compare final Web and Image impressions/clicks/CTR and Image landing-page
coverage for Germany and global, in equal 28- and 56-day windows before and
after publication. Prior global Image impressions 20→2, Germany 15→2,
clicks 0→0 (2026-10-18–11-14 vs 11-15–12-12) are low-volume evidence, not
causal attribution. Record sample landing page crawl/canonical freshness;
do not infer image indexing from page URL inspection. No mass submission,
ranking promise, or automatic GSC mutation.

References:
- https://developers.google.com/search/docs/crawling-indexing/sitemaps/image-sitemaps
- https://developers.google.com/search/docs/appearance/google-images
