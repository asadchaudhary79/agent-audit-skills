# Roadmap

Where this project is going, in order. Each phase builds on the previous one. Status: ✅ done ·
🚧 in progress · ⏳ planned.

## Phase 1 — Trust & quality foundation (v1.1) ✅

| # | Item | Status |
|---|---|---|
| 1.1 | Intentionally vulnerable fixture app (`fixtures/vulnerable-shop`) with 40+ planted bugs and decoys | ✅ |
| 1.2 | Ground truth (`fixtures/expected/vulnerable-shop.json`) and scorer (`scripts/score_fixture.py`): recall, decoy false positives, under-rated severity, secret-leak check | ✅ |
| 1.3 | Evals for all 12 skills (`evals/<skill>.json`): positive cases on the fixture + negative trigger cases | ✅ |
| 1.4 | Eval runner (`scripts/run_evals.py`): with-skill vs without-skill runs, assertions, benchmark | ✅ |
| 1.5 | Credential-safe wording (no pasted credentials, opt-in read-only DB checks) for skills.sh audits | ✅ |
| 1.6 | Repo hygiene: SECURITY.md, CODEOWNERS, Dependabot, SHA-pinned actions, OpenSSF Scorecard | ✅ |
| 1.7 | First published benchmark: run evals with at least two agents and publish recall per skill | ⏳ |
| 1.8 | Description tuning: 10 should-trigger / 5 should-not prompts per skill | ⏳ |

## Phase 2 — Professional standards & output (v1.2) ⏳

- Map every finding to **OWASP Top 10:2025**, **ASVS 5.0** requirement IDs, **CWE** and **CVSS 4.0**;
  add an "exceptional conditions" (A10:2025) section to the security checklist.
- Canonical `findings.json` with a JSON Schema; generate CSV, Markdown and **SARIF 2.1.0** from it
  (`scripts/findings_to_sarif.py`) for GitHub code scanning.
- **False-positive gate:** a refuter step that tries to disprove each finding before it is reported.
- `.audit-ignore.yml` for accepted risks (reason, owner, expiry).
- **Re-audit / diff mode:** Fixed / Still open / New / Regressed against a previous run.
- HTML report with charts, exportable to PDF, with optional company branding.

## Phase 3 — New skills & platform packs (v1.3–v1.4) ⏳

`ai-agent-security-audit` (OWASP Top 10 for Agentic Applications 2026) · `api-security-audit`
(OWASP API Top 10) · `threat-model` (STRIDE + data-flow diagram) · `mobile-app-audit` ·
`remediation-planner` (fix PRs one by one with tests) · `audit-to-proposal` (findings → SOW with
estimates) · `accessibility-audit` (WCAG 2.2 AA) · `performance-audit`.
Platform packs loaded on detection: Supabase, Firebase, Next.js, Stripe, Prisma, Django.

## Phase 4 — Automation & integrations (v2.0) ⏳

- GitHub Action: run `change-review` on PRs, upload SARIF, block on a severity threshold; skip fork
  PRs by default (prompt-injection safety).
- Export findings to GitHub Issues / Linear / Jira with P0–P3 labels.
- Scheduled monthly dependency + DevOps audit workflow template.
- Codex marketplace instructions and `agents/openai.yaml` for ChatGPT workspace import.

## Phase 5 — Distribution & community ⏳

Docs site with sample reports from the fixture, demo video, trophy case (with permission),
awesome-list submissions, release notes with eval scores for every version.

## How we measure

- Fixture recall ≥ 85% and zero decoy false positives for each skill (with skill loaded).
- Every eval passes for the supported agents; with-skill clearly beats without-skill.
- skills.sh security audits: Pass on all three auditors.
- OpenSSF Scorecard ≥ 7.

Have an idea? Open an issue with the label `roadmap`.
