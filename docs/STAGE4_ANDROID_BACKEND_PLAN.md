# Stage 4: Android-to-backend drafting proof

## Summary

Connect a small research screen in the main Android app to the existing stateless backend. Use only fictional career records and a fictional job description. Complete the proof with an offline fake-provider request; make one live request optional when a restricted key is configured locally.

## Implementation

- Add a screen with a **Generate fictional draft** action, loading state, retryable error state, and a result showing the headline, summary, highlights, and source record IDs. Keep onboarding, profile storage, and PDF export out of this proof.
- Add a small Android request client for the existing `POST /v1/resumes/draft` JSON contract. Run network work off the main thread, retain screen state across rotation, set timeouts, and show sanitized failures without logging request content.
- Connect debug builds to the backend on the development machine. Allow local HTTP only for the debug proof; keep the provider key solely in the backend environment. Document emulator setup and an `adb reverse` option for a physical device.
- Add a backend HTTP test that substitutes a fake provider and verifies the full request and response path. Keep the backend stateless and preserve its current source-ID validation.
- Record results and setup steps in the technical research documentation. When repository writes are available, save this plan there before implementation.

## Verification

- Run Android unit tests for request parsing, response parsing, timeouts, and error display; run backend tests including the fake-provider HTTP path.
- On an emulator, send the fictional request through the Android screen to the local backend and confirm the draft and citations appear. Check unavailable backend, unconfigured provider, and malformed response recovery.
- Optionally repeat once with a locally configured restricted provider key. Record whether it succeeded; do not put the key or real career data in tests, logs, screenshots, or Git.

## Assumptions

- This is a research proof, not the finished generation flow. Its records and job description are fixed fictional fixtures.
- Offline end-to-end success completes this step. A live provider call supplies additional evidence but does not block it.
- Public backend authentication, production deployment, retrieval selection, grounding beyond source-ID checks, and native PDF rendering remain later decisions.
