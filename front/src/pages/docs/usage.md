---
layout: ../../layouts/DocsLayout.astro
title: Asking and options
description: Open your agent in the project, say what you need in plain language, and add options in the same sentence.
editPath: src/pages/docs/usage.md
---

## How the agent picks a skill

Every skill has a description that says when to use it. Your agent compares your request with those descriptions and loads the matching skill. You don't need to name it, but you can.

| You say | The agent runs |
|---|---|
| "Run a full project audit." | `project-audit` |
| "I just got this repo, give me an overview." | `quick-project-scan` |
| "Audit the database. Where are the tables confusing?" | `database-audit` |
| "Can users be charged twice?" | `payment-idempotency-audit` |
| "Security audit, offline only." | `security-audit` |
| "Review this PR against main before I merge." | `change-review` |
| "Write the client readiness report." | `client-readiness-report` |

To force a skill: *"Use the **dependency-audit** skill."* In Claude Code you can also type `/security-audit` (or `/agent-audit-skills:security-audit` with the plugin).

## Start in the right place

1. Open a terminal at the **root of the project** you want to audit.
2. Start your agent there, so it can read the code and write `docs/audit/<date>/`.
3. Ask. The agent states the defaults it is using in its first message, then starts.

## Options you can say

Put them in the same sentence as the request. If you leave one out, the default is used.

| Option | Default | Say, for example |
|---|---|---|
| Report language | English | "report in Roman Urdu", "in Arabic" |
| Client report language | English | "client report in German" |
| Output folder | `docs/audit/<date>/` | "save to audits/" |
| Fix mode | report-only | "fix critical issues", "fix everything" |
| Live checks | read-only | "offline only, don't touch production" |
| Compliance | inferred from the domain | "HIPAA", "PCI-DSS", "GDPR", "SOC 2", "none" |
| Client details | placeholders | "client is Acme Health, prepared by DevStitch" |
| Depth | thorough | "quick pass" |

```text
Full audit, report in Roman Urdu, client report in English, compliance HIPAA.
Client is Acme Health, prepared by DevStitch.
```

<div class="callout warn"><b>Fix modes still ask first</b><p>Even with "fix everything", the agent asks before database migrations, dependency upgrades, secret rotation or anything that affects a deploy. It never commits or pushes unless you ask.</p></div>

## Resume a long audit

Every skill keeps `AUDIT_PROGRESS.md` with a checklist of phases.

```text
Read docs/audit/2026-12-21/AUDIT_PROGRESS.md and continue.
```

## Big repositories

- Ask for **one skill or one phase per session**: *"Run only phase 3a (security) of the project audit."*
- If your agent can start sub-agents, ask for **parallel mode**. See [Re-audits and parallel runs](/docs/re-audits/).
- Re-audit only what changed since last time with [incremental mode](/docs/re-audits/).
