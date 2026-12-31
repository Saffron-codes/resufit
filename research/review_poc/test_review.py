import json
import unittest
from pathlib import Path

from review import Review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        fixture = Path(__file__).resolve().parents[1] / "grounding_poc" / "evaluation.json"
        data = json.loads(fixture.read_text())
        self.records = data["records"]
        self.draft = next(case["draft"] for case in data["cases"] if case["id"] == "combined")
        self.review = Review(self.draft, self.records)

    def approve_all(self):
        for row in self.review.rows():
            self.review.approve(row["field"])

    def test_review_requires_every_claim_even_when_warnings_are_empty(self):
        rows = self.review.rows()
        self.assertEqual([row["field"] for row in rows], ["headline", "summary", "highlights[0]"])
        self.assertEqual(rows[1]["evidence"], [self.records[0], self.records[2]])
        for row in rows:
            self.assertFalse(row["warnings"])
            self.assertFalse(row["approved"])
            with self.assertRaises(ValueError):
                self.review.finish()
            self.review.approve(row["field"])
        self.assertEqual(self.review.finish(), self.draft)

    def test_citation_change_recomputes_warnings_and_resets_only_that_approval(self):
        self.approve_all()
        self.review.edit("summary", self.draft["summary"], ["E3"])
        rows = self.review.rows()
        self.assertEqual([row["approved"] for row in rows], [True, False, True])
        self.assertEqual(rows[1]["warnings"], [
            {"field": "summary", "code": "skill_mismatch", "token": "Python"}
        ])
        with self.assertRaises(ValueError):
            self.review.finish()
        self.review.edit("summary", "Tested export workflows.", ["E3"])
        self.assertEqual(self.review.rows()[1]["warnings"], [])
        self.review.approve("summary")
        self.assertEqual(self.review.finish()["summary_source_ids"], ["E3"])

    def test_warning_does_not_override_human_approval(self):
        self.approve_all()
        self.review.edit("highlights[0]", "Reduced report latency by 1/4.", ["E2"])
        self.assertEqual([w["token"] for w in self.review.rows()[2]["warnings"]], ["1", "4"])
        with self.assertRaises(ValueError):
            self.review.finish()
        self.review.approve("highlights[0]")
        self.assertEqual(self.review.finish()["highlights"][0]["source_ids"], ["E2"])

    def test_removing_highlights_preserves_surviving_approvals_and_warning_fields(self):
        self.draft["highlights"].extend([
            {"text": "Reduced report latency by 1/4.", "source_ids": ["E2"]},
            {"text": "Built Python reports.", "source_ids": ["E1"]},
        ])
        review = Review(self.draft, self.records)
        for field in ("headline", "summary", "highlights[0]", "highlights[2]"):
            review.approve(field)
        review.remove_highlight("highlights[0]")
        rows = review.rows()[2:]
        self.assertEqual([row["approved"] for row in rows], [False, True])
        self.assertEqual(rows[0]["warnings"][0]["field"], "highlights[0]")
        with self.assertRaises(ValueError):
            review.finish()
        review.remove_highlight("highlights[0]")
        self.assertEqual(review.finish()["highlights"], self.draft["highlights"][2:])
        review.remove_highlight("highlights[0]")
        self.assertEqual(review.finish()["highlights"], [])
        for field in ("headline", "summary", "highlights[0]"):
            with self.assertRaises(ValueError):
                review.remove_highlight(field)

    def test_invalid_edits_are_atomic(self):
        self.approve_all()
        for args in [
            ("other", "Analyst", ["E1"]), ("headline", "   ", ["E1"]),
            ("headline", "Analyst", []), ("summary", "Analyst", ["E1", "E9"]),
            ("summary", "Analyst", "E1"), ("summary", "x" * 2001, ["E1"]),
            ("highlights[0]", "x" * 1001, ["E1"]),
        ]:
            with self.subTest(field=args[0]), self.assertRaises(ValueError):
                self.review.edit(*args)
        with self.assertRaises(ValueError):
            self.review.approve("highlights[-1]")
        self.assertEqual(self.review.finish(), self.draft)

    def test_inputs_and_snapshots_cannot_mutate_review(self):
        self.draft["summary_source_ids"].clear()
        self.records[0]["text"] = "Changed"
        ids = ["E1"]
        self.review.edit("headline", "Analyst", ids)
        ids.clear()
        row = self.review.rows()[0]
        row["evidence"][0]["text"] = "Changed"
        row["source_ids"].clear()
        self.assertIn("Moss Quay", self.review.rows()[0]["evidence"][0]["text"])
        self.approve_all()
        self.review.finish()["headline_source_ids"].clear()
        self.assertEqual(self.review.finish()["headline_source_ids"], ["E1"])
        self.assertEqual(self.review.finish()["summary_source_ids"], ["E1", "E3"])


if __name__ == "__main__":
    unittest.main()
