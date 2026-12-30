"""Verify the exported fictional PDF with Poppler tools, without third-party Python packages."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


def check(path: Path) -> None:
    info = subprocess.run(["pdfinfo", str(path)], check=True, capture_output=True, text=True).stdout
    text = subprocess.run(["pdftotext", "-layout", str(path), "-"], check=True,
                          capture_output=True, text=True).stdout
    pages = re.search(r"^Pages:\s+(\d+)$", info, re.MULTILINE)
    size = re.search(r"^Page size:\s+(\d+) x (\d+) pts", info, re.MULTILINE)
    assert pages and int(pages.group(1)) == 2, "Expected two pages"
    assert size and (int(size.group(1)), int(size.group(2))) == (595, 842), "Expected A4 page size"
    notes = [int(value) for value in re.findall(r"Fictional project note (\d+):", text)]
    assert notes == list(range(1, 33)), f"Expected 32 ordered fictional notes, got {notes}"
    page_text = text.split("\f")
    assert [int(value) for value in re.findall(r"Fictional project note (\d+):", page_text[0])] == list(range(1, 17))
    assert [int(value) for value in re.findall(r"Fictional project note (\d+):", page_text[1])] == list(range(17, 33))
    for phrase in ("Avery Müller", "Élan Transit", "Résumé", "Bengaluru – Montréal"):
        assert phrase in text, f"Missing extractable Unicode phrase: {phrase}"
    print("PDF check passed: 2 pages, 32 ordered notes, accented text and en dash extractable")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 check_pdf.py /path/to/fictional-resume.pdf")
    check(Path(sys.argv[1]))
