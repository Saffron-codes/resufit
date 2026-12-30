# Fictional retrieval proof of concept

This stage 4 experiment compares full-context, structured skill and keyword, on-device embedding, and hybrid retrieval. It is separate from the main Android app. Every record and job in [corpus.json](corpus.json) is fictional; `relevant_ids` are hand-labeled evaluation targets, not generated career facts. Candidate methods return record IDs so later generation can cite verified sources.

## Host baselines

Python 3 standard library only:

```sh
cd research/retrieval_poc
python3 -m unittest -v test_evaluate.py
python3 evaluate.py
```

`evaluate.py` uses a 650-character context budget and top 3 ranked results by default. Full context is shown both within that budget and with all 14 records. The lexical method scores exact structured skills more heavily than keyword overlap; `Java` does not satisfy `JavaScript`. The hybrid method fuses lexical and semantic ranks and abstains when lexical retrieval has no match. These are fixed experimental rules, not tuned production settings.

## Optional on-device embedding run

The isolated Android project embeds the same fictional text using MediaPipe Text Embedder and a pinned [Universal Sentence Encoder model](https://developers.google.com/edge/mediapipe/solutions/text/text_embedder). `prepare_model.py` downloads the [model from Google's model storage](https://storage.googleapis.com/mediapipe-models/text_embedder/universal_sentence_encoder/float32/1/universal_sentence_encoder.tflite), verifies its SHA-256, and puts it under ignored `generated/`. The model is about 6.1 MB and is not committed. Its [model card](https://huggingface.co/litert-community/MediaPipe-TextEmbedder-Universal-Sentence-Encoder) describes an Apache 2.0 license and provenance; confirm license obligations before distribution.

```sh
cd research/retrieval_poc
python3 prepare_model.py
cd android
../../../android/gradlew :app:assembleDebug
adb devices
adb -s DEVICE_SERIAL install -r app/build/outputs/apk/debug/app-debug.apk
adb -s DEVICE_SERIAL shell am start -n com.saffroncodes.resufit.retrievalpoc/.MainActivity
adb -s DEVICE_SERIAL logcat -d -s ResuFitRetrieval:I '*:S'
adb -s DEVICE_SERIAL exec-out run-as com.saffroncodes.resufit.retrievalpoc cat files/retrieval_vectors.json > ../generated/vectors.json
python3 ../evaluate.py --vectors ../generated/vectors.json
```

Replace `DEVICE_SERIAL` with the serial from `adb devices`. The app has no internet permission and embeds only bundled fictional assets. The vector export is app-private until the explicit `adb` copy; `generated/` is ignored by Git. The MediaPipe task exposes only its `response_encoding` head for this model, so both jobs and records use that head. This tests same-head text similarity, **not** the model's intended query-to-response dual-encoder mode. See [RESULTS.md](RESULTS.md) for measured outcomes and limits.
