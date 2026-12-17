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
                 for p in (self.root / path).rglob("*.png")}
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


if __name__ == "__main__":
    unittest.main()
