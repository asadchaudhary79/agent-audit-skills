#!/usr/bin/env python3
"""Validate every skill against the Agent Skills specification (agentskills.io/specification).

Checks: frontmatter present, `name` rules and match with folder, `description` length, optional field
limits, SKILL.md under 500 lines, and that every `references/`, `assets/` or `scripts/` path mentioned
in SKILL.md exists. Also validates `.claude-plugin/*.json` syntax. No third-party packages needed.

Usage: python3 scripts/validate.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PATH_RE = re.compile(r"`?((?:references|assets|scripts)/[A-Za-z0-9_.\-/*]+)`?")
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with '---' YAML frontmatter")
    end = text.find("\n---", 4)
    if end == -1:
        raise ValueError("frontmatter is not closed with '---'")
    block, body = text[4:end], text[end + 4:]
    data: dict[str, str] = {}
    current = None
    for line in block.splitlines():
        if not line.strip():
            continue
        if line.startswith((" ", "\t")):
            if current != "metadata":
                raise ValueError(f"unexpected indented line in frontmatter: {line!r}")
            continue
        if ":" not in line:
            raise ValueError(f"bad frontmatter line: {line!r}")
        key, value = line.split(":", 1)
        key, value = key.strip(), value.strip()
        data[key] = value.strip('"').strip("'")
        current = key
    return data, body


def validate_skill(folder: Path) -> list[str]:
    errs: list[str] = []
    md = folder / "SKILL.md"
    if not md.exists():
        return [f"{folder.name}: missing SKILL.md"]
    text = md.read_text(encoding="utf-8")
    try:
        fm, body = parse_frontmatter(text)
    except ValueError as e:
        return [f"{folder.name}: {e}"]

    unknown = set(fm) - ALLOWED
    if unknown:
        errs.append(f"{folder.name}: unknown frontmatter fields {sorted(unknown)}")
    name = fm.get("name", "")
    if not name:
        errs.append(f"{folder.name}: 'name' is required")
    elif len(name) > 64 or not NAME_RE.match(name):
        errs.append(f"{folder.name}: invalid name {name!r} (lowercase, digits, single hyphens, ≤64)")
    elif name != folder.name:
        errs.append(f"{folder.name}: name {name!r} must match folder name")
    desc = fm.get("description", "")
    if not desc:
        errs.append(f"{folder.name}: 'description' is required")
    elif len(desc) > 1024:
        errs.append(f"{folder.name}: description is {len(desc)} chars (max 1024)")
    if "compatibility" in fm and not (1 <= len(fm["compatibility"]) <= 500):
        errs.append(f"{folder.name}: compatibility must be 1-500 chars")
    lines = text.count("\n") + 1
    if lines > 500:
        errs.append(f"{folder.name}: SKILL.md has {lines} lines (keep under 500)")

    for ref in sorted(set(PATH_RE.findall(body))):
        if "*" in ref:
            parent = folder / ref.split("*")[0]
            if not any(parent.parent.glob(Path(ref).name)):
                errs.append(f"{folder.name}: no files match {ref}")
        elif not (folder / ref).exists():
            errs.append(f"{folder.name}: referenced file not found: {ref}")
    return errs


def validate_plugin_json() -> list[str]:
    errs = []
    for name in ("marketplace.json", "plugin.json"):
        p = ROOT / ".claude-plugin" / name
        if not p.exists():
            errs.append(f".claude-plugin/{name} missing")
            continue
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errs.append(f".claude-plugin/{name}: invalid JSON ({e})")
    return errs


def validate_installers(names: set[str]) -> list[str]:
    """The installers' default skill lists must name every skill folder (and nothing else)."""
    errs = []
    ps1 = (ROOT / "install.ps1").read_text(encoding="utf-8")
    m = re.search(r"\$AllSkills = @\((.*?)\)", ps1, re.S)
    listed = set(re.findall(r'"([a-z0-9-]+)"', m.group(1))) if m else set()
    sh = (ROOT / "install.sh").read_text(encoding="utf-8")
    m2 = re.search(r"SKILLS=\(([a-z0-9 \\\n-]+)\)", sh)
    listed_sh = set(re.findall(r"[a-z0-9-]+", m2.group(1))) if m2 else set()
    for label, got in (("install.ps1 $AllSkills", listed), ("install.sh uninstall list", listed_sh)):
        if got != names:
            errs.append(f"{label} out of date: missing {sorted(names - got)}, unknown {sorted(got - names)}")
    return errs


def main() -> int:
    folders = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    errors: list[str] = []
    for f in folders:
        errors += validate_skill(f)
    errors += validate_plugin_json()
    errors += validate_installers({f.name for f in folders})
    if errors:
        print("\n".join(f"✗ {e}" for e in errors))
        print(f"\n{len(errors)} problem(s) in {len(folders)} skills")
        return 1
    print(f"✓ {len(folders)} skills valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
