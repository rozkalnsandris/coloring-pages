# English launch plan — PR #682

Status: plan only, prepared 2026-12-22. Nothing in this document authorizes a
merge, a deploy, a host change or a Cloudflare change. Each gate below needs
the owner's separate, explicit go-ahead for that gate.

Application state at planning time: PR #682, branch `english-public-pages`,
head `e88ecfe`, Draft, CI 11 PASS + publish skipped. English scope: `/en/`
pages from the German templates, 589 shared/bound activities, 56 activities
kept out, hero illustration kept as is (owner decision 2026-12-22).

## Gate 0 — Owner decisions before any LIVE step

ACCEPTED by the owner on 2026-12-22: the interim replacement rule (item 1),
the launch order host-gates-first (item 2), and the owner performs the
physical QR scan (item 3). Gate 0 is closed; steps 1–4 still each need
their own owner go-ahead before any LIVE or host mutation.

1. Accept the interim replacement rule: until preview-bound invalidation
   exists for the 495 shared-title activities, every artwork replacement in
   ADMIN is checked manually against the English list before publication
   (does the new artwork contain German words, letters or instructions? If
   yes, the activity leaves the English catalogue until an English variant
   exists). Alternate-media `translations.en` support in publisher/ADMIN is
   a later phase and is NOT required for this launch.
2. Choose the launch order: host gates first (steps 1–3, invisible to
   visitors), application merge last (step 4). Recommended.
3. Confirm who performs the physical QR scan in step 3 (owner, printed A4
   sheet, phone camera).

## Step 1 — RPi5 sitemap publisher adopts the English generator

Repo: `rozkalnsandris/RPi5_main`. Source-only PR, then the normal reviewed
deploy for that repo. No catalogue or content changes.

- The PR #682 generator blob is
  `800e6870edfaf9617c9b695de90e70638fa46743`
  (`tools/coloring-pages-sitemap` in coloring-pages).
- Update the pins that name the candidate generator
  (`ops/lib/coloring_pages_sitemap_candidate_v1.py` and the replacement
  publication modules that carry `CANDIDATE_GENERATOR_BLOB`, currently
  `9dc4ff2d144bb318a989e54f6a0d5f7de7bed8c4`) after reviewing the generator
  diff (English static routes + English detail URLs for records with a
  published `translations.en` title). The vendored publisher generator in
  `ops/bin/coloring-pages-sitemap-publish` (currently pinned to its own
  `8865756…` blob) is reviewed separately; repin only if the vendored copy
  is replaced by the new generator.
- Deploy with the existing admin deploy script; verify service health and
  that a dry candidate sitemap built from the live catalogue contains the
  11 `/en/` routes and no German-route regressions.
- Rollback: redeploy the previous RPi5_main release; the old generator
  simply omits `/en/` routes.

## Step 2 — GoatCounter receiver accepts the English paths

Repo: `rozkalnsandris/RPi5_main`, file
`scripts/ausmalwiese_goatcounter_origin_v1.py`.

- Add the English routes to `FINAL_ROUTES` so the origin receiver accepts
  them: `/en/` and `/en/index.html` (home), `/en/kita`, `/en/kita/herbst`,
  and the `/en/` category landings, mapping to the same path the consent
  client sends (`/en/`, `/en/kita`, `/en/kita/herbst`, …).
- If English preschool counts should appear in the ADMIN origin report,
  extend `KITA_PUBLIC_PATHS` in `ops/bin/coloring-pages-admin-publish`
  with `/en/kita` and `/en/kita/herbst` in the same PR; otherwise counts
  exist in GoatCounter but are not broken out in the report.
- Deploy and restart only the GoatCounter origin services. Verify with a
  consented test visit after step 4: the English home and preschool paths
  appear in the statistics; German paths unchanged.
- Rollback: redeploy the previous release; English paths are dropped
  silently again (no data loss beyond uncounted visits).

## Step 3 — Stats worker and the `/en/q` route (Cloudflare)

Source: PR #682 already contains the worker change and the updated
exact-source deploy guard (`deploy/stats-worker-exact-source-v2.json`,
worker blob `a467b66f741ef2b258bfbf6b137b1b190134773c`).

- Deploy the stats worker through the existing owner-gated operator flow
  in `docs/STATS_WORKER_EXACT_SOURCE_DEPLOY_V1.md`. No D1 schema change:
  `/en/q` uses the same `daily_print_qr_scans` aggregate.
- Register exactly one new route: `ausmalwiese.de/en/q` on the existing
  stats worker. No DNS, Access, WAF or other route changes.
- Verify read-only: `HEAD https://ausmalwiese.de/en/q` returns 302 to
  `https://ausmalwiese.de/en/` without counting; one `GET` returns the same
  302 and increments the aggregate by one; `/q` behaviour unchanged.
- Physical acceptance: print one English sheet at 100% A4, scan the QR
  with a phone, confirm it lands on `https://ausmalwiese.de/en/`.
- Rollback: remove the `/en/q` route and redeploy the previous worker
  version; printed English QRs then 404, German `/q` is unaffected.

## Step 4 — Application merge and auto-LIVE (owner MERGE gate)

- Recheck PR #682: final head, CI all green, Draft → Ready by owner
  decision, then the owner issues the exact merge instruction for this PR
  in the repo's required form: `MERGE coloring-pages #682 HEAD=<final-head-sha>`. The merge triggers the existing bounded SIMPLE-DEPLOY auto-LIVE.
- Post-deploy verification (read-only, public):
  - `https://ausmalwiese.de/en/` loads; language switch DE↔EN keeps page,
    activity ID, sheet, filters and fragment.
  - Mobile calendar on `/en/kalender.html` renders activities (the fixed
    race), at phone width, no horizontal overflow.
  - One shared activity detail + print: English title, A4 print footer
    with the `/en/q` QR and `ausmalwiese.de/en/`.
  - One kept-out activity (e.g. from the 56) is absent in English and
    present in German.
  - `https://ausmalwiese.de/sitemap.xml` contains the `/en/` routes once
    the step-1 publisher has regenerated it.
  - German pages, catalogue count and ADMIN publishing unchanged.
- Rollback: revert the merge on `main` and let the same bounded deploy
  restore the previous image; `/en/` routes return 404, German site is
  unaffected. Sitemap/worker host changes can stay or be rolled back
  independently.

## After launch (not launch blockers)

- Publisher/ADMIN alternate-media variants (`translations.en` with
  distinct thumb/preview/print) and automatic invalidation of the 495
  shared titles when artwork is replaced.
- English artwork for the 56 kept-out activities, the Y worksheet spelling
  review (`6338788`), the autumn pack H worksheet (`1481910`) and the
  `lapsa-003` print path — each lands through the normal catalogue flow
  once ready.
- Optional: separate English domain, as documented in
  `docs/PROJECT_PLAN.md`; needs its own owner decision.
