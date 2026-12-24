"""Module import URLs must carry the target's content hash.

The live Pages deployment serves /js/* and /en/js/* with
Cache-Control: public, max-age=31536000, immutable (see the Pages
_headers used at cutover), while the origin nginx serves .mjs as
no-cache. A browser that has cached a module under an unversioned URL
therefore keeps executing that copy for up to a year, no matter what is
deployed later. That is exactly how the #717 basket-key fix never
reached real browsers: print-basket-storage.mjs changed, but the
import specifier "./print-basket-storage.mjs" did not, so cached EN
pages kept running the old module with the legacy English basket key.

Following the pattern the HTML pages already use for top-level assets
(?v=<sha256[:16]> of the file), every relative import between js/
modules must carry ?v= equal to the target file's content hash, and
the HTML entry points must carry the entry module's hash. Changing any
module then changes every URL that (transitively) loads it.
"""

import hashlib
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = re.compile(r'"\./([A-Za-z0-9._-]+)(?:\?v=([0-9a-f]+))?"')


def version(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


class ModuleImportVersionTests(unittest.TestCase):
    def test_every_relative_import_is_versioned_with_target_hash(self):
        js_root = ROOT / "js"
        checked = 0
        for module in sorted(js_root.glob("*.mjs")):
            source = module.read_text(encoding="utf-8")
            for target, found in SPEC.findall(source):
                target_path = js_root / target
                if not target_path.exists():
                    continue
                checked += 1
                self.assertEqual(
                    found,
                    version(target_path),
                    f"{module.name} imports {target} without its current "
                    f"content hash (?v={found!r})",
                )
        self.assertGreater(checked, 50)

    def test_html_entry_versions_match_module_hashes(self):
        entries = {
            "print-basket-ui.mjs": version(ROOT / "js" / "print-basket-ui.mjs"),
            "kita-package.mjs": version(ROOT / "js" / "kita-package.mjs"),
            "kita-packages.mjs": version(ROOT / "js" / "kita-packages.mjs"),
        }
        seen = set()
        for page in sorted(ROOT.glob("*.html")):
            text = page.read_text(encoding="utf-8")
            for name, expected in entries.items():
                for found in re.findall(re.escape(name) + r"\?v=([0-9a-f]+)", text):
                    seen.add(name)
                    self.assertEqual(
                        found, expected,
                        f"{page.name} loads {name}?v={found}, expected {expected}",
                    )
        self.assertEqual(seen, set(entries))


if __name__ == "__main__":
    unittest.main()
