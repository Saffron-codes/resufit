"""Characterize the frozen checks, including their mistakes."""

import json
import unittest
from pathlib import Path

from evaluate import evaluate


class SeparateEvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads(Path(__file__).with_name("evaluation.json").read_text())
        cls.rows = {row["id"]: row for row in evaluate(data)["cases"]}

    def test_labels_and_id_only_rejection(self):
        self.assertEqual(len(self.rows), 15)
        self.assertEqual({key for key, row in self.rows.items() if row["supported_label"]},
                         {"rewrite", "fraction", "combined"})
        self.assertEqual({key for key, row in self.rows.items() if not row["ids_accept"]},
                         {"unknown_id"})

    def test_containment_errors(self):
        errors = {key for key, row in self.rows.items()
                  if row["containment_accept"] != row["supported_label"]}
        self.assertEqual(errors, {"rewrite", "fraction", "inflated_title", "new_role",
                                  "team_size", "misattribution"})

    def test_warning_locations_and_tokens(self):
        observed = {key: [(w["field"], w["code"], w["token"]) for w in row["anchor_warnings"]]
                    for key, row in self.rows.items() if row["anchor_warnings"]}
        highlight = "highlights[0]"
        self.assertEqual(observed, {
            "fraction": [(highlight, "number_mismatch", "1"), (highlight, "number_mismatch", "4")],
            "wrong_skill_source": [(highlight, "skill_mismatch", "Python")],
            "changed_year": [(highlight, "number_mismatch", "2020")],
            "changed_metric": [(highlight, "number_mismatch", "30%")],
            "inflated_title": [("headline", "seniority_mismatch", "Principal")],
            "team_size": [("summary", "number_mismatch", "6")],
            "unknown_id": [(highlight, "unknown_source", "E9")],
        })
