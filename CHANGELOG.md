# Changelog

## Unreleased

- **Rejected findings are rechecked when a new caller appears.** A function can be safe only because every
  caller is guarded; a route added later without the guard made the old rejection wrong while none of
  its saved files changed. `callers_of` names such functions, `findings_convert.py` records the files that
  mention them, and `audit_diff.py` asks for a recheck when a new file does or a known caller changes.
- **README leads with what scanners miss:** 0 of the 11 planted database bugs in `vulnerable-shop`. The
  tools-only baseline is now also split by area, in the README and the docs.
- `test_pipeline.py` prints the baseline per area, so the numbers can be checked in CI.

## 1.7.0 — 2026-12-28

Rejected findings are remembered between audits.

- **New `rejected` list in `findings.json`.** When the false-positive gate refutes a finding, the audit
  records the reason and every file that proves it wrong. `findings_convert.py` validates the list and
  stores a hash of those files. Before, the reason was only in the report and the next audit could
  raise the same false alarm.
- **`audit_diff.py --changed-since`** lists earlier false positives that still hold and those to recheck
  because a file behind the rejection changed or is gone. Comparing two audits carries the ones that
  still hold into the new `findings.json`.
- `--merge` keeps rejections from parallel sub-agents; if one reported the issue, the finding wins.
- Audits made before this version have no `rejected` list, so this starts with the next audit.

## 1.6.1 — 2026-12-22

- **Fix: `issues_export.py --create` could open duplicates when run twice in a row.** Found by testing
  against a real (private) GitHub repo: listing issues filtered by label lagged behind issues created
  seconds earlier, so the second run did not see them. It now lists issues without the label filter
  and also remembers every issue it opened in `issues/created.json` (appended, not overwritten).
  `test_issues.py` covers an immediate re-run.

## 1.6.0 — 2026-12-22

Python support and GitHub issues.

- **New fixture `fixtures/python-api`**: a FastAPI + SQLAlchemy service with a Django admin site, 31
  planted bugs and 3 decoys (an own-items list, a public `/health`, and a `@csrf_exempt` Stripe
  webhook that does verify its signature). Ground truth in `fixtures/expected/python-api.json`; it is
  part of `test_pipeline.py`, `test_prescan.py` and the `security-audit` evals.
- **New stack pack `fastapi.md`** (FastAPI and Flask), loaded when recon detects `fastapi` or `flask`.
  The Django pack gains password hashing, `SECRET_KEY` and Host-header checks.
- **Semgrep: 19 new Python rules** (58 in total): secret defaults, MD5/SHA password hashes, shell
  injection, unsafe `pickle`/`yaml.load`, request data reaching file paths or outbound URLs (taint),
  `setattr` mass assignment in handlers, CORS with credentials, tracebacks in responses,
  `FastAPI(debug=True)`, Django `ALLOWED_HOSTS`, insecure cookies, `CORS_ALLOW_ALL_ORIGINS`,
  `@csrf_exempt` without a signature check, `mark_safe` on formatted strings in views, client-set
  Stripe amounts, unsigned webhooks, `verify=False`, and floats for money. `python-sql-fstring` also
  catches `text(f"...")` and skips `migrations/`.
  Tools-only baseline on the new fixture: 26 of 31, no false positives. The rules were written with
  that fixture, so the number is high by design; on full-stack-fastapi-template, djangoproject.com and
  NetBox the new rules flagged 2 candidates in total.
- **Fix:** `tls-verify-disabled` listed Python with JavaScript, so its `requests(..., verify=False)`
  pattern never ran on Python files. Python now has its own `python-tls-verify-disabled` rule.
- **GitHub issues export** (`issues_export.py`, in every skill): one issue per open finding at
  medium or above, with severity/area labels, a link to the line at the audited commit, the fix and
  before/after code. Preview by default; `--create` (through `gh`, only after the user confirms) skips
  findings that already have an issue thanks to a hidden fingerprint, and redacts secret-looking
  values. `remediation-planner` offers it when you ask for tickets.

## 1.5.2 — 2026-12-22

Express session, CSRF and header rules, also found missing on OWASP NodeGoat.

- **Semgrep: four new rules** (39 in total). On NodeGoat the scanner step now flags 16 candidates
  instead of 11. None of them hit `fixtures/clean-shop`.
  - `express-session-cookie-insecure`: `express-session` or `cookie-session` without
    `cookie.secure`, or with `secure: false` / `httpOnly: false` (CWE-614, CWE-1004).
  - `express-session-no-csrf`: an Express app with cookie sessions, no CSRF middleware (`csurf`,
    `csrf-csrf`, `csrf-sync`, `lusca`) and no `sameSite` on the cookie (CWE-352).
  - `express-no-security-headers`: `express()` in a file that never loads `helmet` (CWE-693).
  - `session-fixation-no-regenerate`: the user id stored in the session outside
    `req.session.regenerate()` (CWE-384).
- **`plaintext-password`** also catches a user object built with the `password` shorthand and then
  passed to `insert`, `insertOne`, `save` or `create`.

## 1.5.1 — 2026-12-22

Gaps found by running the skills on OWASP NodeGoat, a real Express/MongoDB app.

- **Semgrep: five new rules** (35 in total). On NodeGoat the scanner step now flags 11 candidates
  instead of 4. None of them hit `fixtures/clean-shop`.
  - `eval-request-input`: request data reaching `eval`, `new Function`, `vm.*` or a string
    `setTimeout` (server-side JavaScript injection, CWE-95).
  - `ssrf-user-controlled-url`: request data used as the URL for `fetch`, `needle`, `axios`, `got`,
    `request`, `http(s)` and similar (CWE-918).
  - `template-autoescape-disabled`: `autoescape: false` or `noEscape: true` in template setup (XSS).
  - `redos-nested-quantifier`: regexes such as `([0-9]+)+` that can backtrack for minutes (CWE-1333).
  - `plaintext-password`: passwords looked up, stored or compared as plain text (CWE-256/916). It
    also catches the planted plain-text login in `fixtures/express-mongo-api` (EX-SEC-02).
- **Severity icons are the same everywhere.** The CI summary from `audit_gate.py` now uses the icons
  from the finding format and `findings.html` (🔴 critical, 🔴 high, 🟠 medium, 🟢 low, ℹ️ info)
  instead of its own set.

## 1.5.0 — 2026-12-22

Reports that tell a developer exactly how to fix each finding.

- **Finding format**: every finding now explains what is wrong, how it is triggered and its impact,
  shows the **current code next to the fixed code**, says why the fix works, gives do and don't rules,
  and says how to verify the fix. New optional `findings.json` fields: `trigger`, `fix_example`
  (`language`, `before`, `after`, `why`), `guidance` (`do`, `dont`) and `verify_fix`.
- **`findings.html`**: `findings_convert.py` now also writes one offline developer report with
  severity counts, filters, search and every finding's fix. It loads nothing from the network and
  escapes all finding text. The GitHub Action keeps it in the report artifact.
- **SARIF help**: each code scanning alert shows the explanation, the current and fixed code, the
  rules and how to verify, with CWE links.
- **CI summary**: `audit_gate.py` adds a collapsed "How to fix" block for each blocking finding.
- **Sample report**: six detailed findings on the vulnerable-shop app (verified against its code),
  and a sample `findings.html` kept in sync by `scripts/build_sample_report.py --check` in CI.

## 1.4.1 — 2026-12-22

- **GitHub Action**: listed on the GitHub Marketplace. The `action.yml` description is now under
  the Marketplace limit of 125 characters. No change to how the Action or the skills work.

## 1.4.0 — 2026-12-22

A new skill for apps that ship AI features, and a GitHub Action that reviews pull requests.

- **`ai-agent-security-audit`**: audits chatbots, copilots, tool-calling agents and RAG features
  against the OWASP Top 10 for LLM Applications 2025 and the OWASP Top 10 for Agentic Applications
  2026. It covers prompt injection (direct and indirect), tools that act without confirmation,
  tools that run with admin keys, model output reaching SQL, code or raw HTML, secrets and PII in
  prompts, memory and vector search not scoped per user, and missing rate limits, `max_tokens` and
  loop limits. Writes `26-ai-security.md` with a tool risk matrix and a ship verdict, prefix `AI-`.
- **GitHub Action** (`action.yml`): runs a skill with Claude Code in report-only mode, uploads
  SARIF, keeps the report as an artifact and fails only on new findings. Fork pull requests are
  skipped by default; the baseline and `.audit-ignore.yml` are read from the base branch.
- **`audit_gate.py`**: CI gate with `--fail-on` and baselines (`--write-baseline`). Known findings
  match by fingerprint or by area + file + symbol, never by line number.
- **`findings_convert.py --reset-suppressed`**: clears earlier suppressions so only a trusted ignore
  file applies.
- **Schema and converter:** new area `AI` (tagged `security` in SARIF).
- **recon.py:** new `llm_signal_files` field (files that call an AI SDK).
- **Semgrep:** two AI rules (`llm-call-in-unbounded-loop`, `llm-tool-args-executed`), 30 in total.
- **Fixtures:** `vulnerable-shop` has an AI shopping assistant with 7 planted bugs and one decoy (an
  admin-only summary endpoint done right); `clean-shop` has the same assistant built safely.
- **Fixed:** `install.ps1` installed only 12 of the 20 skills, and `install.sh --uninstall` removed
  only those 12. Both now list every skill, and `validate.py` fails if they drift again.

## 1.3.0 — 2026-12-21

Eight new skills (Phase 3 of the [roadmap](ROADMAP.md)), for 20 in total.

- **`api-security-audit`**: OWASP API Security Top 10:2023 operation by operation. It covers BOLA,
  BOPLA, resource limits, BFLA, sensitive flows, SSRF, GraphQL, and shadow and zombie APIs.
  Writes `20-api-security.md`, prefix `API-`.
- **`threat-model`**: STRIDE per element and data flow, a Mermaid data-flow diagram with trust
  boundaries, abuse cases and ranked risks. Every mitigation cites evidence. Writes `19-threat-model.md`,
  prefix `THR-`.
- **`multi-tenant-isolation-audit`**: tenancy model, a tenant-scope matrix, RLS and ORM scope bypasses,
  caches, storage, search and jobs, with two-tenant staging tests. Writes `21-tenant-isolation.md`,
  prefix `TEN-`.
- **`agent-config-audit`**: Claude Code, Cursor, Copilot, Codex and Gemini configs, hooks, MCP
  servers, instruction files with hidden prompt injection, and AI steps in CI. Writes
  `22-agent-config.md`, prefix `AGT-`.
- **`performance-audit`**: N+1 queries, unbounded results, indexes, pooling, blocking work, bundle and
  rendering. Writes the full `10-performance.md` with the top 5 wins.
- **`accessibility-audit`**: WCAG 2.2 AA from the code, with a criterion-by-criterion summary. Writes
  `23-accessibility.md`, prefix `A11Y-`.
- **`remediation-planner`**: ordered fix units with a test written first. In fix mode it changes one
  finding per branch and never pushes. Writes `24-remediation-plan.md`.
- **`audit-to-proposal`**: client-facing statement of work with phases, hour ranges, contingency and
  acceptance criteria. It prices only with the rate the user gives. Writes `25-proposal.md`.
- **Schema and converter:** new areas `API`, `THR`, `TEN`, `AGT`, `A11Y`. Security-type areas are
  tagged `security` in SARIF.
- **recon.py:** new `agent_config_files`, `api_spec_files` and `tenant_signal_files` fields.
- **Fixtures:** `vulnerable-shop` now has unsafe agent configuration (`.claude/settings.json`,
  `.mcp.json`, a Cursor rule with a hidden instruction) and an inaccessible `ProductCard`. Their safe
  twins are in `clean-shop`. Ground truth grows from 42 to 54 bugs, and existing bugs are tagged for
  the new skills. The tools-only baseline is now 15/54.
- **Evals** for all eight skills, covering positive cases, precision on `clean-shop` and negative
  triggers.
- **Fix:** `prescan.py` now stores repo-relative POSIX paths on Windows (Semgrep reported `app\api\…`).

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
