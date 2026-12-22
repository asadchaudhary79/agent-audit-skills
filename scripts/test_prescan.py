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
    ("connection-string-with-password", ".env"),
    ("connection-string-with-password", ".mcp.json"),
    ("llm-call-in-unbounded-loop", "app/api/assistant/route.ts"),
    ("llm-tool-args-executed", "app/api/assistant/route.ts"),
    ("react-dangerously-set-inner-html", "components/AssistantMessage.tsx"),
}
EXPRESS_HITS = {
    ("secret-default-fallback", "src/config.js"), ("hardcoded-session-secret", "src/config.js"),
    ("connection-string-with-password", "src/config.js"), ("jwt-insecure-verify", "src/middleware/auth.js"),
    ("mass-assignment-orm-body", "src/routes/auth.js"), ("nosql-operator-injection", "src/routes/auth.js"),
    ("path-traversal-user-path", "src/routes/files.js"), ("command-injection-template", "src/routes/files.js"),
    ("mongo-where-injection", "src/routes/notes.js"), ("mass-assignment-orm-body", "src/routes/notes.js"),
    ("cors-wildcard-credentials", "src/server.js"), ("error-stack-in-response", "src/server.js"),
    ("plaintext-password", "src/routes/auth.js"), ("express-session-cookie-insecure", "src/server.js"),
    ("express-session-no-csrf", "src/server.js"), ("express-no-security-headers", "src/server.js"),
}
PY_HITS = {
    ("jwt-insecure-verify", "app/auth.py"), ("python-weak-password-hash", "app/auth.py"),
    ("python-secret-default-fallback", "app/config.py"), ("connection-string-with-password", "app/config.py"),
    ("fastapi-debug-true", "app/main.py"), ("fastapi-cors-wildcard-credentials", "app/main.py"),
    ("python-traceback-in-response", "app/main.py"), ("python-float-money", "app/models.py"),
    ("template-autoescape-disabled", "app/render.py"), ("python-sql-fstring", "app/routers/items.py"),
    ("python-setattr-mass-assignment", "app/routers/items.py"),
    ("python-request-path-traversal", "app/routers/files.py"), ("python-shell-injection", "app/routers/files.py"),
    ("python-unsafe-deserialization", "app/routers/files.py"), ("python-request-ssrf", "app/routers/files.py"),
    ("python-tls-verify-disabled", "app/routers/files.py"),
    ("python-client-controlled-amount", "app/routers/billing.py"), ("random-idempotency-key", "app/routers/billing.py"),
    ("python-webhook-no-signature", "app/routers/billing.py"), ("python-bare-except-pass", "app/routers/billing.py"),
    ("python-secret-default-fallback", "admin_site/admin_site/settings.py"),
    ("django-debug-true", "admin_site/admin_site/settings.py"),
    ("django-allowed-hosts-wildcard", "admin_site/admin_site/settings.py"),
    ("django-insecure-cookies", "admin_site/admin_site/settings.py"),
    ("django-csrf-exempt", "admin_site/accounts/views.py"), ("django-mark-safe-variable", "admin_site/accounts/views.py"),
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
            repo2 = Path(d) / "api"
            git_repo(ROOT / "fixtures" / "express-mongo-api", repo2)
            got2 = {(c["rule"], c["path"]) for c in prescan(repo2, "semgrep")["candidates"]}
            missing2 = EXPRESS_HITS - got2
            checks[f"all {len(EXPRESS_HITS)} expected hits on express-mongo-api (missing: {sorted(missing2)})"] = not missing2
            checks["no hit on express decoy GET /notes list or /health"] = not any(
                c["path"] == "src/routes/notes.js" and c["line"] < 12 for c in prescan(repo2, "semgrep")["candidates"])
            repo4 = Path(d) / "py"
            git_repo(ROOT / "fixtures" / "python-api", repo4)
            py_c = prescan(repo4, "semgrep")["candidates"]
            got4 = {(c["rule"], c["path"]) for c in py_c}
            missing4 = PY_HITS - got4
            checks[f"all {len(PY_HITS)} expected hits on python-api (missing: {sorted(missing4)})"] = not missing4
            checks["no hit on python decoys (own-items list, /health, signed Django webhook)"] = not any(
                c["path"] == "admin_site/accounts/webhooks.py"
                or (c["path"] == "app/routers/items.py" and c["line"] < 18)
                or (c["path"] == "app/main.py" and 22 <= c["line"] <= 26) for c in py_c)
            repo3 = Path(d) / "clean"
            git_repo(ROOT / "fixtures" / "clean-shop", repo3)
            clean_hits = prescan(repo3, "semgrep")["candidates"]
            checks[f"zero semgrep hits on clean-shop (got {[(c['rule'], c['path']) for c in clean_hits]})"] = not clean_hits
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
