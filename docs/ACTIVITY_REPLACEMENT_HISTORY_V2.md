# Composable activity replacement history (source-only v2)

Tracking: coloring-pages #676, parent #663. Frozen coloring-pages base
`3fbc9b08a667898a4c0f6bc6ae1168ec77f71234`; read-only RPi5_main base
`0359dffd537043a08fbf0c8f30e2200bbaa09392`. This is a joint acceptance
contract, not an installed writer, deployment, migration or release authorization.
Ordinary import remains new-ID-only. Existing publication, runtime and archive
authority are unchanged.

## Separation of evidence

* **Commit-time:** the existing writer job is immutable and independently
  checkable: exact approved manifest, request, old and candidate catalogue raw
  bytes, record, both copies of derived assets and the committed receipt. Verify
  the exact slot-only delta (and first-page aliases), predecessor old master /
  print / preview and the corresponding immutable public/private media. Historical
  snapshots need not equal a later catalogue. A job without an exact commit
  receipt is unresolved, including a failure after the catalogue rename.
* **Per slot:** keys are (activity ID, one-based page index, print SHA-256).
  The stable path is the unique root, versioned predecessors must be committed,
  and each predecessor has at most one successor. Reject fork, cycle, missing
  predecessor, orphan identity/job files, wrong alias, and rollback to stable or
  to a historical version. Historical slot reads remain valid for old receipts;
  the current catalogue must instead point at the unique committed tip.
* **Per request:** v2 explicitly uses `staging/<request-id>/`, never singleton
  v1 staging. The reservation continues to use the exact existing-inode flock
  and active -> terminal retained layout from the byte-exact v1 fixtures.
  Plan, confirmation and start bind the trusted prefix SHA-256 as well as the
  request and source. Old registries are retained as private snapshots. No-change
  retains the same complete dispatch/terminal chain but creates no writer job.
  Unresolved, orphan, mixed-layout, replayed or foreign requests block dispatch.

Each retained v2 request has exactly the input and output filenames defined in
`tools/coloring_pages_replacement_history_v2.py`, its two ADMIN files, matching
staged manifest and prepared inbox bytes, and exact six-phase reservation
history. The v2 verifier checks this coverage, original approved identities,
actual PNG/WebP derivation, immutable receipt, old and result catalogue
transition, registry snapshots, sitemap receipt and recorded response/order
identities. It does **not** substitute a reconstructed response hash for an
independent HTTP/browser observation. The counterpart still owns that gate.

The empty prefix is SHA-256 of canonical JSON `[]`. Every released request
extends the previous prefix with SHA-256 of canonical JSON
`[previous, token, identity]` where identity is the object
`{terminal_sha256, files, history_sha256}`. `terminal_sha256` hashes the
canonical RELEASED reservation record including its newline;
`files` maps every stage filename to SHA-256 of its raw bytes;
`history_sha256` hashes the canonical sorted list of
`[[activity,index,print_sha256], intent_sha256]` for the committed job prefix.
All other canonical JSON uses the existing publication canonicalizer (no
newline). Each plan names the preceding digest; exactly one chain from empty
must consume all terminal requests and all writer jobs. The independent
coordinator must supply the *expected* predecessor checkpoint from already
accepted, durable evidence, not derive authorization from untrusted staged
input or silently accept a shorter chain. Whole-store rollback detection
requires that independently retained checkpoint; hashes alone cannot detect
simultaneous replacement of the entire trusted store and its checkpoint.

Bounds: at most 64 total dispatch requests (including no-change), at most 64
writer jobs, 512 MiB writer history validation reads (including future job
reservation), another independently limited 512 MiB retained-evidence read
budget, existing per-file/catalogue/plan/media limits. There is no automatic
pruning, cleanup, retry, rollback, v1 conversion or compaction. Crossing a
bound fails closed. These limits are isolated-fixture limits, not a production
retention policy.

## Exact counterpart gate (separate source PR)

RPi5_main baseline has single-request assumptions in
`ops/lib/coloring_pages_replacement_execution_v1.py` (blob
`dc7ee2ba690032b6d46e5e37abd0f9d71a1ed6cb`),
`ops/lib/coloring_pages_replacement_retained_v1.py` (blob
`ebeb69a58830a69539334038b2ee5cbfc7150a76`) and
`ops/lib/coloring_pages_replacement_lifecycle_v1.py` (blob
`761812a69005e78f44d8eaa3c93e1dcc3dca0ac1`). The existing v1 worker entry
remains single-request, with no silent protocol upgrade. The altered writer
and dispatch source identities are **not** compatible with the old exact
RPi5 source aggregate until the counterpart is reviewed and explicitly pinned.

The v2 adapter must call `execute_fixture_v2` with independently proven
binding, plan and worker SHA-256, exact eligible ID and expected prefix SHA-256.
`source_identity(v2=True)` includes all v1 worker/helper source and the new
v2 verifier; counterpart fixtures retain their exact pinned reservation and
publication source. The counterpart must independently resolve and record the
accepted coloring-pages commit, each source blob and raw hash, aggregate
worker identity, its own exact executor/generator/participant source identity,
and explicit v2 adapter version. Source hashes are not runtime inventory proof.

Required acceptance in that separate PR:
1. Independently validate the same ordered prefix and current tip identities
   (not merely import the worker's verifier). Bind the checkpoint to durable
   accepted terminal evidence and preserve it in serialized backup/restore.
   Require exact prior stage/archive/registry/manifest/job inventory; reject
   missing/no-change/forked/orphan/partial evidence and stale checkpoint.
2. Run the actual source-pinned worker in independent processes holding the
   same existing publication lock. Replacement -> actual ordinary new-ID
   import and guarded metadata edit -> replacement of same/different slot
   and activity -> no-change; retain unchanged bytes and unrelated metadata.
   Independently verify real detail, print, ZIP and sitemap consumers at each
   commit; preserve #1653 positive and failure tests.
3. Validate current live + archive inventory independently: archived activity
   has the exact saved entry and preserved media/records with exclusive
   lifecycle phase, restored entry must agree with live pointers; archive
   and restore must preserve history and tip. Validate snapshots at their
   individual commit time, never require them to equal the present catalogue,
   metadata, registries or sitemap. Reject ambiguous archive, unauthorized
   pointer changes, missing evidence and replay. Serialize backup and restore
   with the same lock, verify exact inventory/modes/bytes and trusted prefix
   after restore. A worker currently refuses a missing current history activity
   rather than infer archive authority, and refuses a target with an archive
   record; any future admission of such states needs the independently reviewed
   lifecycle contract.
4. Keep v1 fixture coverage and pins intact until explicit new fixture pins;
   no production installation/repin/real backup/host operation. Source-only
   tests that construct terminal records establish local verifier behavior,
   **not** the real counterpart lifecycle/public-consumer release gate.

Both exact-head source reviews and CI are required; neither this PR nor a local
fixture pass grants counterpart source write, merge, LIVE or runtime enablement.

Candidate raw source pins for this initial v2 protocol:
`coloring_pages_replacement_writer.py` = `6b9cebce5b88311be1708424d72608a5d59414e7faf866838581d30739ff3384`;
`coloring_pages_replacement_dispatch.py` = `cc4c73d18a1d5d25fb6eefabdac2cc5cfc77db3c3636b77962863cad69c119e1`;
`coloring_pages_replacement_history_v2.py` = `bb21c2b297e0a057cf452c1d3d202bd550752a2e7e36aa1f20486a238c225cc9`.
Candidate aggregate `source_identity(v2=True)` =
`b0e00440d091d3f49a56f0c90ac4b6c57c56da3a7a38f7337f8f4205dbe8f7d4`.
Recompute against the final reviewed commit; these are not an installed-runtime
pin and must not overwrite v1 or production pins.
