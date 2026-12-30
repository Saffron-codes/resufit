"""Local, offline FastAPI server using only a fixed fictional draft."""

import json
import os
import sys

import backend
import uvicorn


def fake_provider(payload, key):
    draft = {
        "headline": "Fictional Android Developer",
        "headline_source_ids": ["F1"],
        "summary": "Built Kotlin Android screens and tested a fictional transit app.",
        "summary_source_ids": ["F1", "F2"],
        "highlights": [
            {"text": "Built accessible Android screens with Kotlin at Fictional Works.", "source_ids": ["F1"]},
            {"text": "Created automated UI checks for a fictional transit app.", "source_ids": ["F2"]},
        ],
    }
    return {"status": "completed", "output": [{"type": "message", "content": [
        {"type": "output_text", "text": json.dumps(draft)}]}]}


if __name__ == "__main__":
    malformed = sys.argv[1:] == ["--malformed-http"]
    if sys.argv[1:] not in ([], ["--malformed-http"]):
        raise SystemExit("Usage: python3 fictional_server.py [--malformed-http]")
    if not malformed:
        os.environ["OPENAI_API_KEY"] = "offline-fixture-only"
        os.environ["OPENAI_MODEL"] = "offline-fixture"
    uvicorn.run(
        backend.create_app(provider=fake_provider, malformed_response=malformed),
        host="127.0.0.1",
        port=8765,
        access_log=False,
    )
