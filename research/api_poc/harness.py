"""Credential-free Responses API contract probe with an optional live mode.

This is host-side research tooling. It is not an Android credential design.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ENDPOINT = "https://api.openai.com/v1/responses"
FICTIONAL_INPUT = "Reply with exactly: ResuFit probe connected."


@dataclass(frozen=True)
class ProbeResult:
    status: str
    text: str
    request_id: str | None = None


class ProbeError(Exception):
    pass


def payload_for(model: str) -> dict:
    if not model.strip():
        raise ProbeError("A model name is required.")
    return {
        "model": model,
        "input": [{"role": "user", "content": FICTIONAL_INPUT}],
        "store": False,
        "max_output_tokens": 128,
    }


def parse_completed_response(data: dict, request_id: str | None = None) -> ProbeResult:
    if not isinstance(data, dict):
        raise ProbeError("API returned an unexpected response shape.")
    status = data.get("status")
    if status != "completed":
        raise ProbeError(f"Response did not complete (status: {status or 'missing'}).")

    parts = []
    output = data.get("output")
    if not isinstance(output, list):
        raise ProbeError("API returned an unexpected output shape.")
    for item in output:
        if not isinstance(item, dict):
            continue
        if item.get("type") != "message":
            continue
        content_items = item.get("content")
        if not isinstance(content_items, list):
            continue
        for content in content_items:
            if not isinstance(content, dict):
                continue
            if content.get("type") == "output_text":
                part = content.get("text")
                if isinstance(part, str):
                    parts.append(part)
    text = "".join(parts).strip()
    if not text:
        raise ProbeError("Response completed without output text.")
    return ProbeResult(status="completed", text=text, request_id=request_id)


class StaticTransport:
    """Offline fixture that never opens a socket or needs a credential."""

    def send(self, payload: dict, key: str | None) -> tuple[dict, str | None]:
        if key is not None:
            raise ProbeError("Offline mode must not receive an API key.")
        return (
            {
                "status": "completed",
                "output": [
                    {
                        "type": "message",
                        "content": [
                            {"type": "output_text", "text": "ResuFit probe connected."}
                        ],
                    }
                ],
            },
            "offline-fixture",
        )


def _safe_error_code(body: bytes) -> str | None:
    try:
        code = json.loads(body).get("error", {}).get("code")
    except (UnicodeDecodeError, ValueError, AttributeError):
        return None
    if isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9_]{1,80}", code):
        return code
    return None


def _http_error_message(status: int, code: str | None) -> str:
    category = {
        400: "request rejected",
        401: "authentication failed",
        403: "access denied",
        404: "model or endpoint unavailable",
        429: "rate, credit, or spending limit reached",
    }.get(status, "service unavailable" if status >= 500 else "request failed")
    suffix = f"; code: {code}" if code else ""
    return f"HTTP {status}: {category}{suffix}. No automatic retry was made."


class LiveTransport:
    """One HTTPS request, with no retries and no request or credential logging."""

    def send(self, payload: dict, key: str | None) -> tuple[dict, str | None]:
        if not key:
            raise ProbeError("Set OPENAI_API_KEY locally before using --live.")
        request = Request(
            ENDPOINT,
            data=json.dumps(payload, separators=(",", ":")).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=30) as response:
                request_id = response.headers.get("x-request-id")
                return json.load(response), request_id
        except HTTPError as error:
            code = _safe_error_code(error.read(4096))
            raise ProbeError(_http_error_message(error.code, code)) from None
        except (URLError, TimeoutError, OSError):
            raise ProbeError("Network request failed. Check connectivity and retry manually.") from None
        except (UnicodeDecodeError, ValueError):
            raise ProbeError("API returned an unreadable JSON response.") from None


def run_probe(model: str, transport: StaticTransport | LiveTransport, key: str | None) -> ProbeResult:
    data, request_id = transport.send(payload_for(model), key)
    return parse_completed_response(data, request_id)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Send one live request")
    parser.add_argument("--model", help="Model available to your API project (required for --live)")
    args = parser.parse_args(argv)
    if args.live and not args.model:
        parser.error("--live requires --model")

    try:
        transport = LiveTransport() if args.live else StaticTransport()
        key = os.environ.get("OPENAI_API_KEY") if args.live else None
        model = args.model or "offline-fixture-model"
        result = run_probe(model, transport, key)
    except ProbeError as error:
        print(f"Probe failed: {error}", file=sys.stderr)
        return 1

    print(f"Mode: {'live' if args.live else 'offline fixture'}")
    print(f"Endpoint: {ENDPOINT if args.live else 'none'}")
    print(f"Request fields: {', '.join(payload_for(model))}")
    print(f"Status: {result.status}")
    print(f"Request ID: {result.request_id or 'none'}")
    print(f"Output: {result.text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
