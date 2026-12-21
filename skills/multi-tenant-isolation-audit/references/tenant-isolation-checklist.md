# Multi-Tenant Isolation Checklist

Finding prefix: `TEN-`. A **tenant** is the unit whose data must never mix with another's: an
organization, workspace, team, account, clinic, store. In a single-tenant app the user account is the
tenant: apply the same checks with `user_id` as the tenant key and say so in the report.

## T0. Tenancy model (decide first)

- [ ] Model: shared tables with a tenant key (`tenant_id`, `org_id`, `workspace_id`, `account_id`),
      schema per tenant, database per tenant, or hybrid. Find it in migrations/ORM models
      (`recon.json` → `tenant_signal_files`).
- [ ] How the **current tenant** is resolved per request: session claim, JWT claim, subdomain, path
      segment, header (`X-Tenant-Id`), or a value in the body. Anything the client sends directly is
      untrusted until checked against membership.
- [ ] Membership and roles per tenant (`memberships(user_id, tenant_id, role)`); users in several
      tenants; tenant switching.

## T1. Data layer

- [ ] Every tenant-owned table has a NOT NULL tenant key with an index; child tables either carry the
      tenant key or are only reachable through a parent that does.
- [ ] Composite uniqueness includes the tenant (`UNIQUE (tenant_id, slug)`), not a global unique that
      leaks existence across tenants.
- [ ] Foreign keys cannot point across tenants (composite FK `(tenant_id, parent_id)` or checks).
- [ ] Row-level security (Postgres/Supabase) on every tenant table, policies use the tenant from the
      **verified** session (`auth.jwt()`, `current_setting`) — no `using (true)`, no policy that trusts a
      client-set column.
- [ ] ORM: a global scope / query filter / middleware adds the tenant to **every** query; list the
      places that bypass it (raw SQL, `unscoped()`, admin clients, service-role keys).
- [ ] Service-role / admin database clients are only used server-side and every query they run adds
      the tenant filter explicitly.

## T2. Application layer

- [ ] Every read, update and delete by id also filters by tenant (`WHERE id = $1 AND tenant_id = $2`).
- [ ] Creates set the tenant from the session, never from the request body.
- [ ] Search, list, export, report, analytics and admin endpoints are tenant-scoped.
- [ ] Background jobs, queues and cron carry the tenant id in the payload and re-check it; a job for
      tenant A cannot touch tenant B.
- [ ] Webhooks from third parties map to the right tenant via a verified identifier, not a guessable one.

## T3. Cross-tenant side channels

- [ ] **Caches:** cache keys include the tenant (Redis, CDN, Next.js `fetch` cache / `unstable_cache`,
      React Query keys on shared devices). No tenant data in `public` cached responses.
- [ ] **Files/storage:** object paths are prefixed by tenant and access policies enforce it; signed
      URLs are short-lived and scoped.
- [ ] **Search indexes / vector stores / AI context:** filtered by tenant at query time; embeddings of
      tenant A are never retrieved for tenant B.
- [ ] **Logs, analytics, error tracking:** tenant data not exposed in shared dashboards to other tenants.
- [ ] **Sequential ids / counters** that reveal other tenants' volumes.
- [ ] **Rate limits and quotas** per tenant (a noisy tenant cannot starve others).

## T4. Tenant lifecycle

- [ ] Invites: token single-use, bound to email and tenant, expires; accepting cannot join a
      different tenant or escalate role.
- [ ] Removing a member revokes access immediately (sessions, API keys, cached permissions).
- [ ] Tenant deletion/export removes or exports only that tenant's data, including files and backups policy.
- [ ] Support/impersonation features are audited and time-limited.

## T5. Tests

- [ ] There are automated tests that create two tenants and prove A cannot read/write B through each
      main route. If not, add this to the plan (the most valuable test in a multi-tenant app).

## Output requirements

`21-tenant-isolation.md`: tenancy model and how the tenant is resolved, a **tenant-scope matrix**
(`table or route | tenant key | enforced where (query / ORM scope / RLS / none) | evidence`), T1–T5
results, cross-tenant scenarios that work today (with a safe staging test for each), and every `TEN-`
finding in the standard template.
