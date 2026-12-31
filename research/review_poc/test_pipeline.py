import json
import unittest
from unittest.mock import patch

import pipeline
from backend import RequestError


class PipelineTests(unittest.TestCase):
    def test_only_ranked_records_reach_fixture(self):
        with patch.object(pipeline, "_fixture_response", wraps=pipeline._fixture_response) as fake:
            result = pipeline.run_job("K01")
        self.assertEqual(result["missing_skills"], [])
        records = result["records"]
        self.assertEqual([r["id"] for r in records], ["H01", "H02", "H05"])
        for record in records:
            self.assertEqual(set(record), {"id", "category", "text"})
        payload = fake.call_args.args[0]
        self.assertEqual(json.loads(payload["input"][0]["content"]), {
            "job_description": result["job"]["query"], "records": records,
        })

    def test_all_drafts_quote_only_submitted_records_offline(self):
        with patch("backend.urlopen", side_effect=AssertionError("Unexpected network call")):
            for job in pipeline.jobs():
                with self.subTest(job=job["id"]):
                    result = pipeline.run_job(job["id"])
                    self.assertEqual(result["job"], job)
                    if not result["records"]:
                        self.assertIsNone(result["draft"])
                        continue
                    first, *others = result["records"]
                    draft = result["draft"]
                    self.assertEqual(draft["headline_source_ids"], [first["id"]])
                    self.assertEqual(draft["summary_source_ids"], [first["id"]])
                    self.assertEqual(draft["summary"], first["text"])
                    self.assertEqual(draft["highlights"], [
                        {"text": r["text"], "source_ids": [r["id"]]} for r in others
                    ])

    def test_weak_match_remains_visible_without_inventing_required_skills(self):
        result = pipeline.run_job("K08")
        self.assertEqual(result["job"]["relevant_ids"], [])
        self.assertEqual(result["draft"]["summary_source_ids"], ["H13"])
        self.assertEqual(result["missing_skills"], ["Rust", "Embedded Linux", "Kernel Modules"])
        self.assertNotIn("Rust", json.dumps(result["draft"]))

    def test_empty_retrieval_and_unknown_job_skip_drafting(self):
        with patch.object(pipeline, "_fixture_response") as fake:
            result = pipeline.run_job("K09")
            self.assertEqual(result["records"], [])
            self.assertEqual(result["missing_skills"], ["Neo4j", "Cypher"])
            self.assertIsNone(result["draft"])
            with self.assertRaises(ValueError):
                pipeline.run_job("missing")
            fake.assert_not_called()

    def test_backend_rejects_real_but_unsubmitted_record(self):
        response = pipeline._fixture_response

        def wrong_citation(payload):
            result = response(payload)
            content = result["output"][0]["content"][0]
            draft = json.loads(content["text"])
            draft["summary_source_ids"] = ["H22"]
            content["text"] = json.dumps(draft)
            return result

        with patch.object(pipeline, "_fixture_response", wrong_citation):
            with self.assertRaises(RequestError) as error:
                pipeline.run_job("K01")
        self.assertEqual(error.exception.status, 502)

    def test_optional_filter_omits_weak_records_before_drafting(self):
        self.assertIsNone(pipeline.run_job("K08", exact_only=True)["draft"])
        result = pipeline.run_job("K01", exact_only=True)
        self.assertEqual([r["id"] for r in result["records"]], ["H01", "H02"])
        self.assertNotIn("H05", json.dumps(result["draft"]))

    def test_exact_filter_preserves_skill_punctuation_and_ignores_labels(self):
        records = [{"id": "A", "skills": ["C++"], "text": "Device drivers"},
                   {"id": "B", "skills": ["C"], "text": "Device drivers"}]
        job = {"query": "Device drivers", "required_skills": ["c"], "relevant_ids": ["A"]}
        self.assertEqual(pipeline.select_records(records, job, True), [records[1]])
