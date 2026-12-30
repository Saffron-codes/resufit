"""Download and verify the optional, ignored on-device embedding model asset."""

from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
URL = "https://storage.googleapis.com/mediapipe-models/text_embedder/universal_sentence_encoder/float32/1/universal_sentence_encoder.tflite"
EXPECTED_SHA256 = "89ad3c74175dd8caa398cc22b657296d94302d20c525c12b58b29420f7249749"


def main() -> None:
    generated = HERE / "generated"
    generated.mkdir(exist_ok=True)
    model = generated / "universal_sentence_encoder.tflite"
    if not model.exists():
        temporary = generated / "model.download"
        try:
            with urlopen(URL, timeout=60) as response, temporary.open("wb") as output:
                while chunk := response.read(1024 * 1024):
                    output.write(chunk)
            temporary.replace(model)
        finally:
            temporary.unlink(missing_ok=True)
    digest = sha256(model.read_bytes()).hexdigest()
    if digest != EXPECTED_SHA256:
        model.unlink(missing_ok=True)
        raise ValueError(f"model SHA-256 mismatch: {digest}")
    copyfile(HERE / "corpus.json", generated / "corpus.json")
    print(f"Verified {model.name}: {model.stat().st_size} bytes; fictional corpus copied to generated/")


if __name__ == "__main__":
    main()
