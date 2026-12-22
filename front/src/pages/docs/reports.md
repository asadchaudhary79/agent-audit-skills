---
layout: ../../layouts/DocsLayout.astro
title: Reading the reports
description: Every skill writes into one folder. This page explains each file and where to start.
editPath: src/pages/docs/reports.md
---

By default the reports go to `docs/audit/<YYYY-MM-DD>/` in the audited project. Say *"save to audits/"* to change it.

## Where to start

<figure class="shot"><a href="/sample-report/"><img src="/docs/sample-internal-findings.webp" alt="Sample 00-README.md: verdict, severity counts and findings by area" width="1200" height="820" loading="lazy" decoding="async" /></a><figcaption><code>00-README.md</code> from the <a href="/sample-report/#internal">sample report</a>: verdict, severity counts and findings by area.</figcaption></figure>

1. **`00-README.md`**: the verdict (*Safe to build on*, *Build on after fixing X*, or *Needs significant rework first*), a health scorecard, severity counts and the top 10 findings with links.
2. **`16-action-plan.md`**: what to do *now*, *this week*, in the *next 2 to 4 weeks*, and *later*.
3. The detailed file for the area you care about.

## The file map

<figure class="shot"><a href="/sample-report/"><img src="/docs/sample-report-folder.webp" alt="Sample report folder with every file a full audit writes" width="1200" height="820" loading="lazy" decoding="async" /></a><figcaption>Every file of a full audit, in one folder. <a href="/sample-report/#files">Open the sample folder</a>.</figcaption></figure>

| File | Written by | Contents |
|---|---|---|
| `00-README.md` | every skill (`project-audit` writes the full one) | Verdict, scorecard, top findings, index |
| `01-project-overview.md` | `project-audit`, `quick-project-scan` | Purpose, users and roles, journeys, regulated data |
| `02-tech-stack.md` | `architecture-review` | Stack with versions, latest versions, outdated or duplicated tools |
| `03-architecture.md` | `architecture-review` | Style, Mermaid diagrams, boundaries, data flow, scalability |
| `04-code-structure.md` | `architecture-review` | Annotated tree, conventions, "where to add X" |
| `05-code-quality.md` | `code-quality-audit` | Hotspots, duplication, dead code, error handling |
| `06-data-and-database.md` | `database-audit` | ER diagram, per-table matrix, confusion list, migration plan |
| `07-api-and-integrations.md` | `security-audit` | Endpoint inventory, third-party integrations |
| `08-security-audit.md` | `security-audit` | Security findings, route × guard matrix |
| `08b-payments-and-idempotency.md` | `payment-idempotency-audit` | Payment flow matrix ✅ ⚠️ ❌ ❓, "Is idempotency implemented?" |
| `09-secrets-and-env.md` | `security-audit` | Secret **names only**, never values; `.env.example` gaps |
| `10-performance.md` | `performance-audit` (full), `code-quality-audit` (short) | Hot paths, performance findings, top 5 wins |
| `11-testing.md` | `code-quality-audit` | Test results, coverage, untested critical flows |
| `12-devops-ci-observability.md` | `devops-audit` | CI, environments, containers, logging and monitoring |
| `13-dependencies.md` | `dependency-audit` | Vulnerabilities, outdated packages, licences, upgrade plan |
| `14-compliance-privacy.md` | `compliance-gap-audit` | Data map, control tables, privacy gaps |
| `15-tech-debt-register.md` | `code-quality-audit` | Debt items sorted by impact ÷ effort |
| `16-action-plan.md` | `project-audit` | Prioritised plan with effort and owner placeholders |
| `17-onboarding-guide.md` | `project-audit`, `quick-project-scan` | How to run it locally, glossary, gotchas |
| `18-client-production-readiness-report.md` | `client-readiness-report` | The client-facing report |
| `19-threat-model.md` | `threat-model` | Assets, attackers, data-flow diagram with trust boundaries, STRIDE table, top risks |
| `20-api-security.md` | `api-security-audit` | Operation inventory, OWASP API Top 10 results, shadow and zombie APIs |
| `21-tenant-isolation.md` | `multi-tenant-isolation-audit` | Tenancy model, tenant-scope matrix, cross-tenant scenarios |
| `22-agent-config.md` | `agent-config-audit` | Agent configs, capability matrix, hooks, MCP servers, hidden instructions |
| `23-accessibility.md` | `accessibility-audit` | WCAG 2.2 AA summary table and per-flow results |
| `24-remediation-plan.md` | `remediation-planner` | Ordered fix units, test first; `24-remediation-log.md` when fixing |
| `25-proposal.md` | `audit-to-proposal` | Client-facing scope of work with phases, hours and acceptance criteria |
| `26-ai-security.md` | `ai-agent-security-audit` | AI features, tool risk matrix, ship verdict |
| `change-review-<branch>.md` | `change-review` | Pre-merge review with a verdict |
| `findings.json` | every skill | Canonical findings (see [Findings and severity](/docs/findings/)) |
| `findings.csv` · `findings.sarif` | `findings_convert.py` | Spreadsheet import and GitHub code scanning (with the fix in each alert) |
| `findings.html` | `findings_convert.py` | Developer report: filters, search, current vs fixed code, how to verify ([sample](/samples/findings.html)) |
| `recon.json` · `prescan/` | helper scripts | Repository map and scanner candidates |
| `issues/` | `issues_export.py` (on request) | One GitHub issue body per open finding; `created.json` after `--create` (see below) |
| `audit-diff.md` | `audit_diff.py` | Fixed, still open, new and regressed since last audit |
| `AUDIT_PROGRESS.md` | every skill | Working checklist, so you can resume |

## Turn findings into GitHub issues

Ask for tickets ("open GitHub issues for the audit findings") and `remediation-planner` runs:

```bash
python3 scripts/issues_export.py docs/audit/2026-12-22 --repo your-org/your-app            # preview, sends nothing
python3 scripts/issues_export.py docs/audit/2026-12-22 --repo your-org/your-app --create   # after you confirm
```

- One issue per open finding at **medium or above** (`--min-severity`, `--max` to change), most severe first.
- Labels `audit`, `severity:<level>` and `area:<AREA>`; missing labels are created.
- The body has the severity, a link to the exact line at the audited commit, what is wrong, the current and fixed code, do and don't rules and how to verify the fix.
- Accepted risks are skipped, and anything that looks like a secret is replaced with `[redacted]`.
- A hidden fingerprint in each body means the next audit skips findings that already have an issue, open or closed, instead of opening duplicates.

`--create` uses the GitHub CLI (`gh`) you are already logged in with. The agent never runs it without asking.

<figure class="shot"><img src="/docs/github-issues-list.webp" alt="GitHub issue list with five critical findings from a NodeGoat audit, each labelled audit, severity:critical and area:SEC or area:DEP" width="1060" height="466" loading="lazy" decoding="async" /><figcaption>The issues <code>--create</code> opened for the critical findings of the NodeGoat audit, in a private test repository.</figcaption></figure>

<figure class="shot"><img src="/docs/github-issue.webp" alt="One GitHub issue: severity, a link to app/routes/contributions.js line 32, what is wrong, how it is triggered, impact, current and fixed code, do and don't rules and how to verify the fix" width="1060" height="1292" loading="lazy" decoding="async" /><figcaption>One issue: a link to the exact line, the current and fixed code, do and don't rules and how to verify the fix. Issue text as rendered by GitHub.</figcaption></figure>

## The health scorecard

`00-README.md` scores each area from 1 to 5, with a one-line reason: Security, Payments and idempotency, Database design, Architecture, Code quality, Type safety, Performance, Testing, CI/CD and ops, Observability, Documentation, Dependency health and Compliance readiness.

`5` excellent · `4` good, minor issues · `3` acceptable, needs work · `2` poor, real risk · `1` critical.

## "Checked", "N/A" and "Not tested"

Reports also show what is fine, so you know it was looked at:

- `✅ <Section> — checked — OK: <what was verified>`
- `N/A — <reason>`, for example no payments in the project
- **Not tested**, for anything that would need live access the agent didn't have

<div class="callout note"><b>Review before sharing</b><p>Internal reports contain file paths and evidence. Share the <a href="/docs/client-report/">client report</a> outside your team instead; it leaves those out on purpose.</p></div>
