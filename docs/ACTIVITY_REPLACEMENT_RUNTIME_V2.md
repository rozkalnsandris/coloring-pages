# Explicit replacement worker runtime v2

Tracking RPi5_main #1657, coloring-pages #676 / #663. This is the application/image
half of one coordinated production candidate. It neither activates ADMIN nor
authorizes a content mutation or deployment. Ordinary import remains new-ID-only.

The existing fixture APIs retain their temporary-root gate. The production API
opens only /srv/coloring-pages-content/state/drive-ingest/.lock; it independently
checks the caller's host device/inode/UID/GID, opens without following a symlink,
takes a real nonblocking flock, verifies the same inode again, and runs the same
bound v2 protocol while holding that lock. The old uncoordinated replace_page
entry still rejects production. No root argument, CLI override of eligibility,
inherited flock or hidden runtime fallback. The existing pinned reviewed shared
publication/reservation algorithm bytes live in tests/fixtures/rpi5-replacement
and are copied byte-for-byte into the image; their fixture-only facades are not
used for production admission.

The image ships a separate explicit coloring-pages-replacement entrypoint.
--identity reports source aggregate and Pillow version; --lock-probe reports
fixed-root owner and inode metadata without acquiring or modifying the lock.
--derive INDEX consumes bounded prepared PNG bytes on stdin and returns exact
derivative identities for the independent coordinator's comparison, with no
content mount required. --execute consumes one bounded canonical JSON object
on stdin with binding, plan_sha256, writer_sha256, prefix_sha256 and lock.
The independently reviewed coordinator must construct these from trusted
configuration and the accepted ADMIN request, not forward client-supplied values.
The image identity and decoded derivative environment must be independently
pinned by the coordinator. No networking, no capabilities, read-only root,
host UID/GID, fixed content mount, and no restart/cleanup/retry. Public nginx
does not acquire write access or expose a replacement endpoint.

Production uses a sealed coordinator evidence directory
state/admin-publish/page-replacement-evidence/<request> with exact request.json
and prepared.png, separate from ADMIN's temporary upload/preparation history.
The confirmation schema is production-admin-confirmation-v2. The worker's
ordered prefix verifier checks all sealed terminal records, staged manifests,
immutable old/new bytes and catalogue transitions; the coordinator must
independently match real ADMIN states, participant identities, checkpoint,
public observations and backup/restore. A sealed confirmation is not itself
an auth token or an independent proof of HTTP/CSRF. No silent v1/fixture
migration, no automatic retention/pruning, and no weaker archive refusal.

The separate RPi5_main integration must prove complete installed participant
exclusion/guard compatibility, checkpoint persistence outside the content
mount, actual runtime image/lock identity, and serialized backup/restore before
enabling production. A normal app image release alone cannot enable replacement.
