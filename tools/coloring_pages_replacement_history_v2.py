"""Composable, source-only retained dispatch evidence for synthetic fixtures.

The independent coordinator must verify actual public consumers before release
and supply a trusted prefix checkpoint. No production adapter or migration.
"""
import os
import stat

import coloring_pages_replacement_writer as writer
import coloring_pages_replacement_reservation_v1 as reservation
import coloring_pages_replacement_publication_v1 as publication

MAX_REQUESTS = writer.MAX_HISTORY_JOBS
MAX_BYTES = writer.MAX_HISTORY_BYTES
ADMIN = "state/admin-publish/page-replacements"
LEDGER = "state/activity-page-replacement"
INPUTS = {
    "manifest.json": writer.MAX_MANIFEST, "old-catalog.json": writer.MAX_CATALOG,
    "confirmation.json": publication.MAX_PLAN, "plan.json": publication.MAX_PLAN,
    "prior.xml": publication.MAX_BYTES, "candidate.xml": publication.MAX_BYTES,
    "generator.py": 100_000, "categories.json": writer.MAX_MANIFEST,
    "topics.json": writer.MAX_MANIFEST,
}
OUTPUTS = {
    "worker-start.json": publication.MAX_PLAN, "worker-result.json": writer.MAX_MANIFEST,
    "termination.json": writer.MAX_MANIFEST, "result-catalog.json": writer.MAX_CATALOG,
    "sitemap-apply-intent.json": publication.MAX_PLAN,
    "sitemap-apply-receipt.json": publication.MAX_PLAN,
}
EMPTY_PREFIX = writer.digest(publication.canonical([]))


def require(condition, message):
    if not condition:
        writer.fail(message)


def history_identity(history):
    return writer.digest(publication.canonical(
        [[list(key), item[2]] for key, item in sorted(history.items())]))


def next_prefix(previous, token, identity):
    return writer.digest(publication.canonical([previous, token, identity]))


def names(path, maximum, *, private=True):
    writer.existing_dir(path)
    info = path.lstat()
    require((info.st_uid, info.st_gid) == (os.geteuid(), os.getegid())
            and (not private or stat.S_IMODE(info.st_mode) == 0o700),
            "unsafe retained directory")
    result = set()
    with os.scandir(path) as entries:
        for entry in entries:
            require(len(result) < maximum, "retained inventory bound")
            result.add(entry.name)
    return result


def verify_prefix(root, store, history, active_token, expected_writer_sha256, *, production=False):
    """Verify all previous receipts in order under the already-held lock.

    No comparison of old full snapshots with the current catalogue. The caller
    independently pins the returned prefix, including the no-change requests.
    The active worker's prospective files are excluded, never a prior request.
    """
    if production:
        import coloring_pages_replacement_runtime as runtime
        require(root == runtime.ROOT, "production retained root")
        admin_dir, confirmation_schema = runtime.ADMIN_EVIDENCE, runtime.CONFIRMATION_SCHEMA
    else:
        admin_dir, confirmation_schema = ADMIN, "fixture-admin-confirmation-v2"
    store.check()
    tokens = names(store.root, MAX_REQUESTS + 1) - {"active"}
    require(active_token not in tokens and len(tokens) < MAX_REQUESTS
            and all(writer.matches(writer.REQUEST, token) for token in tokens),
            "retained request inventory")
    require(names(root / "staging", MAX_REQUESTS + 1) == tokens | {active_token}
            and names(root / admin_dir, MAX_REQUESTS + 1, private=False) == tokens | {active_token},
            "orphan or missing dispatch evidence")
    remaining = MAX_BYTES

    def read(relative, limit, *, private=True):
        nonlocal remaining
        require(remaining > 0, "retained evidence byte bound")
        raw = publication.read_fixed(root, relative, min(limit, remaining))
        if private:
            require(stat.S_IMODE((root / relative).lstat().st_mode) == 0o600,
                    "retained evidence mode")
        remaining -= len(raw)
        return raw

    pending = {}
    for token in tokens:
        chain = store.root / token
        chain_relative = str(chain.relative_to(root))
        require(names(chain, 8) == {"current.json", "inventory.json"} |
                {f"{i}.json" for i in range(6)}, "retained reservation coverage")
        records = []
        for i in range(6):
            raw = read(f"{chain_relative}/{i}.json", reservation.MAX_RECORD)
            record = reservation.decode(raw)
            binding = record["binding"] if not records else records[0]["binding"]
            reservation.validate_record(record, binding, i, records)
            records.append(record)
        require(binding["request_id"] == token
                and read(f"{chain_relative}/current.json", reservation.MAX_RECORD)
                == reservation.encode(records[-1]), "retained reservation tip")
        inventory = reservation.decode(read(f"{chain_relative}/inventory.json", reservation.MAX_RECORD))
        reservation.validate_inventory(inventory, binding["inventory_sha256"])
        stage = f"staging/{token}"
        require(names(root / stage, len(INPUTS) + len(OUTPUTS)) == set(INPUTS) | set(OUTPUTS),
                "incomplete retained stage")
        require(names(root / admin_dir / token, 2) == {"request.json", "prepared.png"},
                "retained ADMIN coverage")
        files = {name: read(f"{stage}/{name}", limit,
                            private=name not in {"candidate.xml", "generator.py"})
                 for name, limit in (INPUTS | OUTPUTS).items()}
        plan = writer.decode(files["plan.json"])
        require(type(plan) is dict and set(plan) == publication.PLAN_KEYS |
                {"confirmation_sha256", "prefix_sha256"}
                and files["plan.json"] == publication.canonical(plan)
                and writer.matches(writer.HASH, plan["prefix_sha256"])
                and plan["request_id"] == token
                and records[1]["evidence"]["dispatch_sha256"] == writer.digest(files["plan.json"]),
                "retained dispatch plan")
        prefix = plan["prefix_sha256"]
        require(prefix not in pending, "forked retained dispatch history")
        # Save only bounded identity/metadata; snapshots are dealt with one at
        # a time below. The cumulative byte budget also bounds retained RAM.
        pending[prefix] = (token, binding, records, files, plan)

    accepted = {}
    checkpoint = EMPTY_PREFIX
    while pending:
        require(checkpoint in pending, "missing or cyclic retained predecessor")
        token, binding, records, files, plan = pending.pop(checkpoint)
        local = records[2]["evidence"]
        manifest_raw = files["manifest.json"]
        manifest = writer.decode(manifest_raw)
        writer.validate_request(manifest, token)
        require(manifest_raw == writer.encoded(manifest)
                and plan["manifest_sha256"] == binding["manifest_sha256"] == writer.digest(manifest_raw)
                and all(manifest[k] == binding[k] for k in
                        ("request_id", "activity_id", "page_index", "catalog_sha256"))
                and manifest["prepared"] == {"sha256": binding["prepared_sha256"],
                                             "size_bytes": binding["prepared_bytes"]},
                "retained manifest binding")
        activity, index = binding["activity_id"], binding["page_index"]
        prepared = read(f"{admin_dir}/{token}/prepared.png", writer.MAX_FILE)
        require(writer.identity(prepared) == manifest["prepared"]
                and read(f"{LEDGER}/staged/{token}.json", writer.MAX_MANIFEST) == manifest_raw
                and read(f"inbox/replacement-{token}-{activity}-{index}.png", writer.MAX_FILE) == prepared,
                "retained staged input drift")
        for name in ("categories", "topics"):
            require(writer.digest(files[f"{name}.json"]) == manifest[f"{name}_sha256"],
                    "retained registry snapshot drift")
        old, new = files["old-catalog.json"], files["result-catalog.json"]
        old_paths, new_paths, entry = publication.catalog_delta(old, new, binding, local)
        old_entries = publication.parse_catalog(old)
        writer.verify_current_tips(old_entries, accepted, root=root)
        before = next(e for e in old_entries if e["id"] == activity)
        def slot_read(path, limit=writer.MAX_FILE):
            relative = str(path.relative_to(root))
            return read(relative, limit, private=relative.startswith(LEDGER + "/"))

        old_slots = [writer.slot_identity(root, root / LEDGER, activity, i, page,
                                          before["thumb"], history=accepted, read=slot_read)
                     for i, page in enumerate(before["pages"], 1)]
        require({k: old_slots[index - 1][k] for k in manifest["old"]} == manifest["old"],
                "retained approved old slot drift")
        admin = {k: manifest[k] for k in ("request_id", "activity_id", "page_index", "catalog_sha256")}
        admin.update(state="DISPATCHING", old_preview=before["pages"][index-1]["preview"],
                     manifest=manifest)
        confirmation = writer.decode(files["confirmation.json"])
        require(type(confirmation) is dict, "retained confirmation schema")
        expected_confirmation = {
            "schema": confirmation_schema, "binding": binding,
            "record": admin, "slots": old_slots, "history_sha256": history_identity(accepted),
            "prefix_sha256": checkpoint, "writer_source_sha256": expected_writer_sha256,
        }
        require(writer.matches(writer.HASH, expected_confirmation["writer_source_sha256"])
                and files["confirmation.json"] == publication.canonical(expected_confirmation)
                and plan["confirmation_sha256"] == writer.digest(files["confirmation.json"]),
                "retained confirmation drift")
        terminal = "NO_CHANGE" if local["outcome"] == "NO_CHANGE" else "VERIFIED"
        require(writer.decode(read(f"{admin_dir}/{token}/request.json", writer.MAX_MANIFEST))
                == dict(admin, state=terminal), "unresolved ADMIN receipt")
        require(files["worker-start.json"] == publication.canonical({
            "binding": binding, "plan_sha256": writer.digest(files["plan.json"]),
            "prefix_sha256": checkpoint}), "retained start drift")
        budget = publication.MAX_MEDIA_TOTAL
        media = {}
        for url, version in (old_paths | new_paths).items():
            raw = read("public" + url, min(writer.MAX_FILE, budget), private=False)
            budget -= len(raw)
            require(version is None or writer.digest(raw) == version, "retained immutable media drift")
            media[url] = publication.fixture_identity(raw)
        require(plan["old_media"] == {url: media[url] for url in old_paths}
                and all(writer.digest(files[name]) == plan[key] for name, key in
                        (("prior.xml", "prior_sitemap_sha256"),
                         ("candidate.xml", "candidate_sitemap_sha256"),
                         ("generator.py", "generator_sha256"))), "retained publication plan drift")
        committed = [key for key, value in history.items() if value[0]["request_id"] == token]
        derived = {k: writer.identity(v) for k, v in writer.derivatives(
            prepared, include_thumb=index == 1).items()}
        if terminal == "NO_CHANGE":
            require(not committed and not writer.present(root / LEDGER / "requests" / token)
                    and derived == old_slots[index-1],
                    "no-change evidence drift")
            result = {"status": "NO_CHANGE"}
        else:
            require(len(committed) == 1, "missing or ambiguous committed job")
            key = committed[0]
            record, saved_manifest, _ = history[key]
            require(key[:2] == (activity, index) and saved_manifest == manifest
                    and record["identities"] == derived,
                    "retained job binding")
            job = f"{LEDGER}/requests/{token}"
            result = {"status": "COMMITTED_LOCAL_ONLY", "catalog_sha256": writer.digest(new)}
            require(read(f"{job}/manifest.json", writer.MAX_MANIFEST) == manifest_raw
                    and read(f"{job}/old_catalog.json", writer.MAX_CATALOG) == old
                    and read(f"{job}/catalog.json", writer.MAX_CATALOG) == new
                    and read(f"{job}/committed.json", writer.MAX_MANIFEST) == writer.encoded(result),
                    "retained commit snapshot drift")
            accepted[key] = history[key]
        writer.verify_current_tips(publication.parse_catalog(new), accepted, root=root)
        receipt = files["worker-result.json"]
        termination = writer.decode(files["termination.json"])
        require(type(termination) is dict, "retained termination schema")
        require(receipt == writer.encoded(result)
                and type(termination.get("pid")) is int and termination["pid"] > 0
                and files["termination.json"] == publication.canonical({
                    "request_id": token, "pid": termination["pid"], "exitcode": 0,
                    "plan_sha256": writer.digest(files["plan.json"]), "receipt_sha256": writer.digest(receipt)})
                and local["writer_receipt_sha256"] == writer.digest(receipt)
                and local["termination_sha256"] == writer.digest(files["termination.json"]),
                "retained local receipt drift")
        require(records[3]["evidence"] == publication.sitemap_evidence(plan, local)
                and files["sitemap-apply-intent.json"] == publication.sitemap_intent(binding, plan)
                and files["sitemap-apply-receipt.json"] == publication.sitemap_receipt(binding, plan),
                "retained sitemap receipt drift")
        # This verifies the exact committed response identities, not actual
        # HTTP/browser observations. Those are the counterpart's release gate.
        evidence = {"request_id": token, "catalog_sha256": writer.digest(new),
                    "sitemap_sha256": writer.digest(files["candidate.xml"]),
                    "responses": {"/catalog.json": publication.fixture_identity(new),
                                  "/sitemap.xml": publication.fixture_identity(files["candidate.xml"]), **media},
                    "orders": {"detail": [p["preview"] for p in entry["pages"]],
                               "print": [p["print"] for p in entry["pages"]],
                               "zip": [p["print"] for p in entry["pages"]]}}
        public = {"catalog_sha256": evidence["catalog_sha256"], "sitemap_sha256": evidence["sitemap_sha256"],
                  "public_evidence_sha256": writer.digest(publication.canonical(evidence))}
        require(records[4]["evidence"] == public and records[5]["evidence"] ==
                {"terminal_evidence_sha256": writer.digest(publication.canonical(public))},
                "terminal evidence drift")
        checkpoint = next_prefix(checkpoint, token, {
            "terminal_sha256": reservation.digest_record(records[-1]),
            "files": {name: writer.digest(raw) for name, raw in files.items()},
            "history_sha256": history_identity(accepted),
        })
    require(accepted == history, "orphan writer history")
    store.check()
    return checkpoint
