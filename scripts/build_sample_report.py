#!/usr/bin/env python3
"""Regenerate the website's sample developer report from front/src/sample-findings.json.

    python3 scripts/build_sample_report.py          # writes front/public/samples/findings.html
    python3 scripts/build_sample_report.py --check  # exit 1 if the committed page is out of date

The sample findings are real findings on fixtures/vulnerable-shop (verify_findings.py checks them).
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared" / "scripts"))
import findings_convert as fc  # noqa: E402

SRC = ROOT / "front" / "src" / "sample-findings.json"
DEST = ROOT / "front" / "public" / "samples" / "findings.html"


def build() -> str:
    doc = json.loads(SRC.read_text(encoding="utf-8"))
    errs = fc.validate(doc)
    if errs:
        sys.exit("\n".join(errs))
    for f in doc["findings"]:
        f.setdefault("fingerprint", fc.fingerprint(f))
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "findings.html"
        fc.to_html(doc, out)
        return out.read_text(encoding="utf-8")


def main() -> int:
    page = build()
    if "--check" in sys.argv:
        ok = DEST.exists() and DEST.read_text(encoding="utf-8") == page
        print("sample report: up to date" if ok else "sample report: out of date, run scripts/build_sample_report.py")
        return 0 if ok else 1
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {DEST.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
