#!/usr/bin/env python3
"""Check that evals/<skill>.json files are well-formed and point at things that exist."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KNOWN = {"file_exists", "file_contains", "file_not_contains", "csv_min_rows", "fixture_recall", "no_secret_leak",
         "no_audit_output", "project_unchanged", "glob_exists", "glob_contains", "git_clean_head"}


def main() -> int:
    errs: list[str] = []
    skills = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()}
    files = {p.stem: p for p in (ROOT / "evals").glob("*.json")}
    for s in sorted(skills - set(files)):
        errs.append(f"{s}: no evals/{s}.json")
    for name, path in sorted(files.items()):
        try:
            spec = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errs.append(f"{path.name}: invalid JSON ({e})")
            continue
        if spec.get("skill_name") != name or name not in skills:
            errs.append(f"{path.name}: skill_name must be '{name}' and match a folder in skills/")
        evs = spec.get("evals", [])
        ids = [e.get("id") for e in evs]
        if len(ids) != len(set(ids)):
            errs.append(f"{path.name}: duplicate eval ids")
        if not any(e.get("negative") for e in evs) or all(e.get("negative") for e in evs):
            errs.append(f"{path.name}: needs at least one positive and one negative eval")
        for e in evs:
            tag = f"{path.name}#{e.get('id')}"
            for key in ("prompt", "expected_output", "assertions"):
                if not e.get(key):
                    errs.append(f"{tag}: missing {key}")
            fx = e.get("fixture")
            if fx and not (ROOT / "fixtures" / fx).is_dir():
                errs.append(f"{tag}: fixture {fx} not found")
            if fx and not (ROOT / "fixtures" / "expected" / f"{fx}.json").exists():
                errs.append(f"{tag}: fixtures/expected/{fx}.json not found")
            for f in e.get("files", []):
                if not (ROOT / f).exists():
                    errs.append(f"{tag}: input file {f} not found")
            for a in e.get("assertions", []):
                if a.get("type") not in KNOWN:
                    errs.append(f"{tag}: unknown assertion type {a.get('type')}")
                if "regex" in a:
                    try:
                        re.compile(a["regex"])
                    except re.error as ex:
                        errs.append(f"{tag}: bad regex {a['regex']!r} ({ex})")
                if a.get("type") == "fixture_recall" and not fx:
                    errs.append(f"{tag}: fixture_recall needs a fixture")
    if errs:
        print("\n".join(f"✗ {e}" for e in errs))
        return 1
    print(f"✓ {len(files)} eval files valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
