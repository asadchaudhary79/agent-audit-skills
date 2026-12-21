#!/usr/bin/env python3
"""Check every finding in findings.json against the real repository (anti-hallucination gate).

For each finding location it checks that:
  * the file exists (path relative to the repository root);
  * the line number is inside the file;
  * evidence.snippet really appears in the file near that line (whitespace-insensitive);
  * evidence fields do not contain something that looks like a secret.

Results are written into each finding's `verification` field. Findings that fail are set to
status "needs-verification" (unless --no-downgrade). With --fix-lines, a snippet found elsewhere in
the same file moves the line number to where the snippet really is.

Usage:
    python3 verify_findings.py <OUTPUT_DIR> [--root <repo root, default .>] [--fix-lines]
                               [--no-downgrade] [--window 6]
Exit code 1 when any finding fails verification. Read-only except for OUTPUT_DIR/findings.json.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SECRET_PATTERNS = [
    (r"sk_live_[0-9A-Za-z]{10,}", "Stripe live key"),
    (r"rk_live_[0-9A-Za-z]{10,}", "Stripe restricted key"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key id"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"),
    (r"gh[pousr]_[0-9A-Za-z]{30,}", "GitHub token"),
    (r"xox[abprs]-[0-9A-Za-z-]{10,}", "Slack token"),
    (r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}", "JWT"),
    (r"(?i)(postgres|mysql|mongodb(\+srv)?)://[^:\s/]+:[^@\s]{3,}@", "connection string with password"),
    (r"AIza[0-9A-Za-z_-]{35}", "Google API key"),
]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def snippet_lines(snippet: str) -> list[str]:
    lines = [norm(l) for l in snippet.splitlines()]
    return [l for l in lines if l and l not in ("...", "…") and not re.fullmatch(r"[{}()\[\];,]+", l)]


def find_snippet(file_lines: list[str], snip: list[str]) -> list[int]:
    """Return 1-based line numbers where the first meaningful snippet line occurs and the rest follow."""
    normed = [norm(l) for l in file_lines]
    hits = []
    for i, line in enumerate(normed):
        if snip and snip[0] in line:
            j, ok = i, True
            for s in snip[1:]:
                k = next((x for x in range(j + 1, min(j + 6, len(normed))) if s in normed[x]), None)
                if k is None:
                    ok = False
                    break
                j = k
            if ok:
                hits.append(i + 1)
    return hits


def secret_hits(f: dict) -> list[str]:
    ev = f.get("evidence") or {}
    text = " ".join(str(ev.get(k, "")) for k in ("snippet", "output", "command"))
    return [name for rx, name in SECRET_PATTERNS if re.search(rx, text)]


def check(f: dict, root: Path, window: int, fix_lines: bool) -> tuple[str, str]:
    leaks = secret_hits(f)
    if leaks:
        return "snippet-mismatch", "evidence looks like it contains a secret (" + ", ".join(leaks) + "); mask it"
    locs = f.get("locations") or []
    if not locs:
        return "not-checked", "project-wide finding (no file location)"
    snippet = snippet_lines((f.get("evidence") or {}).get("snippet", ""))
    notes, worst = [], "verified"
    for loc in locs:
        p = root / loc["path"]
        if not p.is_file():
            if p.is_dir():
                notes.append(f"{loc['path']}: is a directory (ok, no line check)")
                continue
            return "location-missing", f"{loc['path']} does not exist"
        lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
        line = loc.get("line")
        if line and not (1 <= line <= max(len(lines), 1)):
            return "line-out-of-range", f"{loc['path']}:{line} but the file has {len(lines)} lines"
        if snippet and loc is locs[0]:
            hits = find_snippet(lines, snippet)
            if not hits:
                return "snippet-mismatch", f"evidence snippet not found in {loc['path']}"
            if line and not any(abs(h - line) <= window for h in hits):
                nearest = min(hits, key=lambda h: abs(h - line))
                if fix_lines:
                    loc["line"] = nearest
                    notes.append(f"line moved {line} -> {nearest}")
                else:
                    return "line-out-of-range", f"snippet is at line {nearest}, not {line}"
        elif not line and not snippet:
            worst = "not-checked"
            notes.append(f"{loc['path']}: exists (no line or snippet to check)")
    return worst, "; ".join(notes) or "file, line and snippet match"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("output_dir", type=Path)
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--window", type=int, default=6, help="allowed distance between line and snippet")
    ap.add_argument("--fix-lines", action="store_true")
    ap.add_argument("--no-downgrade", action="store_true")
    args = ap.parse_args()

    path = args.output_dir / "findings.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    counts: dict[str, int] = {}
    failed = []
    for f in doc.get("findings", []):
        if f.get("status") in ("fixed", "wont-fix"):
            continue
        status, detail = check(f, args.root, args.window, args.fix_lines)
        f["verification"] = {"status": status, "detail": detail}
        counts[status] = counts.get(status, 0) + 1
        if status not in ("verified", "not-checked"):
            failed.append((f["id"], status, detail))
            if not args.no_downgrade and f.get("status") == "open":
                f["status"] = "needs-verification"
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False), encoding="utf-8")
    print("verify_findings: " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    for fid, st, detail in failed:
        print(f"  ✗ {fid} {st}: {detail}")
    if failed:
        print("Fix the location/snippet, or keep the finding as needs-verification and say why.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
