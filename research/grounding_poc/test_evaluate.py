import json
import unittest
from pathlib import Path

from evaluate import evaluate


class GroundingProofTests(unittest.TestCase):
    def test_labels_and_baselines_expose_source_id_gap(self):
        data = json.loads(Path(__file__).with_name("cases.json").read_text())
        result = evaluate(data)
        self.assertEqual(len(result["cases"]), 11)
        self.assertEqual(result["totals"]["ids"], {
            "unsupported_rejected": 1, "unsupported_total": 8,
            "supported_accepted": 3, "supported_total": 3,
        })
        self.assertEqual(result["totals"]["containment"], {
            "unsupported_rejected": 6, "unsupported_total": 8,
            "supported_accepted": 1, "supported_total": 3,
        })
        self.assertEqual(result["totals"]["anchors"], {
            "unsupported_rejected": 7, "unsupported_total": 8,
            "supported_accepted": 2, "supported_total": 3,
        })

    def test_summary_and_headline_are_not_checked_by_highlight_containment(self):
        data = json.loads(Path(__file__).with_name("cases.json").read_text())
        rows = {row["id"]: row for row in evaluate(data)["cases"]}
        self.assertTrue(rows["unsupported_summary"]["containment_accept"])
        self.assertTrue(rows["unsupported_headline"]["containment_accept"])
        self.assertFalse(rows["paraphrase_supported"]["containment_accept"])

    def test_anchor_warnings_cover_all_claim_fields_and_show_limits(self):
        data = json.loads(Path(__file__).with_name("cases.json").read_text())
        rows = {row["id"]: row for row in evaluate(data)["cases"]}
        self.assertEqual(rows["unsupported_summary"]["anchor_warnings"],
                         [{"field": "summary", "code": "number_mismatch", "token": "20"}])
        self.assertEqual(rows["unsupported_headline"]["anchor_warnings"],
                         [{"field": "headline", "code": "seniority_mismatch", "token": "Staff"}])
        self.assertEqual(rows["invented_metric"]["anchor_warnings"],
                         [{"field": "highlights[0]", "code": "number_mismatch", "token": "40%"}])
        self.assertTrue(rows["supported_alias"]["anchor_warnings"])  # False warning.
        self.assertEqual(rows["unsupported_unanchored"]["anchor_warnings"], [])  # Miss.


if __name__ == "__main__":
    unittest.main()
