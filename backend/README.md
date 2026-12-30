# ResuFit backend

Stateless AI drafting service for the `android/` project in the same Git repository. No profile, job description, or resume is stored here. The app sends a job description and selected **verified** career records for one drafting request. The response includes source record IDs for each highlight; a person must still review every claim.

## Local run

Requires Python 3.11+; no third-party Python packages. Set `OPENAI_API_KEY` and `OPENAI_MODEL` in the local process environment (never in this repository), then run `python3 backend.py`. Default address is `127.0.0.1:8765`. `GET /health` works without a key; `POST /v1/resumes/draft` requires one. Run offline checks with `python3 -m unittest -v`.

Example request using **fictional** data:

```sh
curl -X POST http://127.0.0.1:8765/v1/resumes/draft \
  -H 'Content-Type: application/json' \
  -d '{"job_description":"Seeking an Android developer with Kotlin and accessibility experience.","records":[{"id":"R1","category":"experience","text":"Built accessible Android screens with Kotlin at Example Studio."}]}'
```

JSON response: `headline`, `summary`, and `highlights` (each has `text` and `source_ids`). Provider errors are sanitized and do not echo resume content or the key. The provider request uses `store: false`.

## Development boundary

This is a **local development backend**, not a public deployment configuration. The server binds to localhost by default. A non-local bind requires `RESUFIT_CLIENT_TOKEN`, but a static token shipped in an APK would not be secure user authentication. A public deployment needs HTTPS, real client authentication, rate limits and spending controls before exposing the provider key. The Android app must never embed `OPENAI_API_KEY`.

The service checks that highlight citations refer to submitted records. It cannot prove that rewritten claims are factually supported; human review and stronger claim checking remain necessary. The Android app keeps the verified profile and saved output locally. PDF rendering will be native Android, with LaTeX work discontinued.
