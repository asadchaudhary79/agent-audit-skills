---
layout: ../../layouts/DocsLayout.astro
title: Scenario playbooks
description: Which skills to run, and in what order, for the situations that come up most.
editPath: src/pages/docs/playbooks.md
---

All skills write to the same folder and share finding IDs, so running several in a row builds one complete picture.

## New or inherited project

1. `quick-project-scan`: what the project is, how to run it, top risks.
2. The skills it recommends, or `project-audit` for everything.

```text
I just got this repo. Give me an overview, then tell me which audits to run.
```

## Before going live

1. `project-audit`, or the four that matter most for launch: `security-audit`, `database-audit`, `payment-idempotency-audit`, `devops-audit`.
2. `client-readiness-report` to tell the client what must happen before production.

```text
We launch next week. Run a full audit, then write the client readiness report for Acme.
```

## Payments, fintech, prop trading

1. `payment-idempotency-audit`: duplicate charges, double fulfilment, webhook retries, races.
2. `security-audit`: auth around money endpoints, webhook signatures.
3. `database-audit`: unique constraints, money types, transactions.
4. `compliance-gap-audit` with PCI-DSS.

## Healthcare product

1. `security-audit`
2. `database-audit`
3. `compliance-gap-audit` with HIPAA: where PHI flows, encryption, access logs, retention.
4. `client-readiness-report`

## The schema feels messy

`database-audit` alone. It goes table by table and lists confusing names, duplicate tables, missing keys and constraints, and a migration plan.

## Every pull request

`change-review` on the branch. It focuses on what can break production: new routes and inputs, authorization, migrations, payments and deploy order, and ends with a merge verdict.

```text
Review this branch against main before I merge.
```

## Planning a refactor

1. `architecture-review`: stack, boundaries, coupling, diagrams.
2. `code-quality-audit`: hotspots (churn × complexity), dead code, untested flows, tech-debt register.

## SaaS or B2B before enterprise customers

1. `multi-tenant-isolation-audit`: can workspace A ever see workspace B? Tenant-scope matrix and staging tests.
2. `api-security-audit`: BOLA, mass assignment and limits on every operation.
3. `threat-model`: STRIDE across the trust boundaries, ranked risks for the security questionnaire.

```text
Can one customer ever see another customer's data? Check tenant isolation, then the API.
```

## Public or partner API

1. `api-security-audit`: OWASP API Top 10, inventory, shadow and zombie APIs.
2. `threat-model`: who can abuse the API and how.
3. `performance-audit`: pagination, limits and hot queries before traffic arrives.

## Adopting a third-party repo, skill pack or MCP server

1. `agent-config-audit` **before** you open the repo with auto-approval: hooks, permissions, MCP servers, hidden instructions.
2. `dependency-audit`: install scripts and supply chain.

```text
Is this repo safe to open with Claude Code? Review the agent and MCP config.
```

## The app is slow or traffic is coming

1. `performance-audit`: N+1 queries, unbounded results, missing indexes, bundle and rendering.
2. `database-audit` for the schema changes the fixes need.

## Public launch, public sector or EU customers

1. `accessibility-audit`: WCAG 2.2 AA from the code; shared components first.
2. `client-readiness-report`.

## From findings to fixes and a signed scope

1. `remediation-planner`: ordered fix units, each with a failing test first. Say "fix SEC-001" to have it fixed on its own branch.
2. `audit-to-proposal`: a client-facing scope of work with phases and hours.

```text
Plan the fixes from the audit, then write a proposal for Acme at 60 USD per hour.
```

## Monthly hygiene

`dependency-audit` and `devops-audit`. Then re-run the earlier audit in [incremental mode](/docs/re-audits/) to see what was fixed and what regressed.
