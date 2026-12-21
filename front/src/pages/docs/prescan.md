---
layout: ../../layouts/DocsLayout.astro
title: Prescan and scanners
description: Deterministic scanners run first and hand the agent a list of candidates to confirm or reject.
editPath: src/pages/docs/prescan.md
---

## What runs

`prescan.py` runs whatever is installed and skips the rest.

| Tool | Checks | Notes |
|---|---|---|
| Semgrep | 28 local `aas.*` rules: secrets in client env, SQL and NoSQL injection, XSS, open redirects, mass assignment, weak JWT checks, random idempotency keys, unsigned webhooks, client-set prices, swallowed errors, debug flags, TLS off, CORS with credentials… | Runs with `--metrics=off`, offline |
| gitleaks | Secrets in files and git history | Always `--redact`; only metadata is kept |
| hadolint | Dockerfiles | |
| zizmor | GitHub Actions security | `--offline` |
| squawk | Postgres migration safety (locks, destructive changes) | |
| osv-scanner, npm audit, pip-audit | Known CVEs in dependencies | **Only with `--allow-network`** |

## Output

```text
docs/audit/<date>/prescan/
├── candidates.json   # C001, C002… with tool, rule, path, line, severity, CWE
├── summary.md        # tool status table + candidate list
└── raw/              # raw tool output, with matched source lines stripped
```

A real run on the repository's `vulnerable-shop` test app:

```text
- semgrep: ok: 15 hits, 0 errors
- gitleaks: ok: 0 possible secrets (values redacted)
- hadolint: not installed — skipped
- dependency CVE scanners: not run (offline)
15 candidates → prescan/candidates.json
```

## Candidates are leads

The agent confirms or rejects each candidate by reading the code. Confirmed ones become findings with their own IDs; rejected ones are listed under "Rejected candidates" with the reason.

## Network access

By default nothing leaves your machine. Dependency CVE scanners send package names and versions (never code) to public vulnerability databases, so they run only when you agree:

```text
You can use the network for dependency checks.
```

or `python3 prescan.py . --out <dir> --allow-network`.

## Run only some tools

```bash
python3 prescan.py . --out docs/audit/2026-12-21 --only semgrep,gitleaks
```
