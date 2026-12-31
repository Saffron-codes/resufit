"""Freeze the observed limits of the headline/summary grounding comparison."""

import json
import unittest
from pathlib import Path

from evaluate import evaluate


class HeadlineSummaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture = Path(__file__).with_name("headline_summary.json")
        cls.result = evaluate(json.loads(fixture.read_text()))
        cls.rows = {row["id"]: row for row in cls.result["cases"]}

    def test_id_and_highlight_checks_miss_valid_but_unsupported_citations(self):
        self.assertEqual(len(self.rows), 11)
        self.assertEqual(self.result["totals"]["ids"], {
            "unsupported_rejected": 0, "unsupported_total": 8,
            "supported_accepted": 3, "supported_total": 3,
        })
        self.assertEqual(self.result["totals"]["containment"],
                         self.result["totals"]["ids"])

    def test_anchor_warnings_find_some_mismatches_and_miss_semantics(self):
        self.assertEqual(self.result["totals"]["anchors"], {
            "unsupported_rejected": 3, "unsupported_total": 8,
            "supported_accepted": 3, "supported_total": 3,
        })
        self.assertEqual({case_id: [(w["field"], w["code"], w["token"])
                                    for w in row["anchor_warnings"]]
                          for case_id, row in self.rows.items() if row["anchor_warnings"]}, {
            "headline_inflated_rank": [("headline", "seniority_mismatch", "Principal")],
            "summary_wrong_source": [("summary", "skill_mismatch", "Python")],
            "summary_invented_metric": [("summary", "number_mismatch", "30%")],
        })


if __name__ == "__main__":
    unittest.main()
