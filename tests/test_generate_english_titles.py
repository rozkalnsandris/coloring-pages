"""Runs the Node generator tests when Node is available (CI source job
has no Node; the preview job and the Pi do). The Pages sync itself fails
closed if the generator errors, which is the production guard."""
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("node"), "node not available")
class GenerateEnglishTitlesTests(unittest.TestCase):
    def test_node_generator_tests_pass(self):
        result = subprocess.run(
            ["node", "--test", "tests/generate-english-titles.test.mjs"],
            cwd=ROOT, capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
