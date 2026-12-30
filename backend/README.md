# ResuFit backend

Stateless AI drafting service for the `android/` project in the same Git repository. No profile, job description, or resume is stored here. The app sends a job description and selected **verified** career records for one drafting request. The response includes source record IDs for the headline, summary, and each highlight; a person must still review every claim.

## Local run

Requires Python 3.11+. A temporary virtual environment keeps backend dependencies outside the Android project:

```sh
python3 -m venv /tmp/resufit-backend-venv
/tmp/resufit-backend-venv/bin/python -m pip install -r requirements.txt
source /tmp/resufit-backend-venv/bin/activate
```

Set `OPENAI_API_KEY` and `OPENAI_MODEL` in the local process environment (never in this repository), then run `python backend.py`. The FastAPI app is served by Uvicorn at `127.0.0.1:8765` by default. `GET /health` works without a key; `POST /v1/resumes/draft` requires one. Run offline checks with `python -m unittest -v`.

For the Android research proof, run `python3 fictional_server.py` from this directory instead. It serves a fixed fictional result without a provider key or network call. Run `python3 fictional_server.py --malformed-http` to exercise Android's malformed-response error state. Both modes use FastAPI and bind only to localhost for development checks.

Example request using **fictional** data:

```sh
curl -X POST http://127.0.0.1:8765/v1/resumes/draft \
  -H 'Content-Type: application/json' \
  -d '{"job_description":"Seeking an Android developer with Kotlin and accessibility experience.","records":[{"id":"R1","category":"experience","text":"Built accessible Android screens with Kotlin at Example Studio."}]}'
```

JSON response: `headline`, `headline_source_ids`, `summary`, `summary_source_ids`, and `highlights` (each has `text` and `source_ids`). All cited IDs must refer to submitted records, but this does not prove the cited text supports the claim. Provider errors are sanitized and do not echo resume content or the key. The provider request uses `store: false`.

## Development boundary

This is a **local development backend**, not a public deployment configuration. The server binds to localhost by default. A non-local bind requires `RESUFIT_CLIENT_TOKEN`, but a static token shipped in an APK would not be secure user authentication. A public deployment needs HTTPS, real client authentication, rate limits and spending controls before exposing the provider key. The Android app must never embed `OPENAI_API_KEY`.

The service checks that highlight citations refer to submitted records. It cannot prove that rewritten claims are factually supported; human review and stronger claim checking remain necessary. The Android app keeps the verified profile and saved output locally. PDF rendering will be native Android, with LaTeX work discontinued.
