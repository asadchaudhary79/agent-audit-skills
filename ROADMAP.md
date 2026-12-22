# Roadmap

Where this project is going, in order. Each phase builds on the previous one. Status: ✅ done ·
🚧 in progress · ⏳ planned.

## Phase 1 — Trust & quality foundation (v1.1) ✅

| # | Item | Status |
|---|---|---|
| 1.1 | Intentionally vulnerable fixture app (`fixtures/vulnerable-shop`) with 40+ planted bugs and decoys | ✅ |
| 1.2 | Ground truth (`fixtures/expected/vulnerable-shop.json`) and scorer (`scripts/score_fixture.py`): recall, decoy false positives, under-rated severity, secret-leak check | ✅ |
| 1.3 | Evals for all skills (`evals/<skill>.json`): positive cases on the fixture + negative trigger cases | ✅ |
| 1.4 | Eval runner (`scripts/run_evals.py`): with-skill vs without-skill runs, assertions, benchmark | ✅ |
| 1.5 | Credential-safe wording (no pasted credentials, opt-in read-only DB checks) for skills.sh audits | ✅ |
| 1.6 | Repo hygiene: SECURITY.md, CODEOWNERS, Dependabot, SHA-pinned actions, OpenSSF Scorecard | ✅ |
| 1.7 | First published benchmark: run evals with at least two agents and publish recall per skill (tools-only baseline published in v1.2) | 🚧 |
| 1.8 | Description tuning: 10 should-trigger / 5 should-not prompts per skill | ⏳ |

## Phase 2 — Accuracy, efficiency & professional output (v1.2) ✅

| # | Item | Status |
|---|---|---|
| 2.1 | Canonical `findings.json` (JSON Schema) with CSV and SARIF 2.1.0 export | ✅ |
| 2.2 | `verify_findings.py`: every `file:line` and snippet checked against the code; secret-looking evidence flagged | ✅ |
| 2.3 | Cached `recon.json` with stack detection | ✅ |
| 2.4 | Tools-first `prescan.py` with 28 local Semgrep rules, gitleaks (redacted), hadolint, zizmor, squawk; CVE scanners opt-in | ✅ |
| 2.5 | Severity rubric (CVSS 4.0, OWASP Top 10:2025 + CWE), false-positive gate, `.audit-ignore.yml` | ✅ |
| 2.6 | Stack packs (Next.js, Supabase, Stripe, Prisma, Django, Expo, Express, MongoDB) and checklist-on-demand | ✅ |
| 2.7 | Fixtures `clean-shop` (precision) and `express-mongo-api` (second stack) | ✅ |
| 2.8 | Incremental re-audits (`audit_diff.py`) and parallel sub-agents with `--merge` | ✅ |
| 2.9 | End-to-end pipeline test and tools-only baseline | ✅ |
| 2.10 | HTML/PDF report with charts and branding | ⏳ moved to Phase 4 |
| 2.11 | ASVS 5.0 requirement-level mapping table | ⏳ |

## Phase 3 — New skills & platform packs (v1.3–v1.4) 🚧

| # | Item | Status |
|---|---|---|
| 3.1 | `api-security-audit` (OWASP API Security Top 10:2023, GraphQL, shadow/zombie APIs) | ✅ v1.3 |
| 3.2 | `threat-model` (STRIDE per element, Mermaid data-flow diagram with trust boundaries) | ✅ v1.3 |
| 3.3 | `multi-tenant-isolation-audit` (tenant-scope matrix, RLS, caches, storage, jobs) | ✅ v1.3 |
| 3.4 | `agent-config-audit` (Claude Code/Cursor/Copilot/Codex configs, hooks, MCP servers, prompt injection) | ✅ v1.3 |
| 3.5 | `performance-audit` (N+1, unbounded queries, indexes, bundle, rendering) | ✅ v1.3 |
| 3.6 | `accessibility-audit` (WCAG 2.2 AA from code) | ✅ v1.3 |
| 3.7 | `remediation-planner` (ordered fix plan; fix one finding per branch, test first) | ✅ v1.3 |
| 3.8 | `audit-to-proposal` (findings → SOW with phases, hours and acceptance criteria) | ✅ v1.3 |
| 3.9 | `ai-agent-security-audit` (OWASP Top 10 for Agentic Applications 2026, for apps that ship agents) | ✅ v1.4 |
| 3.10 | `mobile-app-audit` | ⏳ |
| 3.11 | Packs for detected stacks without one: Firebase, NestJS, FastAPI, Flask, Drizzle, SvelteKit, Nuxt | ⏳ |
| 3.12 | Languages beyond JS/Python: Laravel/PHP, Rails, Spring Boot, Go, .NET (recon, packs, Semgrep rules) | ⏳ |

## Phase 4 — Automation & integrations (v2.0) ⏳

- HTML report with severity charts, exportable to PDF, with optional company branding.
- ✅ v1.4 — GitHub Action: run `change-review` on PRs, upload SARIF, block on a severity threshold; skip fork
  PRs by default (prompt-injection safety). Baselines with `audit_gate.py`.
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
