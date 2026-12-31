"""Run the source-only count Worker contract suite in the normal CI unittest job."""
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CountWorkerNodeTests(unittest.TestCase):
    def test_count_worker(self):
        node = shutil.which("node")
        self.assertIsNotNone(node, "Node.js is required for the count Worker tests")
        result = subprocess.run(
            [
                node,
                "--test",
                "tests/test_count_worker.mjs",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            timeout=40,
            check=False,
        )
        self.assertEqual(
            result.returncode,
            0,
            "Worker tests failed:\n" + result.stdout + "\n" + result.stderr,
        )


if __name__ == "__main__":
    unittest.main()
