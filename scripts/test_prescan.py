#!/usr/bin/env python3
"""Self-test for prescan.py and the local Semgrep rules (CI installs semgrep; gitleaks part is optional).

Checks that every expected rule fires on fixtures/vulnerable-shop, that the decoy files produce no
hits, and that gitleaks output never stores a secret value.
"""
from __future__ import annotations

import json
import secrets
import shutil
import string
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRESCAN = ROOT / "shared" / "scripts" / "prescan.py"
EXPECTED_HITS = {
    ("open-redirect-next-param", "app/api/auth/callback/route.ts"),
    ("client-controlled-amount", "app/api/checkout/route.ts"),
    ("random-idempotency-key", "app/api/checkout/route.ts"),
    ("timing-unsafe-secret-compare", "app/api/cron/expire-orders/route.ts"),
    ("secret-in-query-string", "app/api/cron/expire-orders/route.ts"),
    ("sql-template-interpolation", "app/api/profile/route.ts"),
    ("mass-assignment-dynamic-update", "app/api/profile/route.ts"),
    ("sql-template-interpolation", "app/api/search/route.ts"),
    ("webhook-without-signature-check", "app/api/webhooks/stripe/route.ts"),
    ("empty-catch", "app/api/webhooks/stripe/route.ts"),
    ("react-dangerously-set-inner-html", "app/products/[id]/page.tsx"),
    ("secret-default-fallback", "lib/auth.ts"),
    ("client-exposed-secret-env", "lib/supabase-browser.ts"),
    ("next-production-source-maps", "next.config.js"),
}
DECOY_FILES = {"app/api/orders/route.ts", "app/api/health/route.ts"}


def git_repo(src: Path, dst: Path) -> None:
    shutil.copytree(src, dst)
    for a in (["init", "-q"], ["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "i"]):
        subprocess.run(["git", *a], cwd=dst, check=True)


def prescan(repo: Path, only: str) -> dict:
    subprocess.run([sys.executable, str(PRESCAN), ".", "--out", "docs/audit/t", "--only", only],
                   cwd=repo, check=True, capture_output=True)
    return json.loads((repo / "docs/audit/t/prescan/candidates.json").read_text())


def main() -> int:
    checks = {}
    with tempfile.TemporaryDirectory() as d:
        if shutil.which("semgrep"):
            repo = Path(d) / "shop"
            git_repo(ROOT / "fixtures" / "vulnerable-shop", repo)
            res = prescan(repo, "semgrep")
            got = {(c["rule"], c["path"]) for c in res["candidates"]}
            missing = EXPECTED_HITS - got
            checks[f"all {len(EXPECTED_HITS)} expected semgrep hits (missing: {sorted(missing)})"] = not missing
            checks["no semgrep hits on decoy files"] = not any(c["path"] in DECOY_FILES for c in res["candidates"])
            checks["every candidate has area and severity"] = all(c.get("area") and c.get("severity") for c in res["candidates"])
        else:
            print("- semgrep not installed: rule checks skipped")
        if shutil.which("gitleaks"):
            repo = Path(d) / "leaky"
            repo.mkdir()
            token = "ghp_" + "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(36))
            (repo / "config.js").write_text(f'export const GH = "{token}";\n')
            for a in (["init", "-q"], ["add", "-A"], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "i"]):
                subprocess.run(["git", *a], cwd=repo, check=True)
            res = prescan(repo, "gitleaks")
            blob = "".join(p.read_text() for p in (repo / "docs/audit/t/prescan").iterdir())
            checks["gitleaks finds the planted token"] = any(c["tool"] == "gitleaks" for c in res["candidates"])
            checks["token value never stored"] = token not in blob and token[4:20] not in blob
        else:
            print("- gitleaks not installed: secret checks skipped")
    for k, ok in checks.items():
        print(("✓ " if ok else "✗ ") + k)
    return 0 if checks and all(checks.values()) else (0 if not checks else 1)


if __name__ == "__main__":
    sys.exit(main())
