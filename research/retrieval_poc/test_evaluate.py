import tempfile
import unittest
from pathlib import Path

from evaluate import canonical_skill, evaluate, lexical_scores, load_corpus, load_vectors


class RetrievalProofTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = load_corpus(Path(__file__).with_name("corpus.json"))

    def test_labels_and_record_ids_are_valid(self):
        result = evaluate(self.corpus, budget_chars=650, top_k=3)
        self.assertEqual(result["unsupported_required_skills"]["J05"], ["Kubernetes", "Terraform"])
        lexical = next(row for row in result["methods"] if row["method"] == "lexical")
        self.assertEqual(lexical["selected"]["J05"], [])

    def test_exact_skill_match_does_not_use_substrings(self):
        records = [{"id": "JAVA", "text": "Unrelated work", "skills": ["Java"]},
                   {"id": "JS", "text": "Unrelated work", "skills": ["JavaScript"]}]
        job = {"query": "JavaScript", "required_skills": ["JavaScript"]}
        scores = lexical_scores(records, job)
        self.assertGreater(scores["JS"], scores["JAVA"])
        self.assertNotEqual(canonical_skill("JavaScript"), canonical_skill("Java"))

    def test_vectors_require_matching_ids_and_finite_dimensions(self):
        records = {r["id"]: [0.5, 0.5] for r in self.corpus["records"]}
        jobs = {j["id"]: [0.5, 0.5] for j in self.corpus["jobs"]}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "vectors.json"
            path.write_text(__import__("json").dumps({"records": records, "jobs": jobs}))
            self.assertEqual(len(load_vectors(path, self.corpus)["records"]), len(records))
            records.pop("R01")
            path.write_text(__import__("json").dumps({"records": records, "jobs": jobs}))
            with self.assertRaises(ValueError):
                load_vectors(path, self.corpus)

    def test_heldout_corpus_is_separate_and_labels_are_valid(self):
        heldout = load_corpus(Path(__file__).with_name("heldout_corpus.json"))
        self.assertFalse({r["id"] for r in self.corpus["records"]} &
                         {r["id"] for r in heldout["records"]})
        self.assertFalse({j["id"] for j in self.corpus["jobs"]} &
                         {j["id"] for j in heldout["jobs"]})
        self.assertEqual(len(heldout["records"]), 24)
        self.assertEqual(len(heldout["jobs"]), 10)
        self.assertEqual(sum(len(job["relevant_ids"]) for job in heldout["jobs"]), 13)

    def test_heldout_exposes_unsupported_and_paraphrase_limits(self):
        heldout = load_corpus(Path(__file__).with_name("heldout_corpus.json"))
        result = evaluate(heldout, budget_chars=650, top_k=3)
        lexical = next(row for row in result["methods"] if row["method"] == "lexical")
        self.assertEqual(result["unsupported_required_skills"]["K08"],
                         ["Rust", "Embedded Linux", "Kernel Modules"])
        self.assertEqual(lexical["selected"]["K09"], [])
        self.assertIn("H13", lexical["selected"]["K08"])  # Generic embedded wording is a false match.
        self.assertEqual(lexical["selected"]["K05"][0], "H13")  # Exact C outranks C++ firmware.
        self.assertNotIn("H21", lexical["selected"]["K02"])
        self.assertNotIn("H22", lexical["selected"]["K01"])


if __name__ == "__main__":
    unittest.main()
