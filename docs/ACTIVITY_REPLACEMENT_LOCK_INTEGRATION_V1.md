# Activity replacement: shared publication lock and trusted operator integration v1

Status: proposed source contract for #670 (parent #663). **No runtime capability, deployment, host action or media mutation is authorized or implemented by this document.** The isolated core from #668 / PR #669 remains unshipped. Activation is STOP until all dependent gates below pass. This contract selects a candidate protocol for future implementation; it does not assert that the current host satisfies it. On review and merge, it refines the proposed host-owned-lock language in ACTIVITY_PAGE_REPLACEMENT_V1.md for this separate replacement operation only. Ordinary import is unchanged.

## 1. Frozen source evidence and limits

- Coloring Pages main: `b38e706066addb505d59fd1ad25bf22ea373fbdc`. [Replacement contract](ACTIVITY_PAGE_REPLACEMENT_V1.md), [isolated writer core](ACTIVITY_REPLACEMENT_WRITER_CORE_V1.md), [reader contract](ACTIVITY_MEDIA_READERS_V1.md), [runtime contract](../deploy/importer-runtime.json), [writer](../tools/coloring_pages_replacement_writer.py), [synthetic tests](../tests/test_activity_replacement_writer.py). The core refuses the production root, owns its flock in an isolated fixture, has no CLI and is not copied into the image. Existing importer and Dockerfile remain unchanged.
- RPi5_main source: `1da15e8bd1e930b715ae11bdc07324f311334759`. The following paths refer to that immutable GitHub revision. This is a focused source inventory, not installed-runtime evidence or an exhaustive inventory of host-local scripts, timers, mounts, filesystem semantics or permissions. Recheck relevant sources and actual deployment separately before activation.

| Surface (RPi5_main paths) | Source evidence and required integration gate |
| --- | --- |
| [ADMIN operator](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/ops/bin/coloring-pages-admin-publish) | PUBLISH_LOCK (line 50); acquire_catalog_lock (1722); write_catalog (1759); docker_prefix and run_tool (around 1980–2009); run_job (2327); category/topic/link managers (3274–3302), metadata edit (3332), archive (3398), restore (3455), permanent delete (3506). These acquire the common nonblocking exclusive flock. ADMIN uses a separately opened handle, not a descriptor passed into the importer. The observed open calls do not by themselves prove no-follow/owner/mode/inode validation for every acquisition. Future guard must cover every mutation entrypoint and validate before any permanent mutation. Existing permanent delete refuses indexed inbox files; do not broaden its inventory. |
| [Drive ingest](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/ops/bin/coloring-pages-drive-ingest) | LOCK_PATH; acquire_lock (856); main (1015) holds common lock through receipt/import verification. Existing partial/receipt checks are for new ingest, not replacement. Docker child is invoked with fixed mount and existing operator identity. Post-ingest sitemap refresh is explicitly after lock release and best effort. Preserve normal semantics outside replacement. |
| [Sitemap publisher](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/ops/bin/coloring-pages-sitemap-publish) | locked (124), process (276–350): opens fixed lock no-follow, checks owner/mode and inode, obtains own exclusive lock, verifies exact catalogue and prior sitemap digest, candidate and HTTP, then atomic sitemap replace. Its current generator pin is 8865756682465d8dd2f0831e0e8479be310facb7; no pin update here. Existing ADMIN sitemap_best_effort and Drive refresh cannot substitute for replacement verification. [Writer gate](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/ops/bin/ausmalwiese-sitemap-writer-gate) validates lock availability, not a durable reservation. |
| Historical guarded catalogue/sitemap operations | [catalog-hide](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/ops/bin/ausmalwiese-catalog-hide), [alphabet hide](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/ops/bin/ausmalwiese-catalog-hide-alphabet-nr-20261021), [stale-sitemap hide](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/ops/bin/ausmalwiese-catalog-hide-alphabet-nr-stale-sitemap-20261021): guard takes same lock; process performs catalogue and/or sitemap replace. These are historical source capabilities, not proof of installation. Each must participate in the future reservation guard or be proven unavailable for concurrent execution before activation. |
| Taxonomy and classification maintenance | [classification apply](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/scripts/ausmalwiese_catalog_classification_apply_v1.py) acquire_lock / execute_apply (428/473); [projection](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/scripts/ausmalwiese_category_topic_public_projection_v1.py) (237/291); [taxonomy expansion](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/scripts/ausmalwiese_taxonomy_expansion_apply_v1.py) (519/632); [bulk links](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/scripts/ausmalwiese-category-topic-links-bulk-v1.py) apply (197). Each uses the same fixed publication lock and can change bound catalogue/registry/projection state. Guard or prove exclusion before activation. |
| Backup/restore | [backup core](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/ops/bin/rpi5-backup), [serialized wrapper](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/ops/bin/rpi5-backup-serialized), [ownership contract](https://github.com/rozkalnsandris/RPi5_main/blob/1da15e8bd1e930b715ae11bdc07324f311334759/docs/V10_BACKUP_OWNERSHIP_CONTRACT.md). The observed backup lock is /run/lock/rpi5-backup.lock, not the publication lock. No proof here of consistent coverage of catalogue, all historical media, originals, inbox, archive, private ledger and reservations. Backup/restore consistency and lock ordering remain blocking; do not claim a backup exists or modify backup tooling in this slice. |

Host lock path is /srv/coloring-pages-content/state/drive-ingest/.lock. The importer runtime permits an immutable digest, network none, read-only container root, existing content bind mount, existing operator UID/GID, dropped capabilities, no-new-privileges and existing bounded tmpfs. Docker daemon, socket, arbitrary mounts, extra permissions and privileged mode are outside this contract. The exact local filesystem, namespace mapping, device/inode identity, lock mode/ownership, ancestor trust and installed participants are **unproven**. In particular direct invocation of old tools, derivative regeneration, migration/restore scripts and manually authorized catalogue writers must be audited for exclusion/participation. A source tree search is not proof of runtime inventory.

## 2. Protocol decision and safety model

Linux flock locks are associated with the open file description, not with a pathname or PID. Independently opening the same inode does not transfer a lock: a second exclusive nonblocking acquisition can fail even in the same process. A duplicated/inherited descriptor can refer to the same lock, but arbitrary host descriptors are not proven to cross the Docker client/daemon/container boundary. A bind mount exposes filesystem objects, not a host open file description. The current reviewed invocation has no supported descriptor handoff. The Python subprocess timeout describes the direct child; killing the Docker CLI is not proof the container and its descendants ceased mutating. See the primary documentation below.

**Select writer-owned exclusive flock on the same inode, with a durable, exclusive host-coordinated reservation spanning the entire operation.** Reject host-owned-lock assertion/transfer for the existing runtime; no nested acquisition, release-and-assume-ownership, PID check, boolean, token-only lock proof, host descriptor forwarding assumption, Docker socket mount or privilege change. Host and writer independently acquire the same lock in distinct phases. Each mutating phase has its own actual lock. A persisted reservation is a protocol exclusion mechanism, never a substitute for kernel lock ownership. No permanent mutation may occur during a lock gap. All potentially concurrent writers must honor the reservation under the same kernel lock, including old maintenance executors and sitemap writers, or be proven excluded. Existing source does not yet implement this universal guard; runtime stays disabled.

This intentionally trades availability for safety: an unresolved reservation blocks unrelated publication/catalogue/taxonomy/lifecycle/sitemap writes. It must not be silently cleared on timeout, process exit, expired token, reboot or owner session change. This is a future design requirement, not authority to change permissions, install a guard or block any existing production workflow now. If the inventory cannot prove complete participation or exclusion, STOP before activation; do not substitute a weaker two-lock design.

Use a fixed private reservation location under the existing replacement state directory, with a strict bounded schema to be frozen in the future adapter PR. One active reservation at a time; durable append-only transition evidence, atomically updated current pointer under the common lock, owner/mode/regular-file/no-symlink validation and file+directory fsync. No creation/replacement of the lock inode by a worker. Private staging and reservation roots must be within existing trusted boundaries; no client-supplied paths. Validate the existing fixed path and opened inode before and after acquisition and before each commit; use trusted ancestor directories and verify inode and ownership/mode. All participants acquire independently using LOCK_EX|LOCK_NB on the same existing lock. No lock is held while waiting for another process that must acquire it. A failed lock acquisition permits no mutation, no automatic retry.

## 3. Exact phase order and binding

The following is normative for the proposed adapter. No existing endpoint, tool or marker implements it today.

1. **Prepare (private only).** Use existing protected owner authentication, Origin/Fetch Metadata/CSRF, upload limits and pinned print-master validation. Bind the server-generated request ID, exact old catalogue raw SHA-256/strong ETag, exact activity ID and index, complete slot identity and old source/print/preview bytes and sizes, prepared master bytes/hash/size, taxonomy and eligibility evidence. Preview both old and new and bind explicit owner confirmation to those exact bytes. Static editorial IDs and coupled worksheets are excluded unless separately reviewed eligibility is proven. No ordinary PUBLISH route, existing-ID import bypass, arbitrary path, token as authority or client-selected eligible set.
2. **Reserve (host, under flock).** Reauthenticate confirm and revalidate all bindings and fixed staging ownership, exact immutable image digest and capability, old catalogue/slot/registries, previous job/receipt status and absence of conflicting reservation. Durable reservation must bind exact request, approved raw manifest hash, prepared identity, target, old catalogue digest, exact pinned executor identity and phase; record once-only dispatch intent before a container can start. Staged input and manifest must be fixed, verified and durable. The future implementation must prove no second dispatcher can launch the same request; an unresolved dispatch intent is never replayed. Close the host lock only after durable reservation and staging. No public media/catalogue mutation in this handoff. An independently acquired contender must refuse on reservation. Stale or invalid request before reservation: reject without permanent mutation.
3. **Execute (writer, under flock).** Launch exactly the approved immutable, networkless container via trusted operator, fixed args/mount and existing identity, without the host holding a conflicting flock. The container acquires the common inode itself before reading authoritative state for mutation. Prove matching reservation, dispatch phase, exact request and raw manifest hash, approved eligibility, staged PNG and all old identities/registry digests. The hash and eligibility values are trusted internal inputs derived from the verified owner confirmation, not authentication. Recheck private job history, archive exclusion, immutable media identities and actual source bytes; ensure the current version record belongs to a valid committed prior request, not merely a prepared record. Recheck lock identity, stage and old state immediately before mutation/rename. No-change must revalidate all affected state including original/staged bytes and old media after derivation, with no new writer intent or media mutation; the host reservation records only the operation outcome. Bound parsing, request-history checks and retained identity work; no unbounded directory scan. Persist immutable intent before permanent candidate bytes, write and fsync new assets and identity record without overwrite, verify exact allowed pointer diff, raw catalogue SHA and lock, atomically rename catalogue once, fsync directory, persist local commit receipt. Retain all old bytes and evidence. Close lock only after local outcome/receipt or failure evidence. Neither local committed nor process exit proves public success.
4. **Reconcile (host, under independently acquired flock).** Confirm exact container termination, no running child capable of mutation, exact reservation and writer receipt, old/new raw catalogue hashes, immutable records and actual retained/new files. For no-change require unchanged catalogue/identities and no writer intent. For commit require current catalogue exactly the receipt's candidate digest; any other digest, stale/malformed evidence, inconsistent paths, timeout, lost response or unproven termination is STOP, not a success or re-dispatch. Record verified local result/phase durably. While reservation is active other mutation paths remain excluded. Release lock for sitemap executor only after exact next phase is durably bound.
5. **Sitemap and public verification.** The separately reviewed sitemap executor acquires its own actual flock, validates the same reservation's exact verification phase and committed catalogue digest, exact prior sitemap and compatible generator/operator pins, then generates and verifies the candidate, atomically publishes and verifies exact public XML. A CHECK/APPLY split must revalidate the same digest and reservation at each acquisition; the candidate must not silently switch to a newer catalogue. Existing best-effort refresh is insufficient. No nested lock, no generic sitemap bypass; until a reviewed compatible executor/enable status is proven, activation remains STOP. If sitemap publication is intentionally disabled, require an explicit reviewed policy defining the terminal verification contract before activation, not an implicit success. Host verifies exact public catalogue, current preview/print/thumb and previous URLs/bytes, detail/print/ZIP readers and private source, with reservation still excluding all mutations. Final reacquisition verifies same catalogue, media and sitemap identities and exact prior transitions, persists terminal verified outcome, and releases the reservation through one reviewed durable terminal transition. No deletion of retained history. No success on stale/unavailable HTTP or unverified sitemap.
6. **Failure and reconciliation.** Any dispatch ambiguity, process/container death, lost lock identity, competing writer, failed commit/fsync/receipt/public check or unresolved reservation becomes STOP. Preserve evidence and all bytes; no restart, retry, rollback, forced lock removal, container kill, cleanup or alternate mutation. If process death releases flock, reservation still blocks all other writers; prove exact process/container termination and catalogue/receipt identities before even proposing a separate owner-authorized recovery. If no reservation was durably created and no dispatch/content mutation happened, a rejected request is not a committed operation. A stale/partial reservation itself is ambiguous, not permission to clear it. Read-only reconciliation distinguishes old catalogue, exact new catalogue and unknown; an exact repeated confirmation reads the existing outcome, never executes again. Explicitly document bounded retention and manual recovery gates in future lifecycle work.

Private reservation state must not enter the public catalogue, HTTP media or logs containing credentials. Existing auth and permission boundaries remain unchanged. No source contract can grant an operator/host extra authority. The reservation protocol must be reviewed together across both repos before any runtime shipping; partial rollout cannot safely enable replacement.

## 4. Synthetic acceptance matrix (future gated source/isolated integration)

All cases use temporary roots, artificial data and exact test fixtures; no production host, content or mutation. Unit tests alone cannot establish cross-container lock identity. For container cases require a separately approved isolated CI or fixture environment with the existing constrained runtime model. Report exact test source, image, mount/UID/GID, process and fixture evidence; never infer LIVE.

| Test family | Required observation |
| --- | --- |
| Lock identity and exclusion | Independent host process and writer container see same fixed regular lock inode/device on supported filesystem, correct ownership/mode and trusted ancestors; each cannot obtain exclusive flock while the other holds it. Test all ADMIN mutation families, Drive ingest, sitemap, maintenance/classification/taxonomy and any restore/regeneration participants. Missing path, symlink, swapped inode, unsupported filesystem, mismatched mapping or unknown writer fails closed. |
| Reservation exclusion | With host lock released between phases, independent contender can acquire flock but cannot mutate because reservation is active; reservation owner may advance only the exact expected phase under lock. Test corrupt/missing transition evidence, wrong request/image/manifest, concurrent reservation, duplicate dispatch and old unguarded entrypoint (must be excluded, not silently allowed). |
| Process lifetime | CLI timeout/disconnect, host parent exit, writer exit before acquisition/during writes/after rename, container still alive after CLI death, daemon interruption and reboot-equivalent fixture. No success from client exit; active reservation persists and other writers refuse, even after kernel lock releases; no automatic recovery. |
| Request and staging | Stale ETag, exact slot/registry/eligibility mismatch, invalid PNG, wrong owner confirmation, symlink/path substitution, prepared-byte or old-file drift, no-change after derivation, record tied to uncommitted request. No permanent writes on invalid preconditions; no duplicate execution. |
| Commit/failure | First/middle/last of 2/3/12 pages, stable and versioned repeated slots, leading-zero ID; fault injection before intent, during staging/install, before/at/after rename, directory fsync and receipt. Preserve all unrelated and old media/metadata; no public pointer to missing bytes. Distinguish no-change, precommit STOP and possibly committed STOP. |
| Public/sitemap | Same exact committed catalogue digest across phases, compatible pinned generator, expected prior sitemap, ordered new preview paths, old URLs unchanged, fresh detail/print/ZIP/gallery; inject intervening drift, sitemap CHECK/APPLY contention, HTTP failure and pin mismatch. No successful result or retry on drift. |
| Lifecycle and backup | Archive/restore preserves exact versioned pointers, ID reservations, private records and all historical bytes; destructive delete refuses any revised history before mutation; complete consistent backup and restore fixture covers catalogue, retained media, originals, inbox, archives, ledger and reservation state. No live cleanup or retention expansion. |
| Regression and authority | Ordinary import duplicate-ID rejection, new import and metadata editing, auth/Origin/CSRF, capability disabled before reviewed integration, no generic PUBLISH replacement, no extra privileges or client path/lock assertion, mobile/desktop before/after confirmation in later UI issue. |

## 5. Residual acceptance and dependent scopes

#668 is closed and merged, but only the unshipped slice was delivered. Its 17 synthetic test methods cover middle/repeated version, first aliases, last of 12, real independent-process flock contention, stale identity/symlink, failure after intent, production-root refusal, bad preconditions, invalid PNG, archived/unapproved, wrong alias/slot, collision, prior receipt/private record, lock inode drift, final catalogue drift, postcommit failure and normal duplicate-import refusal. This inventory is not a new execution result. It does not establish a container/host protocol, all failure boundaries, complete prior committed-record binding, no-change revalidation after derivation or bounded history processing. Those and lifecycle/backup/sitemap/public acceptance remain explicit follow-up gates.

Proposed sequence, no additional issues created or authority granted:
1. Coloring Pages source-only hardening: complete remaining core identity/no-change/receipt/size/history bounds and synthetic failure matrix; review exact API and immutable staging/record schema. Keep production root refusal and no shipped adapter.
2. Cross-repo reviewed reservation/lock integration design-to-source slices: freeze exact reservation transitions and participants; implement guard coverage and synthetic process/container proofs in separately scoped PRs. Audit all direct maintenance and host entrypoints; resolve filesystem and trust assumptions without permission widening. Preserve current ordinary publishing outside an active reservation. Keep capability disabled until coordinated proof.
3. Lifecycle/backup/restore guard and sitemap/public verification source contracts and implementations in bounded separate issues; prove complete retained-version preservation, refusal of destructive delete, consistent snapshot, correct lock order and reviewed pin compatibility. No new retention/deletion authority.
4. Protected ADMIN prepare/confirm/job UI and separately reviewed immutable runtime adapter/image integration, with exact capability and synthetic end-to-end/mobile QA. Shipping, repin, rollout, service changes and actual content replacement require separate explicit authorization and fresh runtime evidence. No automatic LIVE from this docs-only PR.

Before activation, require fresh deployed image/operator/guard/pin identities, actual lock inode/filesystem/permission and participant inventory, independently proven isolated cross-container tests, exact lifecycle/backup and sitemap readiness, storage bounds, verified public consumers and an explicit owner decision. Missing proof is STOP, not a runtime workaround. The chosen design is conditional and may need a new reviewed contract if any prerequisite is infeasible.

## Primary platform references

- [Linux flock(2)](https://man7.org/linux/man-pages/man2/flock.2.html), DESCRIPTION: advisory locks, independent open file descriptions and release semantics.
- [Docker bind mounts](https://docs.docker.com/engine/storage/bind-mounts/): host filesystem objects mounted into container; daemon-host and write-access considerations. [docker container run](https://docs.docker.com/reference/cli/docker/container/run/): client invocation, container lifecycle and mount/security options. These do not establish host descriptor transfer.
- [Python subprocess](https://docs.python.org/3/library/subprocess.html#subprocess.run): direct-child timeout semantics; not evidence of termination of a daemon-created container.


## #674 coordinated actual-image writer — source acceptance and remaining rollout

This is the coloring-pages half of the single coordinated #663 integration. The
new unshipped `tools/coloring_pages_replacement_dispatch.py` is an explicit
fixture-only function, not an installed CLI or image input. It uses the actual
RPi5 reservation/store and publication validation source from
`RPi5_main@a39725bd3fec30ba2fa4ff97e39009956c6f0de2`, copied byte-for-byte into
`tests/fixtures/rpi5-replacement/` for offline CI. These are source fixtures,
not new production modules or a second barrier.

| Exact counterpart module | Git blob | Raw SHA-256 |
| --- | --- | --- |
| `ops/lib/coloring_pages_replacement_reservation_v1.py` | `6cc4597f54ae387eaa1ad4eb87a2037f854dd3bc` | `8312d6917f4330a572ac7a1476d2478324d7b855dc1c102822feca83f1544955` |
| `ops/lib/coloring_pages_replacement_publication_v1.py` | `9597fa741b314a8deb214615ec4b528afc0aaa06` | `e350e9ace130d722a7938c917edb29ca5365d5117f20db4940a37e4f5a91fe44` |

Interface: `execute_fixture(root, expected_binding=..., expected_plan_sha256=...,
expected_writer_sha256=..., eligible_ids=...)`. The caller must compute/pin the
expected coordinator executor and complete writer source identity independently;
`source_identity()` is the SHA-256 of the canonical compact ASCII JSON map
(sorted keys, no trailing newline) of filenames to raw SHA-256 for the
adapter, writer, importer, print-master, category/topic helpers and exact two
counterpart protocol modules. Use the reviewed source identities, not an
untrusted manifest-selected path or hash. Pillow/runtime identity remains a
separate compatibility/rollout gate.

The worker accepts only the existing private temporary fixture root, opens
the same existing lock independently with the pinned reservation locked_store,
and requires the full RESERVED -> DISPATCH_INTENT chain plus exact inventory,
plan, confirmation, manifest, ADMIN staging, old catalogue/slots, all retained
old media and prepared bytes. The coordinator must release its flock before
starting the worker. The existing worker-start.json is created once with
exclusive creation/fsync; it prevents replay even for NO_CHANGE or a failure
before a writer job exists. It is not a second reservation. The core runs
under that independently held flock and revalidates the bound evidence at
its existing intent/commit checks. The old unbound isolated entry refuses
the shared namespace. The worker preserves the existing receipt shapes
COMMITTED_LOCAL_ONLY + catalogue digest or NO_CHANGE, writes the existing
worker-result.json, never advances/release the reservation, and leaves
failure evidence untouched. The frozen coordinator's single-execution/empty
prior history limitation remains; standalone writer history regression tests
continue to cover repeated versions.

Local source tests use real PNG preparation/derivatives, first/middle/last of
2/3/12 page sets, old immutable bytes, unchanged other slots and metadata,
cover updates, independent processes, actual reservation transitions, no-change
receipt/replay, contention, stale inputs and partial/commit-drift failures.
They use synthetic participant attestations and publication-plan bytes;
they do not prove installed participants, actual sitemap generation, browser
QA, lifecycle or backup integration with the real writer.

### Consolidated remaining acceptance / rollout checklist

1. **One dependent RPi5_main source PR:** replace its fake fixture_derivatives
   and child_commit worker with this actual pinned worker; compute/pin the
   aggregate source identity (including actual dependency identities) in
   confirmation, inventory and executor; remove the nested coordinator flock
   around writer execution. Independently validate termination, actual writer
   receipt/history and real PNG/WebP bytes in retained lifecycle verifier,
   not a recomputation of fake derivative strings. Reconcile catalogue,
   old/new URLs, public sitemap and media, archive/restore and consistent
   synthetic backup/restore through actual writer evidence. Keep existing
   fail-closed paths and legacy production pins. Cross-repository source
   integration is not complete until both reviewed counterparts pass.
2. **Grouped runtime/QA preflight:** actual constrained container and common
   existing lock inode identity, complete installed participant exclusion or
   guard participation, exact compatible operator/image/runtime pins and
   Pillow output compatibility, real backup integration and independent
   restore verification, desktop/mobile browser detail/print/gallery/ZIP
   acceptance, unchanged ordinary publication/metadata edit. Synthetic
   tests do not establish any of these runtime facts.
3. **Owner-gated rollout:** separate reviewed activation and explicit LIVE
   authorization only after all prerequisites pass; separate exact owner
   authorization for any real existing-media replacement. No automatic
   retry, cleanup, rollback, forced reservation release or production enablement
   is authorized here.
