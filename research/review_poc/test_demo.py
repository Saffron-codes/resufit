import json
from pathlib import Path
import subprocess
import sys
import unittest


def run_demo(*args, commands=""):
    return subprocess.run(
        [sys.executable, str(Path(__file__).with_name("demo.py")), *args],
        input=commands, text=True, capture_output=True, timeout=15,
    )


class DemoTests(unittest.TestCase):
    def test_discover_jobs(self):
        result = run_demo()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("K01", result.stderr)
        self.assertIn("K10", result.stderr)

    def test_correct_recheck_and_finish(self):
        result = run_demo("K01", commands="""finish
remove 4
approve 1
approve 2
approve 3
edit 2 H99 Invalid citation
edit 2 H01 Senior Kotlin developer
finish
edit 2 H01,H02 Built inventory screens and scheduled mobile synchronization.
approve 2
finish
""")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("seniority_mismatch", result.stderr)
        draft = json.loads(result.stdout)
        self.assertEqual(draft["summary_source_ids"], ["H01", "H02"])
        self.assertEqual(draft["summary"], "Built inventory screens and scheduled mobile synchronization.")
        self.assertEqual([item["source_ids"] for item in draft["highlights"]], [["H02"]])

    def test_weak_match_can_be_discarded(self):
        result = run_demo("K08", commands="quit\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("No exact skill match in selected records for Rust", result.stderr)
        self.assertIn("H13", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_empty_retrieval_and_interrupted_review_emit_nothing(self):
        for job, commands, message in [
            ("K09", "", "No evidence retrieved"),
            ("K01", "approve 0\nfinish\n", "Choose a displayed claim number"),
        ]:
            with self.subTest(job=job):
                result = run_demo(job, commands=commands)
                self.assertEqual(result.returncode, 1)
                self.assertIn(message, result.stderr)
                self.assertEqual(result.stdout, "")
