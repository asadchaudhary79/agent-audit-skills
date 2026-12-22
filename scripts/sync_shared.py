#!/usr/bin/env python3
"""Copy shared rules, checklists, templates, assets and scripts into each skill.

Skills are installed one by one (e.g. `npx skills add ... --skill database-audit`), so every skill
must be self-contained. The single source of truth lives in `shared/`; this script copies the files
each skill needs into its own `references/`, `assets/` and `scripts/` folders.

Usage:
    python3 scripts/sync_shared.py          # copy files
    python3 scripts/sync_shared.py --check  # exit 1 if any skill copy is missing or out of date
"""
from __future__ import annotations

import filecmp
import shutil
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = ROOT / "shared"
SKILLS = ROOT / "skills"

COMMON = [
    ("core-rules.md", "references/core-rules.md"),
    ("findings-format.md", "references/findings-format.md"),
    ("severity-rubric.md", "references/severity-rubric.md"),
    ("templates/report-files.md", "references/report-files.md"),
    ("schemas/findings.schema.json", "references/findings.schema.json"),
    ("scripts/findings_convert.py", "scripts/findings_convert.py"),
    ("scripts/verify_findings.py", "scripts/verify_findings.py"),
    ("scripts/recon.py", "scripts/recon.py"),
    ("scripts/prescan.py", "scripts/prescan.py"),
    ("scripts/audit_diff.py", "scripts/audit_diff.py"),
    ("scripts/audit_gate.py", "scripts/audit_gate.py"),
    ("scripts/issues_export.py", "scripts/issues_export.py"),
    ("semgrep/agent-audit.yml", "assets/semgrep/agent-audit.yml"),
]

RECON = [("scripts/recon.sh", "scripts/recon.sh")]
DB_ASSETS = [
    ("assets/introspection-postgres.sql", "assets/introspection-postgres.sql"),
    ("assets/introspection-mysql.sql", "assets/introspection-mysql.sql"),
    ("assets/introspection-mongodb.js", "assets/introspection-mongodb.js"),
]


def checklist(name: str) -> tuple[str, str]:
    return (f"checklists/{name}", f"references/{name}")


ALL_AUDIT_CHECKLISTS = [
    checklist(n)
    for n in (
        "architecture-checklist.md",
        "quality-checklist.md",
        "database-checklist.md",
        "ops-checklist.md",
        "dependencies-checklist.md",
        "security-checklist.md",
        "payments-checklist.md",
        "compliance-checklist.md",
    )
]

PACKS = [(f"packs/{n}", f"references/packs/{n}") for n in (
    "README.md", "nextjs.md", "supabase.md", "stripe.md", "prisma.md", "django.md", "fastapi.md", "expo.md",
    "express.md", "mongodb.md")]

MAP: dict[str, list[tuple[str, str]]] = {
    "project-audit": ALL_AUDIT_CHECKLISTS
    + [("templates/client-report-template.md", "references/client-report-template.md")]
    + DB_ASSETS
    + RECON
    + PACKS,
    "quick-project-scan": RECON + PACKS,
    "security-audit": [checklist("security-checklist.md")] + RECON + PACKS,
    "database-audit": [checklist("database-checklist.md")] + DB_ASSETS + PACKS,
    "payment-idempotency-audit": [checklist("payments-checklist.md")] + PACKS,
    "architecture-review": [checklist("architecture-checklist.md")] + RECON + PACKS,
    "code-quality-audit": [checklist("quality-checklist.md")] + PACKS,
    "dependency-audit": [checklist("dependencies-checklist.md")],
    "devops-audit": [checklist("ops-checklist.md")] + PACKS,
    "compliance-gap-audit": [checklist("compliance-checklist.md")],
    "client-readiness-report": [
        ("templates/client-report-template.md", "references/client-report-template.md")
    ],
    "change-review": [
        checklist("change-review-checklist.md"),
        checklist("security-checklist.md"),
        checklist("payments-checklist.md"),
        checklist("database-checklist.md"),
    ] + PACKS,
    "api-security-audit": [checklist("api-security-checklist.md"), checklist("security-checklist.md")] + RECON + PACKS,
    "threat-model": [checklist("threat-model-checklist.md"), checklist("architecture-checklist.md")] + RECON + PACKS,
    "multi-tenant-isolation-audit": [checklist("tenant-isolation-checklist.md"), checklist("database-checklist.md")]
    + DB_ASSETS + PACKS,
    "agent-config-audit": [checklist("agent-config-checklist.md")] + RECON,
    "performance-audit": [checklist("performance-checklist.md")] + DB_ASSETS + PACKS,
    "accessibility-audit": [checklist("accessibility-checklist.md")],
    "remediation-planner": [
        ("templates/remediation-plan-template.md", "references/remediation-plan-template.md"),
        checklist("change-review-checklist.md"),
    ] + PACKS,
    "audit-to-proposal": [("templates/proposal-template.md", "references/proposal-template.md")],
    "ai-agent-security-audit": [checklist("ai-agent-security-checklist.md"), checklist("security-checklist.md")]
    + RECON + PACKS,
}


def plan() -> list[tuple[Path, Path]]:
    pairs = []
    skill_dirs = sorted(p.name for p in SKILLS.iterdir() if p.is_dir())
    missing = set(skill_dirs) - set(MAP)
    extra = set(MAP) - set(skill_dirs)
    if missing or extra:
        sys.exit(f"sync_shared: MAP out of date. Unmapped skills: {sorted(missing)}; "
                 f"mapped but missing: {sorted(extra)}")
    for skill in skill_dirs:
        for src, dst in COMMON + MAP[skill]:
            pairs.append((SHARED / src, SKILLS / skill / dst))
    return pairs


def main() -> int:
    check = "--check" in sys.argv
    problems = 0
    for src, dst in plan():
        if not src.exists():
            print(f"missing shared source: {src.relative_to(ROOT)}")
            problems += 1
            continue
        if check:
            if not dst.exists() or not filecmp.cmp(src, dst, shallow=False):
                print(f"out of date: {dst.relative_to(ROOT)}")
                problems += 1
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        if dst.suffix == ".sh":
            dst.chmod(dst.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    if check:
        print("sync check: OK" if not problems else f"sync check: {problems} problem(s). "
              "Run: python3 scripts/sync_shared.py")
    else:
        print("synced shared files into skills/")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
