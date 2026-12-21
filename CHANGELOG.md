# Changelog

## 1.2.0 — 2026-12-21

Accuracy and efficiency release (Phase 2 of the [roadmap](ROADMAP.md)).

- **findings.json** is now the canonical output (JSON Schema), converted to `findings.csv` and
  **SARIF 2.1.0** for GitHub code scanning; stable fingerprints survive line moves.
- **verify_findings.py** checks every reported `file:line` and quoted snippet against the code and
  flags secret-looking evidence; failed findings become `needs-verification`.
- **recon.py** builds a cached `recon.json` with stack detection, reused by every skill.
- **prescan.py** runs scanners first: 28 local Semgrep rules (offline), gitleaks with redaction,
  hadolint, zizmor, squawk; dependency CVE scanners only with `--allow-network`.
- **Severity rubric** with calibration examples, CVSS 4.0 vectors, OWASP Top 10:2025 + CWE mapping,
  a mandatory **false-positive gate** for Medium+ findings, and **accepted risks** in
  `.audit-ignore.yml`. New security checklist section for A10:2025 exceptional conditions.
- **Stack packs** for Next.js, Supabase, Stripe, Prisma, Django, Expo, Express and MongoDB, loaded only
  when the stack is detected (checklist on demand).
- **Fixtures:** `clean-shop` (precision, zero Medium+ expected) and `express-mongo-api` (21 bugs).
- **Incremental re-audits** with `audit_diff.py` and **parallel sub-agents** with `--merge`.
- **CI:** self-tests for every helper plus an end-to-end pipeline on all fixtures; tools-only
  baseline published in the README.
- Fix: prescan never stores Semgrep's matched source lines (they can contain secrets).

## 1.1.0 — 2026-12-11

Phase 1 of the [roadmap](ROADMAP.md): measurable quality and trust.

- **Fixture:** `fixtures/vulnerable-shop`, an intentionally vulnerable Next.js + Postgres/Supabase +
  Stripe app with 42 planted bugs and 3 decoys, plus ground truth in `fixtures/expected/`.
- **Scoring:** `scripts/score_fixture.py` reports recall, decoy false positives, under-rated severity
  and secret leaks for any audit's `findings.csv`; `scripts/test_scorer.py` self-test runs in CI.
- **Evals:** `evals/<skill>.json` for all 12 skills (positive fixture cases + negative trigger cases);
  `scripts/run_evals.py` runs them with and without the skill and writes a benchmark;
  `scripts/validate_evals.py` checks them in CI.
- **Safer credential handling:** new credential rule in core rules; `database-audit` and
  `project-audit` make live DB checks opt-in and hand the user a read-only script instead of using
  connection strings.
- **Repo security:** `SECURITY.md`, `CODEOWNERS`, Dependabot for actions, OpenSSF Scorecard workflow,
  all actions pinned to commit SHAs, `persist-credentials: false`.
- `ROADMAP.md` with phases 1–5.

## 1.0.0 — 2026-12-10

First release.

- 12 skills: `project-audit`, `quick-project-scan`, `security-audit`, `database-audit`,
  `payment-idempotency-audit`, `architecture-review`, `code-quality-audit`, `dependency-audit`,
  `devops-audit`, `compliance-gap-audit`, `client-readiness-report`, `change-review`.
- Shared core rules (read-only, secret masking, evidence), severity/ID/CSV format, client priority
  mapping (P0–P3).
- Read-only `recon.sh` and database introspection scripts for Postgres/Supabase, MySQL and MongoDB.
- Claude Code marketplace manifest; `npx skills` compatible layout.
- Single-prompt version in `prompts/`.

- One-command installers: `install.sh` (macOS/Linux/WSL) and `install.ps1` (Windows).
