"""Generate fictional PDF fixtures without using personal resume data."""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUT = HERE / "generated"


def _pdf_text(x: int, y: int, value: str, size: int = 11) -> bytes:
    if not value.isascii():
        raise ValueError("Fixtures use ASCII text for this PDF baseline")
    safe = value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    return f"BT /F1 {size} Tf 1 0 0 1 {x} {y} Tm ({safe}) Tj ET\n".encode("ascii")


def _make_pdf(pages: list[bytes]) -> bytes:
    """Write a minimal standards-compatible PDF with positioned text streams."""
    objects: dict[int, bytes] = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        3: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    }
    page_ids = [4 + i * 2 for i in range(len(pages))]
    kids = b" ".join(f"{number} 0 R".encode() for number in page_ids)
    objects[2] = b"<< /Type /Pages /Kids [" + kids + b"] /Count " + str(len(pages)).encode() + b" >>"
    for index, stream in enumerate(pages):
        page_id = page_ids[index]
        content_id = page_id + 1
        objects[page_id] = (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 3 0 R >> >> /Contents "
            + f"{content_id} 0 R".encode()
            + b" >>"
        )
        objects[content_id] = (
            b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"endstream"
        )

    result = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for number in sorted(objects):
        offsets.append(len(result))
        result.extend(f"{number} 0 obj\n".encode())
        result.extend(objects[number])
        result.extend(b"\nendobj\n")
    xref = len(result)
    result.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        result.extend(f"{offset:010d} 00000 n \n".encode())
    result.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    )
    return bytes(result)


def _scanned_pdf(path: Path) -> None:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as error:
        raise RuntimeError("Pillow is needed only to generate the image-only fixture") from error

    image = Image.new("RGB", (1224, 1584), "white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 34)
    except OSError:
        font = ImageFont.load_default()
    draw.text((110, 145), "Avery Morgan", font=font, fill="black")
    draw.text((110, 230), "Android Engineer", font=font, fill="black")
    draw.text((110, 315), "Skills: Kotlin, Jetpack Compose", font=font, fill="black")
    image.save(path, "PDF", resolution=144)


def generate() -> Path:
    OUT.mkdir(exist_ok=True)
    page_one = b"".join(
        [
            _pdf_text(50, 740, "Avery Morgan", 17),
            _pdf_text(50, 715, "Android Engineer - Pune, India"),
            _pdf_text(50, 675, "EXPERIENCE", 12),
            _pdf_text(50, 650, "Mobile Engineer, Northstar Labs, 2022-present"),
            _pdf_text(50, 630, "Built accessible native Android screens with Kotlin and Compose."),
            _pdf_text(50, 590, "SKILLS", 12),
            _pdf_text(50, 565, "Kotlin, Jetpack Compose, Android testing, accessibility"),
        ]
    )
    page_two = b"".join(
        [
            _pdf_text(50, 740, "PROJECTS", 12),
            _pdf_text(50, 715, "Trail Notes - offline hiking journal"),
            _pdf_text(50, 675, "EDUCATION", 12),
            _pdf_text(50, 650, "BSc Computer Science, Example University, 2020"),
        ]
    )
    (OUT / "one_column.pdf").write_bytes(_make_pdf([page_one, page_two]))

    # Content-stream order alternates columns, although logical reading order is
    # all left-column experience followed by all right-column skills.
    two_columns = b"".join(
        [
            _pdf_text(50, 740, "Avery Morgan", 17),
            _pdf_text(50, 700, "EXPERIENCE", 12),
            _pdf_text(330, 700, "SKILLS", 12),
            _pdf_text(50, 670, "Mobile Engineer"),
            _pdf_text(330, 670, "Kotlin"),
            _pdf_text(50, 648, "Northstar Labs"),
            _pdf_text(330, 648, "Jetpack Compose"),
            _pdf_text(50, 626, "2022-present"),
            _pdf_text(330, 626, "Android testing"),
        ]
    )
    (OUT / "two_column.pdf").write_bytes(_make_pdf([two_columns]))
    _scanned_pdf(OUT / "image_only.pdf")
    (OUT / "invalid.pdf").write_bytes(b"This fictional file is not a PDF.\n")

    manifest = {
        "one_column.pdf": {
            "kind": "digital text",
            "pages": 2,
            "expected_phrases": ["Avery Morgan", "Northstar Labs", "Jetpack Compose", "Trail Notes"],
        },
        "two_column.pdf": {
            "kind": "digital text, interleaved drawing order",
            "pages": 1,
            "expected_phrases": ["EXPERIENCE", "Mobile Engineer", "Northstar Labs", "SKILLS", "Kotlin", "Jetpack Compose"],
            "logical_order": ["EXPERIENCE", "Mobile Engineer", "Northstar Labs", "SKILLS", "Kotlin", "Jetpack Compose"],
        },
        "image_only.pdf": {
            "kind": "scanned image",
            "pages": 1,
            "expected_phrases": ["Avery Morgan", "Android Engineer", "Kotlin", "Jetpack Compose"],
        },
        "invalid.pdf": {"kind": "invalid", "pages": 0, "expected_phrases": []},
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return OUT


if __name__ == "__main__":
    print(generate())
