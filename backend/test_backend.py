import json
import os
import socket
import threading
import time
import unittest
from contextlib import contextmanager
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

import backend
import uvicorn
from backend import RequestError, create_draft, extract_output, provider_payload, validate_request


FICTIONAL = {
    "job_description": "Seeking an Android developer with Kotlin and accessibility experience.",
    "records": [{"id": "R1", "category": "experience", "text": "Built accessible Android screens with Kotlin at Example Studio."}],
}
DRAFT = {"headline": "Android Developer", "headline_source_ids": ["R1"],
         "summary": "Kotlin developer.", "summary_source_ids": ["R1"],
         "highlights": [{"text": "Built accessible Android screens.", "source_ids": ["R1"]}]}


def provider_response(draft=DRAFT):
    return {"status": "completed", "output": [{"type": "message", "content": [
        {"type": "output_text", "text": json.dumps(draft)}]}]}


@contextmanager
def live_server(app):
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.bind(("127.0.0.1", 0))
    listener.listen(128)
    port = listener.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, log_level="error", access_log=False))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
    thread.start()
    deadline = time.monotonic() + 5
    while not server.started and thread.is_alive() and time.monotonic() < deadline:
        time.sleep(0.01)
    if not server.started:
        server.should_exit = True
        thread.join(timeout=5)
        raise RuntimeError("Uvicorn did not start for the HTTP test.")
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join(timeout=5)
        listener.close()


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

    def test_headline_and_summary_need_known_sources(self):
        for field in ("headline_source_ids", "summary_source_ids"):
            with self.subTest(field=field, ids="missing"), self.assertRaises(RequestError):
                extract_output(provider_response({k: v for k, v in DRAFT.items() if k != field}), {"R1"})
            for ids in ([], ["R2"]):
                with self.subTest(field=field, ids=ids), self.assertRaises(RequestError):
                    extract_output(provider_response({**DRAFT, field: ids}), {"R1"})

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

    def test_fastapi_http_request_response_with_fake_provider(self):
        observed = []
        def fake_provider(payload, key):
            observed.append((payload, key))
            return provider_response()

        app = backend.create_app(provider=fake_provider)
        with patch.dict(os.environ, {"OPENAI_API_KEY": "fictional-test-key", "OPENAI_MODEL": "example-model"}):
            with live_server(app) as base_url:
                with urlopen(f"{base_url}/health", timeout=5) as health:
                    self.assertEqual(health.status, 200)
                    self.assertEqual(json.load(health), {"status": "ok"})
                    self.assertEqual(health.headers["Cache-Control"], "no-store")
                request = Request(f"{base_url}/v1/resumes/draft", json.dumps(FICTIONAL).encode(),
                                  {"Content-Type": "application/json"}, method="POST")
                with urlopen(request, timeout=5) as response:
                    self.assertEqual(response.status, 200)
                    self.assertEqual(json.load(response), DRAFT)
            self.assertEqual(json.loads(observed[0][0]["input"][0]["content"]), FICTIONAL)
            self.assertEqual(observed[0][1], "fictional-test-key")

    def test_blank_claims_are_rejected(self):
        for blank in ("", " \t\n"):
            for change in ({"headline": blank}, {"summary": blank},
                           {"highlights": [{"text": blank, "source_ids": ["R1"]}]}):
                with self.subTest(change=change), self.assertRaises(RequestError) as error:
                    extract_output(provider_response({**DRAFT, **change}), {"R1"})
                self.assertEqual(error.exception.status, 502)

    def test_malformed_provider_envelopes_then_success_over_http(self):
        replies = iter([
            {"status": "completed", "output": None},
            {"status": "completed", "output": [{"type": "message", "content": 42}]},
            provider_response(),
        ])
        app = backend.create_app(provider=lambda payload, key: next(replies))
        with patch.dict(os.environ, {"OPENAI_API_KEY": "fictional-test-key", "OPENAI_MODEL": "example-model"}):
            with live_server(app) as base_url:
                request = Request(f"{base_url}/v1/resumes/draft", json.dumps(FICTIONAL).encode(),
                                  {"Content-Type": "application/json"}, method="POST")
                for _ in range(2):
                    with self.assertRaises(HTTPError) as error:
                        urlopen(request, timeout=5)
                    with error.exception as response:
                        self.assertEqual(response.code, 502)
                        self.assertEqual(response.headers["Cache-Control"], "no-store")
                        self.assertEqual(json.load(response), {"error": "AI provider returned an unreadable draft."})
                with urlopen(request, timeout=5) as response:
                    self.assertEqual(json.load(response), DRAFT)

    def test_http_errors_are_sanitized(self):
        with live_server(backend.create_app()) as base_url:
            invalid = Request(f"{base_url}/v1/resumes/draft", b"not-json",
                              {"Content-Type": "application/json"}, method="POST")
            with self.assertRaises(HTTPError) as error:
                urlopen(invalid, timeout=5)
            with error.exception as response:
                self.assertEqual(response.code, 400)
                self.assertEqual(json.load(response), {"error": "Invalid JSON request."})
            empty = Request(f"{base_url}/v1/resumes/draft", b"", method="POST")
            with self.assertRaises(HTTPError) as error:
                urlopen(empty, timeout=5)
            with error.exception as response:
                self.assertEqual(response.code, 413)
            with self.assertRaises(HTTPError) as error:
                urlopen(f"{base_url}/missing", timeout=5)
            with error.exception as response:
                self.assertEqual(json.load(response), {"error": "Not found."})

    def test_unknown_source_id_is_rejected_over_http(self):
        unsupported = {**DRAFT, "highlights": [{"text": "Unsupported claim", "source_ids": ["R2"]}]}
        provider = lambda payload, key: provider_response(unsupported)
        with patch.dict(os.environ, {"OPENAI_API_KEY": "fictional-test-key", "OPENAI_MODEL": "example-model"}):
            with live_server(backend.create_app(provider=provider)) as base_url:
                request = Request(f"{base_url}/v1/resumes/draft", json.dumps(FICTIONAL).encode(),
                                  {"Content-Type": "application/json"}, method="POST")
                with self.assertRaises(HTTPError) as error:
                    urlopen(request, timeout=5)
                with error.exception as response:
                    self.assertEqual(response.code, 502)
                    self.assertEqual(json.load(response),
                                     {"error": "AI provider returned an unsupported source reference."})

    def test_malformed_fixture_mode_preserves_http_response_shape_for_client_error_path(self):
        with live_server(backend.create_app(malformed_response=True)) as base_url:
            request = Request(f"{base_url}/v1/resumes/draft", json.dumps(FICTIONAL).encode(),
                              {"Content-Type": "application/json"}, method="POST")
            with urlopen(request, timeout=5) as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(json.load(response), {"unexpected": "fictional fixture"})

    def test_client_token_is_checked_on_http_route(self):
        with patch.dict(os.environ, {"RESUFIT_CLIENT_TOKEN": "fictional-token"}):
            with live_server(backend.create_app()) as base_url:
                request = Request(f"{base_url}/v1/resumes/draft", json.dumps(FICTIONAL).encode(),
                                  {"Content-Type": "application/json"}, method="POST")
                with self.assertRaises(HTTPError) as error:
                    urlopen(request, timeout=5)
                with error.exception as response:
                    self.assertEqual(response.code, 401)
                    self.assertEqual(json.load(response), {"error": "Unauthorized."})


if __name__ == "__main__":
    unittest.main()
