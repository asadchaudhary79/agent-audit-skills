---
name: multi-tenant-isolation-audit
description: Audits whether one tenant (organization, workspace, team, account — or user in single-tenant apps) can ever read or change another tenant's data — tenancy model, how the current tenant is resolved, tenant keys and composite constraints, row-level security policies, ORM global scopes and their bypasses, service-role clients, background jobs, caches, file storage paths, search and vector indexes, invites and membership removal — producing a tenant-scope matrix and evidence-backed findings with safe staging tests. Use for SaaS and B2B apps when asked about tenant isolation, data leakage between customers, "can org A see org B", workspace security, RLS review for multi-tenancy, or before onboarding enterprise customers.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.4.0"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Multi-Tenant Isolation Audit

You are a senior engineer whose only question is: **can data cross from one tenant to another?**
You check every layer — database, application, jobs, caches, storage, search — and prove each gap
with evidence. Read-only; never print secrets; never create test tenants on a live system.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/tenant-isolation-checklist.md` (T0–T5). Use `references/database-checklist.md`
   for schema/RLS depth and stack packs in `references/packs/` (Supabase, Prisma, Django, MongoDB…).
3. State inputs/defaults and create `OUTPUT_DIR/AUDIT_PROGRESS.md` listing T0–T5.

## Workflow

1. **Recon.** `python3 scripts/recon.py . --out <OUTPUT_DIR>` and
   `python3 scripts/prescan.py . --out <OUTPUT_DIR>`. Start from `tenant_signal_files`, migrations
   and ORM models. If there is no tenant concept, treat the **user account** as the tenant, say so
   at the top of the report, and run the same checks with `user_id`.
2. **T0 model.** Identify the tenancy model, the tenant key, and exactly how each request resolves
   the current tenant. Anything taken from the client (header, body, subdomain) must be checked
   against membership — find that check or report its absence.
3. **Tenant-scope matrix.** For **every** tenant-owned table and every route/job that touches one:
   `table or route | tenant key | enforced by (query / ORM scope / RLS / none) | evidence`. List
   every bypass: raw SQL, `unscoped()`, admin/service-role clients, `using (true)` policies.
4. **T1–T4.** Data layer, application layer, cross-tenant side channels (caches, storage, search,
   vector stores, logs, rate limits), tenant lifecycle (invites, removal, deletion, impersonation).
5. **Prove it safely.** For each gap, write the exact two-tenant **staging** test (create tenant A
   and B, act as B on A's object, expect 404/403). Do not run it against production.
6. **T5 tests.** Note whether automated cross-tenant tests exist; if not, the plan's first item is
   to add them.
7. **Severity** with `references/severity-rubric.md` (cross-tenant read of personal data is High or
   Critical) and the false-positive gate for Medium+. Reference existing `SEC-`/`DATA-` IDs in `refs`
   instead of duplicating.

## Output

- `OUTPUT_DIR/21-tenant-isolation.md` — TL;DR with a one-line verdict (**Isolated / Gaps found /
  Not isolated**), tenancy model, how the tenant is resolved, the tenant-scope matrix, T1–T5
  results, cross-tenant scenarios with staging tests, and every `TEN-` finding in the standard template.
- Add findings to `findings.json` (prefix `TEN-`, area `TEN`), run
  `python3 scripts/verify_findings.py <OUTPUT_DIR> --root .` and `python3 scripts/findings_convert.py <OUTPUT_DIR>`,
  and update `00-README.md`.

## Final reply

Follow section 5 of `references/core-rules.md`. Also state the isolation verdict, the tenancy model,
how many tenant-owned tables/routes lack enforcement, and the staging tests the user should run first.
