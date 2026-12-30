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


if __name__ == "__main__":
    unittest.main()
