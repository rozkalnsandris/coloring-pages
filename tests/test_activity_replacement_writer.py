import fcntl
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import coloring_pages_replacement_writer as writer

# Byte-exact source fixtures from the reviewed RPi5_main counterpart.
sys.path.insert(0, str(ROOT / "tests/fixtures/rpi5-replacement"))
import coloring_pages_replacement_dispatch as dispatch
import coloring_pages_replacement_history_v2 as retained
import coloring_pages_replacement_reservation_v1 as reservation
import coloring_pages_replacement_publication_v1 as publication


class ReplacementWriterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="cp-replacement-fixture-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.activity = "0123456"
        self.state = self.root / "state/activity-page-replacement"
        for name in ("inbox", "originals", "public/media", "state/drive-ingest",
                     "state/admin-publish/archive", "state/activity-page-replacement/requests",
                     "state/activity-page-replacement/staged"):
            (self.root / name).mkdir(parents=True)
        self.lock = self.root / "state/drive-ingest/.lock"
        self.lock.touch(mode=0o600)
        self.catalog = self.root / "public/catalog.json"
        self.catalog.write_text("[]\n")
        from coloring_pages_categories import seed_from_source, serialize_registry
        from coloring_pages_topics import seed_from_source as seed_topics, serialize_registry as serialize_topics
        (self.root / "public/categories.json").write_bytes(
            serialize_registry(seed_from_source(ROOT / "metadata/categories.json")))
        (self.root / "public/topics.json").write_bytes(
            serialize_topics(seed_topics(ROOT / "metadata/topics.json")))

    def setup_activity(self, count):
        paths = []
        for n in range(count):
            path = self.root / "inbox" / f"old-{n}.png"
            image = Image.new("RGB", (800, 1131), "white")
            ImageDraw.Draw(image).rectangle((220, 220, 300+n, 400), outline="black", width=5)
            image.save(path)
            paths.append(path)
        self.entry = writer.importer.import_activity(paths, self.root, {
            "id": self.activity, "title": "Synthetic", "character": "", "category": "tiere",
            "age": "3-6", "difficulty": "easy", "language": "de"})
        self.entry["unknown"] = {"preserve": [1, 2]}
        self.catalog.write_bytes(writer.encoded([self.entry, {"id": "other", "unknown": True}]))

    def stage(self, index, token="a"*32, offset=0):
        current = next(e for e in json.loads(self.catalog.read_bytes()) if e["id"] == self.activity)
        old = writer.slot_identity(self.root, self.state, self.activity, index,
                                   current["pages"][index-1], current["thumb"])
        path = self.root / "inbox" / f"replacement-{token}-{self.activity}-{index}.png"
        image = Image.new("RGB", (2480, 3508), "white")
        ImageDraw.Draw(image).rectangle((500+offset, 500, 1400, 1800), outline="black", width=12)
        image.save(path, dpi=(300, 300))
        request = {"schema": "replace-activity-page-v1", "request_id": token,
                   "activity_id": self.activity, "page_index": index,
                   "catalog_sha256": writer.digest(self.catalog.read_bytes()),
                   "categories_sha256": writer.digest((self.root / "public/categories.json").read_bytes()),
                   "topics_sha256": writer.digest((self.root / "public/topics.json").read_bytes()),
                   "old": {k: old[k] for k in ("master", "print", "preview")},
                   "prepared": writer.identity(path.read_bytes())}
        return self.save_request(request)

    def save_request(self, request):
        raw = writer.encoded(request)
        (self.state / "staged" / f"{request['request_id']}.json").write_bytes(raw)
        return request, writer.digest(raw)

    def execute(self, staged):
        request, approved = staged
        return writer.replace_page(self.root, request["request_id"],
                                   approved_manifest_sha256=approved, eligible_ids={self.activity})

    def test_historical_safe_print_is_read_only_compatibility(self):
        self.setup_activity(2)
        old = self.entry["pages"][1]["print"]
        data = (self.root / "public" / old[1:]).read_bytes()
        activity = "7654321"
        media = self.root / "public/media" / activity
        media.mkdir()
        safe = f"/media/{activity}/print-2-a4-safe-{writer.digest(data)}.png"
        (media / Path(safe).name).write_bytes(data)
        entry = {"id": activity, "print": f"/media/{activity}/print-1.png",
                 "preview": f"/media/{activity}/preview-1.webp", "thumb": f"/media/{activity}/thumb.webp",
                 "pages": [{"print": f"/media/{activity}/print-1.png", "preview": f"/media/{activity}/preview-1.webp"},
                           {"print": safe, "preview": f"/media/{activity}/preview-2.webp"}]}
        # A retired migration is not replacement history and must not stop an
        # unrelated legitimate replacement. The migrated activity stays ineligible.
        writer.verify_current_tips([entry], {}, root=self.root, require_all=True)
        with self.assertRaises(writer.ReplacementError):
            writer.slot_identity(self.root, self.state, activity, 2, entry["pages"][1], entry["thumb"])
        with self.assertRaises(reservation.Block):
            publication.slot_paths(entry)
        self.catalog.write_bytes(writer.encoded([self.entry, entry]))
        self.assertEqual(self.execute(self.stage(2))["status"], "COMMITTED_LOCAL_ONLY")
        self.assertEqual(writer.decode(self.catalog.read_bytes())[1], entry)
        for invalid in (safe.replace("print-2-", "print-1-"), safe.replace("a4-safe-", ""),
                        safe.replace(activity, "8765432"), safe + "?x=1"):
            broken = dict(entry, pages=[entry["pages"][0], dict(entry["pages"][1], print=invalid)])
            with self.assertRaises(writer.ReplacementError):
                writer.verify_current_tips([broken], {}, root=self.root, require_all=True)
        (media / Path(safe).name).write_bytes(b"corrupt")
        with self.assertRaisesRegex(writer.ReplacementError, "identity mismatch"):
            writer.verify_current_tips([entry], {}, root=self.root, require_all=True)
        # Single legacy print migrations used the same content-addressed spelling.
        single = f"/media/{activity}/print-a4-safe-{writer.digest(data)}.png"
        (media / Path(single).name).write_bytes(data)
        writer.verify_current_tips([{"id": activity, "print": single}], {}, root=self.root, require_all=True)

    def test_historical_single_media_readonly_compatibility(self):
        self.setup_activity(2)
        singles = []
        for activity, role, stem, suffix in (("7654321", "print", "print-a4", "png"),
                                              ("8765432", "preview", "preview", "webp")):
            data = (self.root / "public" / self.entry["pages"][0][role][1:]).read_bytes()
            media = self.root / "public/media" / activity
            media.mkdir()
            url = f"/media/{activity}/{stem}-{writer.digest(data)}.{suffix}"
            path = media / Path(url).name
            path.write_bytes(data)
            entry = {"id": activity, "print": f"/media/{activity}/print.png",
                     "preview": f"/media/{activity}/preview.webp", "thumb": f"/media/{activity}/thumb.webp"}
            entry[role] = url
            writer.verify_current_tips([entry], {}, root=self.root, require_all=True)
            for invalid in (url.replace(activity, "1234567"), url + "?x=1",
                            url.replace(stem + "-", "unrecognized-"),
                            url.replace(writer.digest(data), "0"*64)):
                with self.assertRaises((writer.ReplacementError, FileNotFoundError)):
                    writer.verify_current_tips([dict(entry, **{role: invalid})], {},
                                               root=self.root, require_all=True)
            with self.assertRaises(writer.ReplacementError):
                writer.verify_current_tips([dict(entry, thumb=f"/media/{activity}/thumb-{'0'*64}.webp")],
                                           {}, root=self.root, require_all=True)
            path.write_bytes(b"corrupt")
            with self.assertRaises(writer.ReplacementError):
                writer.verify_current_tips([entry], {}, root=self.root, require_all=True)
            path.write_bytes(data)
            singles.append(entry)
        self.catalog.write_bytes(writer.encoded([self.entry, *singles]))
        self.assertEqual(self.execute(self.stage(2))["status"], "COMMITTED_LOCAL_ONLY")
        self.assertEqual(writer.decode(self.catalog.read_bytes())[1:], singles)

    def test_middle_and_repeated_version(self):
        self.setup_activity(3)
        before = self.catalog.read_bytes()
        files = {p: p.read_bytes() for path in ("originals", "public/media", "inbox")
                 for p in (self.root / path).rglob("*") if p.is_file()}
        old = json.loads(before)
        staged = self.stage(2)
        self.assertEqual(self.execute(staged)["status"], "COMMITTED_LOCAL_ONLY")
        new = json.loads(self.catalog.read_bytes())
        self.assertEqual(new[1], old[1])
        self.assertEqual(new[0]["pages"][0], old[0]["pages"][0])
        self.assertEqual(new[0]["pages"][2], old[0]["pages"][2])
        self.assertEqual(new[0]["thumb"], old[0]["thumb"])
        self.assertEqual(new[0]["unknown"], old[0]["unknown"])
        self.assertRegex(new[0]["pages"][1]["print"], r"/print-2-[a-f0-9]{64}\.png$")
        for path, data in files.items():
            self.assertEqual(path.read_bytes(), data)
        with self.assertRaises(writer.ReplacementError):
            self.execute(staged)
        self.assertEqual(self.execute(self.stage(2, "b"*32))["status"], "NO_CHANGE")
        self.assertEqual(self.execute(self.stage(2, "c"*32, offset=40))["status"], "COMMITTED_LOCAL_ONLY")

    def test_first_updates_aliases(self):
        self.setup_activity(2)
        before = self.entry
        self.execute(self.stage(1))
        after = json.loads(self.catalog.read_bytes())[0]
        self.assertEqual(after["print"], after["pages"][0]["print"])
        self.assertEqual(after["preview"], after["pages"][0]["preview"])
        self.assertNotEqual(after["thumb"], before["thumb"])
        self.assertEqual(after["pages"][1], before["pages"][1])

    def test_last_of_twelve(self):
        self.setup_activity(12)
        self.execute(self.stage(12))
        after = json.loads(self.catalog.read_bytes())[0]
        self.assertEqual(after["pages"][:11], self.entry["pages"][:11])
        self.assertRegex(after["pages"][11]["print"], r"/print-12-[a-f0-9]{64}\.png$")

    def test_real_lock_contention(self):
        self.setup_activity(2)
        staged = self.stage(1)
        before = self.catalog.read_bytes()
        # Independent process opens the same inode and acquires the same flock.
        proc = subprocess.Popen([sys.executable, "-c",
            "import fcntl,sys; f=open(sys.argv[1],'r+b'); fcntl.flock(f,fcntl.LOCK_EX); print('locked',flush=True); sys.stdin.read()",
            str(self.lock)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual(proc.stdout.readline().strip(), "locked")
            with self.assertRaisesRegex(writer.ReplacementError, "lock busy"):
                self.execute(staged)
            self.assertEqual(self.catalog.read_bytes(), before)
            self.assertEqual(list((self.state / "requests").iterdir()), [])
        finally:
            proc.communicate(timeout=10)

    def test_stale_identity_and_symlink(self):
        self.setup_activity(2)
        staged = self.stage(1)
        before = self.catalog.read_bytes()
        request = staged[0]
        request["old"]["print"]["sha256"] = "0"*64
        with self.assertRaisesRegex(writer.ReplacementError, "old identity"):
            self.execute(self.save_request(request))
        staged = self.stage(1, "b"*32)
        path = self.root / "inbox" / f"replacement-{'b'*32}-{self.activity}-1.png"
        path.rename(path.with_suffix(".other"))
        path.symlink_to(path.with_suffix(".other"))
        with self.assertRaises(OSError):
            self.execute(staged)
        self.assertEqual(self.catalog.read_bytes(), before)
        self.assertEqual(list((self.state / "requests").iterdir()), [])

    def test_failure_after_intent_blocks_redispatch(self):
        self.setup_activity(2)
        staged = self.stage(2)
        before = self.catalog.read_bytes()
        with mock.patch.object(writer.os, "replace", side_effect=OSError("injected")):
            with self.assertRaisesRegex(writer.ReplacementError, "possibly committed"):
                self.execute(staged)
        self.assertEqual(self.catalog.read_bytes(), before)
        self.assertTrue((self.state / "requests" / ("a"*32) / "intent.json").is_file())
        with self.assertRaisesRegex(writer.ReplacementError, "already attempted"):
            self.execute(staged)
        with self.assertRaisesRegex(writer.ReplacementError, "unresolved"):
            self.execute(self.stage(2, "b"*32))

    def test_production_root_refused(self):
        with self.assertRaisesRegex(writer.ReplacementError, "production adapter"):
            writer.replace_page("/srv/coloring-pages-content", "a"*32,
                                approved_manifest_sha256="b"*64, eligible_ids={self.activity})


    def assert_no_intent(self, before):
        self.assertEqual(self.catalog.read_bytes(), before)
        self.assertEqual(list((self.state / "requests").iterdir()), [])

    def test_bad_preconditions(self):
        self.setup_activity(2)
        staged = self.stage(1)
        before = self.catalog.read_bytes()
        for field in ("catalog_sha256", "categories_sha256", "topics_sha256"):
            with self.subTest(field=field):
                request = json.loads(writer.encoded(staged[0]))
                request[field] = "0"*64
                with self.assertRaises(writer.ReplacementError):
                    self.execute(self.save_request(request))
                self.assert_no_intent(before)
        request = json.loads(writer.encoded(staged[0]))
        request["old"]["print"]["size_bytes"] += 1
        with self.assertRaisesRegex(writer.ReplacementError, "old identity"):
            self.execute(self.save_request(request))
        request = json.loads(writer.encoded(staged[0]))
        request["prepared"]["size_bytes"] += 1
        with self.assertRaisesRegex(writer.ReplacementError, "prepared identity"):
            self.execute(self.save_request(request))
        self.assert_no_intent(before)

    def test_invalid_pngs(self):
        self.setup_activity(2)
        before = self.catalog.read_bytes()
        request, _ = self.stage(1)
        path = self.root / "inbox" / f"replacement-{'a'*32}-{self.activity}-1.png"
        good = path.read_bytes()
        for raw in (b"not a PNG", good[:25], good[:100], good[:16]+b"\xff"*8+good[24:]):
            with self.subTest(size=len(raw)):
                path.write_bytes(raw)
                request["prepared"] = writer.identity(raw)
                with self.assertRaises((ValueError, OSError, SyntaxError, EOFError)):
                    self.execute(self.save_request(request))
                self.assert_no_intent(before)
        with path.open("wb") as stream:
            stream.truncate(writer.MAX_FILE + 1)
        request["prepared"] = {"sha256": "0"*64, "size_bytes": writer.MAX_FILE}
        with self.assertRaisesRegex(writer.ReplacementError, "oversized"):
            self.execute(self.save_request(request))
        self.assert_no_intent(before)

    def test_archived_and_unapproved(self):
        self.setup_activity(2)
        staged = self.stage(1)
        before = self.catalog.read_bytes()
        with self.assertRaisesRegex(writer.ReplacementError, "not eligible"):
            writer.replace_page(self.root, staged[0]["request_id"],
                                approved_manifest_sha256=staged[1], eligible_ids=set())
        (self.root / "state/admin-publish/archive" / f"{self.activity}.json").write_text("{}")
        with self.assertRaisesRegex(writer.ReplacementError, "archived"):
            self.execute(staged)
        self.assert_no_intent(before)

    def test_wrong_alias_and_slot(self):
        self.setup_activity(2)
        request, _ = self.stage(1)
        entries = json.loads(self.catalog.read_bytes())
        entries[0]["print"] = entries[0]["pages"][1]["print"]
        before = writer.encoded(entries)
        self.catalog.write_bytes(before)
        request["catalog_sha256"] = writer.digest(before)
        with self.assertRaisesRegex(writer.ReplacementError, "aliases"):
            self.execute(self.save_request(request))
        self.assert_no_intent(before)
        entries[0]["print"] = entries[0]["pages"][0]["print"]
        entries[0]["pages"][1]["preview"] = entries[0]["pages"][0]["preview"]
        before = writer.encoded(entries)
        self.catalog.write_bytes(before)
        request["catalog_sha256"] = writer.digest(before)
        with self.assertRaisesRegex(writer.ReplacementError, "media pointer"):
            self.execute(self.save_request(request))
        self.assert_no_intent(before)

    def test_asset_collision(self):
        self.setup_activity(2)
        staged = self.stage(2)
        before = self.catalog.read_bytes()
        source = self.root / "inbox" / f"replacement-{'a'*32}-{self.activity}-2.png"
        name = f"source-2-{writer.digest(source.read_bytes())}.png"
        conflict = self.root / "originals" / self.activity / name
        conflict.write_bytes(b"collision")
        with self.assertRaisesRegex(writer.ReplacementError, "asset collision"):
            self.execute(staged)
        self.assertEqual(conflict.read_bytes(), b"collision")
        self.assert_no_intent(before)

    def test_prior_receipt_and_private_record(self):
        self.setup_activity(2)
        self.execute(self.stage(2))
        staged = self.stage(1, "b"*32)
        before = self.catalog.read_bytes()
        receipt = self.state / "requests" / ("a"*32) / "committed.json"
        original = receipt.read_bytes()
        receipt.write_text("{}")
        with self.assertRaisesRegex(writer.ReplacementError, "commit receipt"):
            self.execute(staged)
        receipt.write_bytes(original)
        record = next((self.state / self.activity / "2").glob("*.json"))
        record.write_text("{}")
        with self.assertRaisesRegex(writer.ReplacementError, "prior record"):
            self.execute(staged)
        self.assertEqual(self.catalog.read_bytes(), before)
        self.assertFalse((self.state / "requests" / ("b"*32)).exists())

    def test_lock_inode_drift_before_commit(self):
        self.setup_activity(2)
        staged = self.stage(2)
        before = self.catalog.read_bytes()
        real_write = writer.write_new

        def change_lock(path, data, mode=0o600):
            real_write(path, data, mode)
            if path.name.startswith(".catalog.replacement-"):
                self.lock.rename(self.lock.with_suffix(".old"))
                self.lock.touch(mode=0o600)

        with mock.patch.object(writer, "write_new", side_effect=change_lock):
            with self.assertRaisesRegex(writer.ReplacementError, "lock inode changed"):
                self.execute(staged)
        self.assertEqual(self.catalog.read_bytes(), before)
        self.assertTrue((self.state / "requests" / ("a"*32) / "intent.json").is_file())

    def test_catalogue_drift_at_final_check(self):
        self.setup_activity(2)
        staged = self.stage(2)
        before = self.catalog.read_bytes()
        real_read = writer.read_bytes

        def drift(path, limit=writer.MAX_FILE):
            data = real_read(path, limit)
            if path.name.startswith(".catalog.replacement-"):
                self.catalog.write_bytes(before + b"\n")
            return data

        with mock.patch.object(writer, "read_bytes", side_effect=drift):
            with self.assertRaisesRegex(writer.ReplacementError, "catalogue drift before commit"):
                self.execute(staged)
        self.assertEqual(self.catalog.read_bytes(), before + b"\n")

    def test_postcommit_failure_retains_evidence(self):
        self.setup_activity(2)
        staged = self.stage(2)
        before = self.catalog.read_bytes()
        real_write = writer.write_new

        def fail_receipt(path, data, mode=0o600):
            if path.name == "committed.json":
                raise OSError("injected postcommit")
            return real_write(path, data, mode)

        with mock.patch.object(writer, "write_new", side_effect=fail_receipt):
            with self.assertRaisesRegex(writer.ReplacementError, "possibly committed"):
                self.execute(staged)
        self.assertNotEqual(self.catalog.read_bytes(), before)
        job = self.state / "requests" / ("a"*32)
        self.assertTrue((job / "intent.json").is_file())
        self.assertFalse((job / "committed.json").exists())
        with self.assertRaisesRegex(writer.ReplacementError, "unresolved"):
            self.execute(self.stage(1, "b"*32))

    def test_normal_import_still_rejects_duplicate(self):
        self.setup_activity(2)
        self.execute(self.stage(2))
        before = self.catalog.read_bytes()
        with self.assertRaisesRegex(writer.importer.ImportError, "duplicate page id"):
            writer.importer.import_activity([self.root / "inbox" / "old-0.png",
                                             self.root / "inbox" / "old-1.png"], self.root,
                                            {"id": self.activity, "title": "Synthetic", "character": "",
                                             "category": "tiere", "age": "3-6", "difficulty": "easy",
                                             "language": "de"})
        self.assertEqual(self.catalog.read_bytes(), before)


    def test_versioned_slot_requires_committed_history(self):
        self.setup_activity(2)
        self.execute(self.stage(2))
        staged = self.stage(1, "b"*32)
        before = self.catalog.read_bytes()
        job = self.state / "requests" / ("a"*32)
        # Simulate lost committed history while the versioned record and media remain.
        job.rename(self.state / "lost-job")
        with self.assertRaisesRegex(writer.ReplacementError, "lacks committed"):
            self.execute(staged)
        self.assert_no_intent(before)

    def test_prior_candidate_exact_old_catalogue_binding(self):
        self.setup_activity(2)
        self.execute(self.stage(2))
        staged = self.stage(1, "b"*32)
        before = self.catalog.read_bytes()
        job = self.state / "requests" / ("a"*32)
        prior = job / "old_catalog.json"
        prior.write_bytes(prior.read_bytes() + b"\n")
        with self.assertRaisesRegex(writer.ReplacementError, "prior old catalogue"):
            self.execute(staged)
        self.assertEqual(self.catalog.read_bytes(), before)
        self.assertFalse((self.state / "requests" / ("b"*32)).exists())

    def test_no_change_revalidates_source_manifest_old_media(self):
        self.setup_activity(2)
        self.execute(self.stage(2))
        staged = self.stage(2, "b"*32)
        before = self.catalog.read_bytes()
        original = self.root / "originals" / self.activity / "source-1.png"
        source = self.root / "inbox" / f"replacement-{'b'*32}-{self.activity}-2.png"
        manifest = self.state / "staged" / ("b"*32 + ".json")
        old_preview = self.root / "public" / self.entry["pages"][0]["preview"][1:]
        real = writer.derivatives
        for path in (source, manifest, original, old_preview):
            with self.subTest(path=path.name):
                saved = path.read_bytes()

                def drift(raw, *, include_thumb):
                    data = real(raw, include_thumb=include_thumb)
                    path.write_bytes(saved + b"drift")
                    return data

                with mock.patch.object(writer, "derivatives", side_effect=drift):
                    with self.assertRaisesRegex(writer.ReplacementError, "drift"):
                        self.execute(staged)
                self.assertEqual(self.catalog.read_bytes(), before)
                self.assertFalse((self.state / "requests" / ("b"*32)).exists())
                path.write_bytes(saved)

    def test_history_limits_fail_closed(self):
        self.setup_activity(2)
        self.execute(self.stage(2))
        staged = self.stage(1, "b"*32)
        before = self.catalog.read_bytes()
        with mock.patch.object(writer, "MAX_HISTORY_JOBS", 1):
            with self.assertRaisesRegex(writer.ReplacementError, "job limit"):
                self.execute(staged)
        with mock.patch.object(writer, "MAX_HISTORY_JOBS", 0):
            with self.assertRaisesRegex(writer.ReplacementError, "job limit"):
                self.execute(staged)
        with mock.patch.object(writer, "MAX_HISTORY_BYTES", 1):
            with self.assertRaisesRegex(writer.ReplacementError, "oversized|byte limit"):
                self.execute(staged)
        self.assertEqual(self.catalog.read_bytes(), before)
        self.assertEqual(len(list((self.state / "requests").iterdir())), 1)

    def test_new_job_reserves_future_history_read_budget(self):
        self.setup_activity(2)
        staged = self.stage(2)
        before = self.catalog.read_bytes()
        with mock.patch.object(writer, "MAX_HISTORY_BYTES", 1):
            with self.assertRaisesRegex(writer.ReplacementError, "history byte limit"):
                self.execute(staged)
        self.assert_no_intent(before)

        # Measure actual validation reads after a successful commit. A budget
        # that fits that history exactly cannot also accept another job.
        self.execute(staged)
        after = self.catalog.read_bytes()
        sizes = []
        real_read = writer.read_bytes

        def measure(path, limit=writer.MAX_FILE):
            raw = real_read(path, limit)
            sizes.append(len(raw))
            return raw

        with mock.patch.object(writer, "read_bytes", side_effect=measure):
            writer.scan_history(self.root, self.state, self.state / "requests")
        budget = sum(sizes)
        self.assertGreater(budget, 1)
        second = self.stage(1, "b"*32)
        with mock.patch.object(writer, "MAX_HISTORY_BYTES", budget):
            self.assertEqual(len(writer.scan_history(
                self.root, self.state, self.state / "requests")), 1)
            with self.assertRaisesRegex(writer.ReplacementError, "oversized|byte limit"):
                self.execute(second)
        self.assertEqual(self.catalog.read_bytes(), after)
        self.assertFalse((self.state / "requests" / ("b"*32)).exists())

    def test_before_intent_failure_has_no_new_evidence(self):
        self.setup_activity(2)
        staged = self.stage(2)
        before = self.catalog.read_bytes()
        with mock.patch.object(writer, "derivatives", side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                self.execute(staged)
        self.assert_no_intent(before)

    def test_install_failure_retains_partial_evidence(self):
        self.setup_activity(2)
        staged = self.stage(2)
        before = self.catalog.read_bytes()
        real_write = writer.write_new

        def fail_install(path, data, mode=0o600):
            if path.parent == self.root / "public/media" / self.activity:
                raise OSError("injected installation")
            return real_write(path, data, mode)

        with mock.patch.object(writer, "write_new", side_effect=fail_install):
            with self.assertRaisesRegex(OSError, "installation"):
                self.execute(staged)
        job = self.state / "requests" / ("a"*32)
        self.assertTrue((job / "intent.json").is_file())
        self.assertTrue((job / "old_catalog.json").is_file())
        self.assertFalse((job / "committed.json").exists())
        self.assertEqual(self.catalog.read_bytes(), before)
        with self.assertRaisesRegex(writer.ReplacementError, "already attempted"):
            self.execute(staged)

    def test_directory_fsync_failure_after_rename_is_ambiguous(self):
        self.setup_activity(2)
        staged = self.stage(2)
        before = self.catalog.read_bytes()
        real_sync = writer.sync_dir

        def fail_sync(path):
            if path == self.catalog.parent and self.catalog.read_bytes() != before:
                raise OSError("injected directory fsync")
            return real_sync(path)

        with mock.patch.object(writer, "sync_dir", side_effect=fail_sync):
            with self.assertRaisesRegex(writer.ReplacementError, "possibly committed"):
                self.execute(staged)
        self.assertNotEqual(self.catalog.read_bytes(), before)
        job = self.state / "requests" / ("a"*32)
        self.assertTrue((job / "intent.json").exists())
        self.assertFalse((job / "committed.json").exists())
        with self.assertRaisesRegex(writer.ReplacementError, "already attempted"):
            self.execute(staged)

    def test_manifest_and_receipt_size_bounds(self):
        self.setup_activity(2)
        staged = self.stage(2)
        before = self.catalog.read_bytes()
        path = self.state / "staged" / ("a"*32 + ".json")
        raw = path.read_bytes() + b" " * writer.MAX_MANIFEST
        path.write_bytes(raw)
        with self.assertRaisesRegex(writer.ReplacementError, "oversized"):
            self.execute((staged[0], writer.digest(raw)))
        self.assert_no_intent(before)
        staged = self.stage(2)
        self.execute(staged)
        next_request = self.stage(1, "b"*32)
        committed = self.catalog.read_bytes()
        receipt = self.state / "requests" / ("a"*32) / "committed.json"
        receipt.write_bytes(receipt.read_bytes() + b" " * writer.MAX_MANIFEST)
        with self.assertRaisesRegex(writer.ReplacementError, "oversized"):
            self.execute(next_request)
        self.assertEqual(self.catalog.read_bytes(), committed)
        self.assertFalse((self.state / "requests" / ("b"*32)).exists())


    def coordinated_fixture(self, count, index, *, no_change=False,
                            token="a"*32, offset=0, prefix=None, production=False):
        v2 = prefix is not None
        if production:
            self.assertTrue(v2)
        if count is not None:
            self.setup_activity(count)
        self.entry = next(e for e in json.loads(self.catalog.read_bytes()) if e["id"] == self.activity)
        request, approved = self.stage(index, token, offset)
        token = request["request_id"]
        inbox = self.root / "inbox" / f"replacement-{token}-{self.activity}-{index}.png"
        prepared = inbox.read_bytes()
        if no_change:
            # Make the stable synthetic slot's original and derivatives exactly
            # equal to the real writer's validated output, without preexisting
            # replacement history (the coordinator currently allows one run).
            data = writer.derivatives(prepared, include_thumb=index == 1)
            (self.root / "originals" / self.activity / f"source-{index}.png").write_bytes(data["master"])
            for role in ("print", "preview", "thumb"):
                if role in data:
                    url = self.entry["thumb"] if role == "thumb" else self.entry["pages"][index-1][role]
                    (self.root / "public" / url[1:]).write_bytes(data[role])
            slot = writer.slot_identity(self.root, self.state, self.activity, index,
                                        self.entry["pages"][index-1], self.entry["thumb"])
            request["old"] = {k: slot[k] for k in request["old"]}
            request, approved = self.save_request(request)
        self.state.chmod(0o700)
        inbox.chmod(0o600)
        (self.state / "staged" / f"{token}.json").chmod(0o600)
        staging = self.root / "staging"
        staging.mkdir(mode=0o700, exist_ok=v2)
        if v2:
            staging = staging / token
            staging.mkdir(mode=0o700)
        admin = self.root / ("state/admin-publish/page-replacement-evidence" if production else "state/admin-publish/page-replacements") / token
        admin.mkdir(parents=True, mode=0o700)
        record = {k: request[k] for k in ("request_id", "activity_id", "page_index", "catalog_sha256")}
        record.update(state="DISPATCHING", old_preview=self.entry["pages"][index-1]["preview"],
                      manifest=request)
        publication.write_once(admin / "request.json", writer.encoded(record))
        publication.write_once(admin / "prepared.png", prepared)
        if production:
            # Hash the actual installed layout, not the fixture module path.
            with tempfile.TemporaryDirectory() as shipping:
                import shutil
                ship = Path(shipping)
                for name in (*dispatch.SOURCE_FILES, "coloring_pages_replacement_history_v2.py",
                             "coloring_pages_replacement_runtime.py", "coloring-pages-replacement"):
                    shutil.copyfile(ROOT / "tools" / name, ship / name)
                for name in dispatch.COUNTERPART_PINS:
                    shutil.copyfile(ROOT / "tests/fixtures/rpi5-replacement" / name, ship / name)
                source_pin = json.loads(subprocess.check_output(
                    [sys.executable, str(ship / "coloring-pages-replacement"), "--identity"]))["source_sha256"]
        else:
            source_pin = dispatch.source_identity(v2=v2)
        inventory = {name: {"status": status, "evidence_sha256": "1"*64}
                     for name, status in reservation.PARTICIPANTS.items()}
        binding = {k: request[k] for k in ("request_id", "activity_id", "page_index", "catalog_sha256")}
        binding.update(manifest_sha256=approved, prepared_sha256=request["prepared"]["sha256"],
                       prepared_bytes=request["prepared"]["size_bytes"], executor_digest="sha256:" + "2"*64,
                       inventory_sha256=reservation.digest_record(inventory))
        history = writer.scan_history(self.root, self.state, self.state / "requests") if v2 else {}
        slots = [writer.slot_identity(self.root, self.state, self.activity, n, page,
                                      self.entry["thumb"], history=history)
                 for n, page in enumerate(self.entry["pages"], 1)]
        confirmation = {"schema": "fixture-admin-confirmation-v1", "binding": binding, "record": record,
                        "slots": slots, "history_sha256": writer.digest(publication.canonical([])),
                        "writer_source_sha256": source_pin}
        if v2:
            confirmation.update(schema="production-admin-confirmation-v2" if production else "fixture-admin-confirmation-v2",
                                history_sha256=retained.history_identity(history),
                                prefix_sha256=prefix)
        confirmation_raw = publication.canonical(confirmation)
        old_media = {url: publication.fixture_identity((self.root / "public" / url[1:]).read_bytes())
                     for url in publication.slot_paths(self.entry)}
        prior = b"<prior/>"
        candidate = b"<candidate/>"
        generator = b"# fixture only: downstream verifies actual generated sitemap\n"
        (self.root / "public/sitemap.xml").write_bytes(prior)
        plan = {"request_id": token, "manifest_sha256": approved,
                "confirmation_sha256": writer.digest(confirmation_raw), "old_media": old_media,
                "prior_sitemap_sha256": writer.digest(prior), "candidate_sitemap_sha256": writer.digest(candidate),
                "generator_sha256": writer.digest(generator), "sitemap_executor_sha256": "3"*64}
        if v2:
            plan["prefix_sha256"] = prefix
        plan_raw = publication.canonical(plan)
        with reservation.locked_store(self.lock, os.geteuid(), os.getegid()) as store:
            store.reserve(binding, inventory)
            for name, raw in (("manifest.json", writer.encoded(request)), ("old-catalog.json", self.catalog.read_bytes()),
                              ("confirmation.json", confirmation_raw), ("plan.json", plan_raw),
                              ("prior.xml", prior), ("candidate.xml", candidate), ("generator.py", generator)):
                publication.write_once(staging / name, raw)
            if v2:
                for name in ("categories", "topics"):
                    publication.write_once(staging / f"{name}.json",
                                           (self.root / f"public/{name}.json").read_bytes())
            store.advance(binding, "RESERVED", "DISPATCH_INTENT", {"dispatch_sha256": writer.digest(plan_raw)})
        args = {"expected_binding": binding, "expected_plan_sha256": writer.digest(plan_raw),
                "expected_writer_sha256": source_pin, "eligible_ids": frozenset({self.activity})}
        if v2:
            args["expected_prefix_sha256"] = prefix
        return args

    def dispatch_process(self, args):
        # The parent has already closed the coordinator lock. A new process
        # imports pinned counterpart source and independently opens its inode.
        code = ("import sys,json; sys.path[:0]=sys.argv[1:3]; "
                "import coloring_pages_replacement_dispatch as d; "
                "b=json.loads(sys.argv[4]); "
                "v2=len(sys.argv)>7; f=d.execute_fixture_v2 if v2 else d.execute_fixture; "
                "kw={'expected_prefix_sha256':sys.argv[7]} if v2 else {}; "
                "print(json.dumps(f(sys.argv[3],expected_binding=b,"
                "expected_plan_sha256=sys.argv[5],expected_writer_sha256=sys.argv[6],"
                "eligible_ids=frozenset({b['activity_id']}),**kw)))")
        return subprocess.run([sys.executable, "-c", code, str(ROOT / "tools"),
                               str(ROOT / "tests/fixtures/rpi5-replacement"), str(self.root),
                               json.dumps(args["expected_binding"]), args["expected_plan_sha256"],
                               args["expected_writer_sha256"]] + ([args["expected_prefix_sha256"]]
                               if "expected_prefix_sha256" in args else []),
                              capture_output=True, text=True, timeout=120)

    def assert_coordinated_slot(self, count, index):
        args = self.coordinated_fixture(count, index)
        before = self.catalog.read_bytes()
        old_media = {p: p.read_bytes() for directory in ("originals", "public/media")
                     for p in (self.root / directory).rglob("*") if p.is_file()}
        process = self.dispatch_process(args)
        self.assertEqual(process.returncode, 0, process.stderr)
        receipt = json.loads(process.stdout)
        self.assertEqual(receipt["status"], "COMMITTED_LOCAL_ONLY")
        self.assertEqual(receipt["catalog_sha256"], writer.digest(self.catalog.read_bytes()))
        self.assertEqual(writer.decode((self.root / dispatch.RESULT).read_bytes()), receipt)
        after = json.loads(self.catalog.read_bytes())
        prior = json.loads(before)
        self.assertEqual(after[1:], prior[1:])
        self.assertEqual(after[0]["pages"][:index-1], prior[0]["pages"][:index-1])
        self.assertEqual(after[0]["pages"][index:], prior[0]["pages"][index:])
        self.assertEqual(after[0]["unknown"], prior[0]["unknown"])
        if index == 1:
            self.assertEqual(after[0]["print"], after[0]["pages"][0]["print"])
            self.assertNotEqual(after[0]["thumb"], prior[0]["thumb"])
        else:
            self.assertEqual(after[0]["thumb"], prior[0]["thumb"])
        printed = self.root / "public" / after[0]["pages"][index-1]["print"][1:]
        self.assertEqual(writer.digest(printed.read_bytes()), printed.stem.split("-")[-1])
        with Image.open(printed) as image:
            self.assertEqual(image.size, (2480, 3508))
            self.assertEqual(image.format, "PNG")
        for path, data in old_media.items():
            self.assertEqual(path.read_bytes(), data)
        with reservation.locked_store(self.lock, os.geteuid(), os.getegid()) as store:
            self.assertEqual(store.load()["phase"], "DISPATCH_INTENT")
            self.assertEqual(store.load()["binding"], args["expected_binding"])
        self.assertEqual(len(writer.scan_history(self.root, self.state, self.state / "requests")), 1)
        with self.assertRaisesRegex(writer.ReplacementError, "already attempted"):
            dispatch.execute_fixture(self.root, **args)

    def test_coordinated_actual_first(self):
        self.assert_coordinated_slot(2, 1)

    def test_coordinated_actual_middle(self):
        self.assert_coordinated_slot(3, 2)

    def test_coordinated_actual_last(self):
        self.assert_coordinated_slot(12, 12)

    def test_coordinated_no_change_has_once_only_receipt(self):
        args = self.coordinated_fixture(2, 1, no_change=True)
        before = self.catalog.read_bytes()
        process = self.dispatch_process(args)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(json.loads(process.stdout), {"status": "NO_CHANGE"})
        self.assertEqual(writer.decode((self.root / dispatch.RESULT).read_bytes()), {"status": "NO_CHANGE"})
        self.assert_no_intent(before)
        with self.assertRaisesRegex(writer.ReplacementError, "already attempted"):
            dispatch.execute_fixture(self.root, **args)

    def test_coordinated_existing_lock_and_no_unbound_entry(self):
        args = self.coordinated_fixture(2, 2)
        before = self.catalog.read_bytes()
        with reservation.locked_store(self.lock, os.geteuid(), os.getegid()):
            process = self.dispatch_process(args)
            self.assertNotEqual(process.returncode, 0)
            self.assertIn("BlockingIOError", process.stderr)
        self.assertFalse((self.root / dispatch.START).exists())
        with self.assertRaisesRegex(writer.ReplacementError, "bound fixture dispatch"):
            writer.replace_page(self.root, "a"*32,
                                approved_manifest_sha256=args["expected_binding"]["manifest_sha256"],
                                eligible_ids={self.activity})
        self.assert_no_intent(before)

    def test_coordinated_tampered_bindings_and_partial_reservation(self):
        args = self.coordinated_fixture(2, 2)
        before = self.catalog.read_bytes()
        for key in ("expected_writer_sha256", "expected_plan_sha256"):
            with self.subTest(key=key):
                with self.assertRaises(writer.ReplacementError):
                    dispatch.execute_fixture(self.root, **dict(args, **{key: "0"*64}))
        for relative in ("staging/plan.json", "staging/confirmation.json",
                         f"state/admin-publish/page-replacements/{'a'*32}/prepared.png",
                         f"inbox/replacement-{'a'*32}-{self.activity}-2.png",
                         "state/drive-ingest/.page-replacement-reservations/active/1.json"):
            with self.subTest(relative=relative):
                path = self.root / relative
                raw = path.read_bytes()
                path.write_bytes(raw + b"drift")
                with self.assertRaises((ValueError, reservation.Block)):
                    dispatch.execute_fixture(self.root, **args)
                self.assertFalse((self.root / dispatch.START).exists())
                self.assert_no_intent(before)
                path.write_bytes(raw)

    def test_coordinated_failure_leaves_start_and_blocks_replay(self):
        args = self.coordinated_fixture(2, 2)
        before = self.catalog.read_bytes()
        with mock.patch.object(writer, "derivatives", side_effect=writer.ReplacementError("injected")):
            with self.assertRaisesRegex(writer.ReplacementError, "injected"):
                dispatch.execute_fixture(self.root, **args)
        self.assert_no_intent(before)
        self.assertTrue((self.root / dispatch.START).is_file())
        self.assertFalse((self.root / dispatch.RESULT).exists())
        with self.assertRaisesRegex(writer.ReplacementError, "already attempted"):
            dispatch.execute_fixture(self.root, **args)

    def test_coordinated_plan_drift_before_commit(self):
        args = self.coordinated_fixture(2, 2)
        before = self.catalog.read_bytes()
        real_write = writer.write_new

        def drift(path, data, mode=0o600):
            real_write(path, data, mode)
            if path.name.startswith(".catalog.replacement-"):
                plan = self.root / "staging/plan.json"
                plan.write_bytes(plan.read_bytes() + b"drift")

        with mock.patch.object(writer, "write_new", side_effect=drift):
            with self.assertRaisesRegex(writer.ReplacementError, "bound evidence drift"):
                dispatch.execute_fixture(self.root, **args)
        self.assertEqual(self.catalog.read_bytes(), before)
        self.assertTrue((self.state / "requests" / ("a"*32) / "intent.json").is_file())
        self.assertFalse((self.root / dispatch.RESULT).exists())


    def release_v2_fixture(self, args):
        """Synthetic retained evidence, not the independent public-consumer gate."""
        binding = args["expected_binding"]
        token, activity = binding["request_id"], binding["activity_id"]
        stage = self.root / "staging" / token
        plan = writer.decode((stage / "plan.json").read_bytes())
        result_raw = (stage / "worker-result.json").read_bytes()
        outcome = "NO_CHANGE" if writer.decode(result_raw)["status"] == "NO_CHANGE" else "COMMITTED"
        raw = self.catalog.read_bytes()
        termination = publication.canonical({"request_id": token, "pid": 1, "exitcode": 0,
                        "plan_sha256": writer.digest((stage / "plan.json").read_bytes()),
                        "receipt_sha256": writer.digest(result_raw)})
        local = {"outcome": outcome, "catalog_sha256": writer.digest(raw),
                 "writer_receipt_sha256": writer.digest(result_raw),
                 "termination_sha256": writer.digest(termination)}
        old_paths, new_paths, entry = publication.catalog_delta(
            (stage / "old-catalog.json").read_bytes(), raw, binding, local)
        xml = (stage / "candidate.xml").read_bytes()
        media = {url: publication.fixture_identity((self.root / "public" / url[1:]).read_bytes())
                 for url in old_paths | new_paths}
        evidence = {"request_id": token, "catalog_sha256": writer.digest(raw),
                    "sitemap_sha256": writer.digest(xml),
                    "responses": {"/catalog.json": publication.fixture_identity(raw),
                                  "/sitemap.xml": publication.fixture_identity(xml), **media},
                    "orders": {"detail": [p["preview"] for p in entry["pages"]],
                               "print": [p["print"] for p in entry["pages"]],
                               "zip": [p["print"] for p in entry["pages"]]}}
        public = {"catalog_sha256": evidence["catalog_sha256"], "sitemap_sha256": evidence["sitemap_sha256"],
                  "public_evidence_sha256": writer.digest(publication.canonical(evidence))}
        with reservation.locked_store(self.lock, os.geteuid(), os.getegid()) as store:
            for name, data in (("termination.json", termination), ("result-catalog.json", raw),
                               ("sitemap-apply-intent.json", publication.sitemap_intent(binding, plan)),
                               ("sitemap-apply-receipt.json", publication.sitemap_receipt(binding, plan))):
                publication.write_once(stage / name, data)
            request = self.root / retained.ADMIN / token / "request.json"
            record = writer.decode(request.read_bytes())
            record["state"] = "NO_CHANGE" if outcome == "NO_CHANGE" else "VERIFIED"
            request.write_bytes(writer.encoded(record))
            store.advance(binding, "DISPATCH_INTENT", "LOCAL_VERIFIED", local)
            store.advance(binding, "LOCAL_VERIFIED", "SITEMAP_READY", publication.sitemap_evidence(plan, local))
            store.advance(binding, "SITEMAP_READY", "PUBLIC_VERIFIED", public)
            (self.root / "public/sitemap.xml").write_bytes(xml)
            store.release(binding, {"terminal_evidence_sha256": writer.digest(publication.canonical(public))})
        history = writer.scan_history(self.root, self.state, self.state / "requests")
        terminal = reservation.decode((self.root / "state/drive-ingest" / reservation.ROOT_NAME
                                       / token / "5.json").read_bytes())
        prefix = retained.next_prefix(args["expected_prefix_sha256"], token, {
            "terminal_sha256": reservation.digest_record(terminal),
            "files": {p.name: writer.digest(p.read_bytes()) for p in stage.iterdir()},
            "history_sha256": retained.history_identity(history)})
        return prefix

    def execute_v2_fixture(self, args):
        process = self.dispatch_process(args)
        self.assertEqual(process.returncode, 0, process.stderr)
        return writer.decode(process.stdout.encode())

    def test_v2_composes_actual_replacements_and_no_change(self):
        args = self.coordinated_fixture(2, 1, prefix=retained.EMPTY_PREFIX)
        self.assertEqual(self.execute_v2_fixture(args)["status"], "COMMITTED_LOCAL_ONLY")
        prefix = self.release_v2_fixture(args)
        old = {p: p.read_bytes() for directory in ("originals", "public/media")
               for p in (self.root / directory).rglob("*") if p.is_file()}
        # Ordinary new-ID import and metadata-only edit in between commits.
        writer.importer.import_activity([self.root / "inbox" / "old-0.png",
                                         self.root / "inbox" / "old-1.png"], self.root,
                                        {"id": "1234567", "title": "New activity", "character": "",
                                         "category": "tiere", "age": "3-6", "difficulty": "easy", "language": "de"})
        entries = json.loads(self.catalog.read_bytes())
        next(e for e in entries if e["id"] == self.activity)["title"] = "Edited title"
        self.catalog.write_bytes(writer.encoded(entries))
        args = self.coordinated_fixture(None, 1, token="b"*32, offset=80, prefix=prefix)
        self.assertEqual(self.execute_v2_fixture(args)["status"], "COMMITTED_LOCAL_ONLY")
        prefix = self.release_v2_fixture(args)
        args = self.coordinated_fixture(None, 1, token="c"*32, offset=80, prefix=prefix)
        self.assertEqual(self.execute_v2_fixture(args), {"status": "NO_CHANGE"})
        with self.assertRaisesRegex(writer.ReplacementError, "already attempted"):
            dispatch.execute_fixture_v2(self.root, **args)
        prefix = self.release_v2_fixture(args)
        args = self.coordinated_fixture(None, 2, token="e"*32, offset=120, prefix=prefix)
        self.assertEqual(self.execute_v2_fixture(args)["status"], "COMMITTED_LOCAL_ONLY")
        prefix = self.release_v2_fixture(args)
        self.activity = "1234567"
        args = self.coordinated_fixture(None, 2, token="d"*32, offset=100, prefix=prefix)
        self.assertEqual(self.execute_v2_fixture(args)["status"], "COMMITTED_LOCAL_ONLY")
        for path, data in old.items():
            self.assertEqual(path.read_bytes(), data)
        self.assertEqual(len(writer.scan_history(self.root, self.state, self.state / "requests")), 4)
        self.assertEqual(next(e for e in json.loads(self.catalog.read_bytes()) if e["id"] == "0123456")["title"],
                         "Edited title")

    def test_production_worker_admission_and_once_only_dispatch(self):
        if os.geteuid() == 0:
            self.skipTest("production worker must run non-root")
        args = self.coordinated_fixture(2, 2, prefix=retained.EMPTY_PREFIX, production=True)
        import shutil
        with tempfile.TemporaryDirectory() as shipping:
            ship = Path(shipping)
            for name in (*dispatch.SOURCE_FILES, "coloring_pages_replacement_history_v2.py",
                         "coloring_pages_replacement_runtime.py", "coloring-pages-replacement"):
                shutil.copyfile(ROOT / "tools" / name, ship / name)
            for name in dispatch.COUNTERPART_PINS:
                shutil.copyfile(ROOT / "tests/fixtures/rpi5-replacement" / name, ship / name)
            lock = self.lock.stat()
            envelope = {"binding":args["expected_binding"], "plan_sha256":args["expected_plan_sha256"],
                        "writer_sha256":args["expected_writer_sha256"], "prefix_sha256":args["expected_prefix_sha256"],
                        "lock":{"device":lock.st_dev,"inode":lock.st_ino,"uid":lock.st_uid,"gid":lock.st_gid}}
            code = ("import sys, pathlib; sys.path.insert(0,sys.argv[1]); "
                    "import coloring_pages_replacement_runtime as r; "
                    "r.ROOT=pathlib.Path(sys.argv[2]); r.LOCK=r.ROOT/'state/drive-ingest/.lock'; "
                    "import runpy; sys.argv=['worker','--execute']; "
                    "runpy.run_path(sys.path[0]+'/coloring-pages-replacement',run_name='__main__')")
            # Root override exists only in this isolated test process, not the CLI.
            def invoke(value):
                return subprocess.run([sys.executable, "-c", code, shipping, str(self.root)],
                    input=publication.canonical(value), capture_output=True, timeout=60)
            before = self.catalog.read_bytes()
            wrong = dict(envelope, lock=dict(envelope["lock"], inode=lock.st_ino + 1))
            self.assertNotEqual(invoke(wrong).returncode, 0)
            self.assertEqual(self.catalog.read_bytes(), before)
            with self.lock.open("rb") as held:
                fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.assertNotEqual(invoke(envelope).returncode, 0)
            result = invoke(envelope)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "COMMITTED_LOCAL_ONLY")
            after = self.catalog.read_bytes()
            self.assertNotEqual(after, before)
            self.assertNotEqual(invoke(envelope).returncode, 0)
            self.assertEqual(self.catalog.read_bytes(), after)

    def test_v2_retained_drift_and_stale_prefix_block_dispatch(self):
        args = self.coordinated_fixture(2, 2, prefix=retained.EMPTY_PREFIX)
        self.assertEqual(self.execute_v2_fixture(args)["status"], "COMMITTED_LOCAL_ONLY")
        prefix = self.release_v2_fixture(args)
        args = self.coordinated_fixture(None, 1, token="b"*32, prefix=prefix)
        before = self.catalog.read_bytes()
        for relative in ("staging/" + "a"*32 + "/worker-result.json",
                         "staging/" + "a"*32 + "/categories.json",
                         "staging/" + "a"*32 + "/result-catalog.json"):
            with self.subTest(relative=relative):
                path = self.root / relative
                raw = path.read_bytes()
                path.write_bytes(raw + b"drift")
                with self.assertRaises((ValueError, reservation.Block)):
                    dispatch.execute_fixture_v2(self.root, **args)
                self.assertEqual(self.catalog.read_bytes(), before)
                self.assertFalse((self.root / "staging" / ("b"*32) / "worker-start.json").exists())
                path.write_bytes(raw)
        orphan = self.root / "staging" / ("f"*32)
        orphan.mkdir(mode=0o700)
        with self.assertRaisesRegex(writer.ReplacementError, "orphan"):
            dispatch.execute_fixture_v2(self.root, **args)
        orphan.rmdir()
        lost = self.root / "staging" / ("a"*32) / "termination.json"
        saved = lost.read_bytes()
        lost.unlink()
        with self.assertRaisesRegex(writer.ReplacementError, "incomplete retained stage"):
            dispatch.execute_fixture_v2(self.root, **args)
        publication.write_once(lost, saved)
        with self.assertRaisesRegex(writer.ReplacementError, "prefix"):
            dispatch.execute_fixture_v2(self.root, **dict(args, expected_prefix_sha256=retained.EMPTY_PREFIX))
        self.assertFalse((self.root / "staging" / ("b"*32) / "worker-start.json").exists())

    def test_current_pointer_rollback_and_fork_fail_closed(self):
        self.setup_activity(2)
        stable = self.catalog.read_bytes()
        self.execute(self.stage(2))
        first = self.catalog.read_bytes()
        self.execute(self.stage(2, "b"*32, offset=60))
        current = self.catalog.read_bytes()
        for old in (stable, first):
            self.catalog.write_bytes(old)
            request = self.stage(1, "c"*32, offset=70)
            with self.assertRaisesRegex(writer.ReplacementError, "committed tip"):
                self.execute(request)
        self.catalog.write_bytes(current)
        # Simulate independently valid fork records to exercise chain topology.
        history = writer.scan_history(self.root, self.state, self.state / "requests")
        items = list(history.items())
        root_key, root_evidence = next((k, v) for k, v in items if v[0]["request_id"] == "a"*32)
        other_key, other_evidence = next((k, v) for k, v in items if v[0]["request_id"] == "b"*32)
        fork = dict(other_evidence[0], prior_pointers=root_evidence[0]["prior_pointers"])
        with mock.patch.object(writer, "validate_prior_job", side_effect=lambda r, s, p, read:
                               (root_key, root_evidence) if p.name == "a"*32 else
                               (other_key, (fork, other_evidence[1], other_evidence[2]))):
            with self.assertRaisesRegex(writer.ReplacementError, "forked"):
                writer.scan_history(self.root, self.state, self.state / "requests")


if __name__ == "__main__":
    unittest.main()
