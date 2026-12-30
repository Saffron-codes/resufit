import json
import os
import unittest
from unittest.mock import patch

from backend import RequestError, create_draft, extract_output, provider_payload, validate_request


FICTIONAL = {
    "job_description": "Seeking an Android developer with Kotlin and accessibility experience.",
    "records": [{"id": "R1", "category": "experience", "text": "Built accessible Android screens with Kotlin at Example Studio."}],
}
DRAFT = {"headline": "Android Developer", "summary": "Kotlin developer.",
         "highlights": [{"text": "Built accessible Android screens.", "source_ids": ["R1"]}]}


def provider_response(draft=DRAFT):
    return {"status": "completed", "output": [{"type": "message", "content": [
        {"type": "output_text", "text": json.dumps(draft)}]}]}


class BackendTests(unittest.TestCase):
    def test_valid_request_and_minimal_provider_payload(self):
        data = validate_request(FICTIONAL)
        payload = provider_payload(data, "example-model")
        self.assertFalse(payload["store"])
        self.assertEqual(payload["text"]["format"]["strict"], True)
        self.assertEqual(json.loads(payload["input"][0]["content"]), data)

    def test_unverified_or_duplicate_records_rejected(self):
        with self.assertRaises(RequestError):
            validate_request({**FICTIONAL, "records": []})
        with self.assertRaises(RequestError):
            validate_request({**FICTIONAL, "records": FICTIONAL["records"] * 2})

    def test_unknown_source_is_rejected(self):
        wrong = {**DRAFT, "highlights": [{"text": "Unsupported claim", "source_ids": ["R2"]}]}
        with self.assertRaises(RequestError):
            extract_output(provider_response(wrong), {"R1"})

    def test_provider_is_called_with_server_key(self):
        observed = []
        with patch.dict(os.environ, {"OPENAI_API_KEY": "test-only-secret", "OPENAI_MODEL": "example-model"}):
            result = create_draft(FICTIONAL, lambda payload, key: (observed.append((payload, key)), provider_response())[1])
        self.assertEqual(result, DRAFT)
        self.assertEqual(observed[0][1], "test-only-secret")
        self.assertNotIn("test-only-secret", json.dumps(observed[0][0]))

    def test_incomplete_response_rejected(self):
        with self.assertRaises(RequestError):
            extract_output({"status": "incomplete", "output": []}, {"R1"})


if __name__ == "__main__":
    unittest.main()
