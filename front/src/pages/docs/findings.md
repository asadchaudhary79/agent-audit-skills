---
layout: ../../layouts/DocsLayout.astro
title: Findings and severity
description: How a finding is structured, how severity and client priority are chosen, and the files they are exported to.
editPath: src/pages/docs/findings.md
---

## Anatomy of a finding

```markdown
### SEC-003 · 🔴 High · Order API returns any user's order (IDOR)
- Where: app/api/orders/[id]/route.ts:9
- What: The query filters by order id only, not by the signed-in user.
- Impact: Any signed-in user can read every order, including addresses.
- Evidence: const rows = await query("SELECT * FROM orders WHERE id = $1", [params.id]);
- Fix: Add `AND user_id = $2` with the session user id; return 404 when no row matches.
- Effort: S · Confidence: Confirmed in code · Status: Open
```

## Severity

| | Severity | Meaning |
|---|---|---|
| 🔴 | **Critical** | Remote or unauthenticated compromise, mass data leak, money theft, double charge, data loss, outage |
| 🔴 | **High** | Auth bypass, privilege escalation, sensitive data exposure, cost abuse at scale |
| 🟠 | **Medium** | Needs an account or specific conditions; partial data; real maintainability or performance cost |
| 🟢 | **Low** | Hardening, clean-up, consistency |
| ℹ️ | **Info** | Design notes, no direct impact |

Severity follows a written rubric with calibration examples, **CVSS 4.0** vectors and a mapping to **OWASP Top 10:2025** and **CWE**. Every Medium or higher finding must pass the [false-positive gate](/docs/verification/).

**Confidence:** Confirmed live (read-only) · Confirmed in code · Possible, needs verification.
**Effort:** S (under 2 hours) · M (a day) · L (a week) · XL (more).

## Finding IDs

| Prefix | Area | Prefix | Area |
|---|---|---|---|
| `SEC-` | Security | `PERF-` | Performance |
| `PAY-` | Payments and idempotency | `TEST-` | Testing |
| `DATA-` | Database | `OPS-` | DevOps, CI/CD, observability |
| `ARCH-` | Architecture and stack | `DEP-` | Dependencies |
| `QUAL-` | Code quality and debt | `DOC-` | Documentation |
| `CMP-` | Compliance and privacy | `CHG-` | Change or PR review |
| `API-` | API security (OWASP API Top 10) | `THR-` | Threat model (unmitigated threats) |
| `TEN-` | Multi-tenant isolation | `AGT-` | AI agent configuration |
| `A11Y-` | Accessibility (WCAG 2.2 AA) | `AI-` | AI features and agents in the app (prompt injection, tools, output handling) |

IDs are shared across skills, so `SEC-003` means the same thing in every report.

## Client priority

The client report translates severity into priorities a non-technical reader can act on:

| Internal severity | Client priority |
|---|---|
| 🔴 Critical | 🔴 **P0, Blocker** |
| 🔴 High | 🔴 P0 if exploitable or it loses data or money before launch, otherwise 🟠 P1 |
| 🟠 Medium | 🟠 P1 if it affects money, auth, personal data or launch stability, otherwise 🟡 P2 |
| 🟢 Low | 🟢 **P3** |

## findings.json, CSV and SARIF

`findings.json` is the single source of truth. It follows a JSON Schema, and each finding gets a stable **fingerprint** that survives line moves, so re-audits can match findings over time.

```bash
python3 scripts/findings_convert.py docs/audit/2026-12-21
```

This validates the file, applies [accepted risks](/docs/accepted-risks/), and regenerates:

- **`findings.csv`** with `id,title,severity,confidence,area,effort,location,status,client_priority`, ready for Jira, Linear or Sheets;
- **`findings.sarif`** (SARIF 2.1.0) for the [GitHub Security tab](/docs/ci/), with the fix and code in each alert's help;
- **`findings.html`**, one offline page for developers: every finding with filters and search, the current code next to the fixed code, do and don't rules, and how to verify the fix. See the [sample](/samples/findings.html).

Never edit the CSV or SARIF by hand; edit `findings.json` and convert again.

## What a finding explains

Every finding is written so a developer who has never seen the code can fix it:

| Part | In findings.json | What it answers |
|---|---|---|
| What is wrong | `description` | The flaw and the missing control, in plain words |
| How it is triggered | `trigger` | Steps to reach it, with placeholders only |
| Impact | `impact` | What data, money or users are at risk |
| ❌ Current code | `evidence.snippet` / `fix_example.before` | The exact lines from the file (checked by `verify_findings.py`) |
| ✅ Fixed code | `fix_example.after` | The same lines, corrected in the project's own style |
| Why this fix works | `fix_example.why` | One or two sentences |
| Do / Don't | `guidance.do` / `guidance.dont` | Rules so the bug is not written again |
| How to verify | `verify_fix` | A test or request that proves the fix |

See six real examples in the [sample report](/sample-report/#internal).

## Statuses

`open` · `fixed` · `accepted-risk` · `needs-verification` · `wont-fix`. A finding becomes `needs-verification` automatically when its location or evidence can't be found in the code.
