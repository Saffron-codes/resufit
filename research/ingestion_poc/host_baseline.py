"""Run a host-only pdftotext baseline over generated fictional fixtures."""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

from generate_fixtures import generate


def _command(args: list[str]) -> tuple[int, str, float]:
    start = time.perf_counter()
    try:
        result = subprocess.run(args, capture_output=True, text=True, timeout=15, check=False)
    except subprocess.TimeoutExpired:
        return 124, "", (time.perf_counter() - start) * 1000
    return result.returncode, result.stdout, (time.perf_counter() - start) * 1000


def evaluate() -> list[dict]:
    folder = generate()
    manifest = json.loads((folder / "manifest.json").read_text())
    results = []
    for name, spec in manifest.items():
        path = folder / name
        info_code, info, _ = _command(["pdfinfo", str(path)])
        page_line = next((line for line in info.splitlines() if line.startswith("Pages:")), "")
        pages = int(page_line.split(":", 1)[1].strip()) if page_line else None
        for mode in ("raw", "layout"):
            code, text, elapsed_ms = _command(["pdftotext", f"-{mode}", str(path), "-"])
            phrases = spec["expected_phrases"]
            found = [phrase for phrase in phrases if phrase.lower() in text.lower()]
            order = spec.get("logical_order", [])
            positions = [text.find(phrase) for phrase in order]
            results.append(
                {
                    "fixture": name,
                    "kind": spec["kind"],
                    "extractor": f"pdftotext -{mode} (host baseline only)",
                    "size_bytes": path.stat().st_size,
                    "pages": pages,
                    "pdfinfo_ok": info_code == 0,
                    "exit_code": code,
                    "text_chars": len(text.strip()),
                    "phrases_found": len(found),
                    "phrases_expected": len(phrases),
                    "logical_order_preserved": all(a < b for a, b in zip(positions, positions[1:])) if order and min(positions) >= 0 else None,
                    "elapsed_ms": round(elapsed_ms, 2),
                }
            )
    (folder / "host_results.json").write_text(json.dumps(results, indent=2) + "\n")
    return results


if __name__ == "__main__":
    for item in evaluate():
        print(
            f"{item['fixture']:<17} {item['extractor']:<37} "
            f"exit={item['exit_code']} pages={item['pages']} "
            f"phrases={item['phrases_found']}/{item['phrases_expected']} "
            f"order={item['logical_order_preserved']} ms={item['elapsed_ms']}"
        )
