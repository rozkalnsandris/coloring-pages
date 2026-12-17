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


class ReplacementWriterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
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
        current = json.loads(self.catalog.read_bytes())[0]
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


if __name__ == "__main__":
    unittest.main()
