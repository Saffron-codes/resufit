import contextlib
import io
import json
import os
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError

from harness import (
    FICTIONAL_INPUT,
    LiveTransport,
    ProbeError,
    StaticTransport,
    main,
    payload_for,
    run_probe,
)


class FakeResponse:
    def __init__(self, data, request_id="req-fictional"):
        self.data = json.dumps(data).encode()
        self.headers = {"x-request-id": request_id}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self, *_):
        return self.data


class ApiHarnessTests(unittest.TestCase):
    def test_offline_mode_never_uses_an_environment_key_or_network(self):
        output = io.StringIO()
        with patch.dict(os.environ, {"OPENAI_API_KEY": "secret-fixture"}):
            with patch("harness.urlopen", side_effect=AssertionError("network used")):
                with contextlib.redirect_stdout(output):
                    self.assertEqual(0, main([]))
        self.assertIn("Mode: offline fixture", output.getvalue())
        self.assertNotIn("secret-fixture", output.getvalue())
        self.assertEqual("completed", run_probe("fixture-model", StaticTransport(), None).status)

    def test_live_request_sends_only_the_fictional_probe_and_disables_storage(self):
        seen = []

        def fake_urlopen(request, timeout):
            seen.append((request, timeout))
            return FakeResponse(
                {
                    "status": "completed",
                    "output": [
                        {"type": "message", "content": [{"type": "output_text", "text": "Connected"}]}
                    ],
                }
            )

        with patch("harness.urlopen", side_effect=fake_urlopen):
            result = run_probe("fictional-model", LiveTransport(), "secret-fixture")
        request, timeout = seen[0]
        body = json.loads(request.data)
        self.assertEqual("POST", request.get_method())
        self.assertEqual("https://api.openai.com/v1/responses", request.full_url)
        self.assertEqual("Bearer secret-fixture", request.get_header("Authorization"))
        self.assertEqual([{"role": "user", "content": FICTIONAL_INPUT}], body["input"])
        self.assertIs(False, body["store"])
        self.assertEqual(128, body["max_output_tokens"])
        self.assertEqual(30, timeout)
        self.assertEqual("req-fictional", result.request_id)

    def test_http_error_does_not_echo_key_or_server_message(self):
        body = b'{"error":{"code":"credit_balance_exhausted","message":"secret-fixture"}}'
        error = HTTPError("https://api.openai.com/v1/responses", 429, "failure", {}, io.BytesIO(body))
        with patch("harness.urlopen", side_effect=error):
            with self.assertRaises(ProbeError) as caught:
                run_probe("fictional-model", LiveTransport(), "secret-fixture")
        self.assertIn("credit_balance_exhausted", str(caught.exception))
        self.assertNotIn("secret-fixture", str(caught.exception))

    def test_network_failure_is_reported_without_retry(self):
        with patch("harness.urlopen", side_effect=URLError("secret-fixture")) as call:
            with self.assertRaisesRegex(ProbeError, "Network request failed"):
                run_probe("fictional-model", LiveTransport(), "secret-fixture")
        self.assertEqual(1, call.call_count)

    def test_incomplete_or_empty_response_is_not_a_success(self):
        class IncompleteTransport:
            def send(self, payload, key):
                return {"status": "incomplete", "output": []}, None

        with self.assertRaisesRegex(ProbeError, "did not complete"):
            run_probe("fictional-model", IncompleteTransport(), None)

        class MalformedTransport:
            def send(self, payload, key):
                return {"status": "completed", "output": "not a list"}, None

        with self.assertRaisesRegex(ProbeError, "unexpected output shape"):
            run_probe("fictional-model", MalformedTransport(), None)


if __name__ == "__main__":
    unittest.main()
