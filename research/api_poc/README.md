# API request proof of concept

This is **host-side research tooling**, separate from the Android app. It uses only Python's standard library and sends no network request unless `--live` is explicitly given. It tests the official [Responses create endpoint](https://developers.openai.com/api/reference/resources/responses/methods/create) with a fixed fictional prompt. It sets `store: false`, which [disables response storage](https://developers.openai.com/api/docs/guides/conversation-state) for this request. It makes at most one request and does not retry automatically.

## Run without a credential

From this directory:

```sh
python3 harness.py
python3 -m unittest -v test_harness.py
```

The offline run uses a static fake response. It does not read `OPENAI_API_KEY`, even if that variable happens to be set. The tests check the outbound live-request shape with a mocked network, failure categories, and that credentials and server error text do not appear in errors.

## Optional live check later

Create a restricted, expiring project key with a spending limit. Set `OPENAI_API_KEY` in the local process environment through your own secret manager. Choose a model enabled for that API project, then run:

```sh
python3 harness.py --live --model YOUR_MODEL
```

Never paste a key into chat, a source file, Gradle configuration, command arguments, or an APK. The live request contains only the fixed fictional probe sentence and prints status, request ID, and output; it never prints the key or raw error body. A successful live request proves only this host-side API contract. It does **not** prove that keeping a key in an Android app is safe. [OpenAI advises against deploying API keys in mobile clients](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety).

## Evidence to record

| Check | Result |
| --- | --- |
| Offline fixture and tests | Passed: five focused checks on 30 December 2026 |
| Live request with fictional input | Pending owner-provided local key |
| Invalid key / unavailable network / limit handling | Network and limit handling covered by mocked checks; live behavior pending |
| Data sent outside device | Fixed prompt, model name, request settings; inspect live request before any real profile data |

This harness is deliberately not connected to the Android app. The later provider and credential decision needs its own review.
