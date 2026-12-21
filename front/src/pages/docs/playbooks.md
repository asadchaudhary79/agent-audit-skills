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

## Monthly hygiene

`dependency-audit` and `devops-audit`. Then re-run the earlier audit in [incremental mode](/docs/re-audits/) to see what was fixed and what regressed.
