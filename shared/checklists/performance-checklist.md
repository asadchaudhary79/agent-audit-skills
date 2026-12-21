# Performance Checklist (backend, database, frontend, infrastructure)

Finding prefix: `PERF-`. Measure before you claim: prefer the project's own build output, bundle
analyzer, `EXPLAIN` on a local/dev database, or test timings. Never load-test production. Static
evidence (an unbounded query in code) is enough for a finding; say "estimated" for impact numbers you
did not measure.

## PF0. Context

- [ ] Critical user journeys and their hot endpoints/pages (checkout, search, dashboard, feed, API
      used by mobile). Expected data size per table (from seeds, docs, or ask).
- [ ] Performance budgets if any (SLOs, Core Web Vitals targets). If none, state the defaults you use:
      API p95 < 300 ms, LCP < 2.5 s, INP < 200 ms, CLS < 0.1, JS on first load < 200 KB gzip.

## PF1. Database access

- [ ] **N+1 queries:** queries inside loops / `map(async …)` / per-row ORM lazy loads; GraphQL
      resolvers without DataLoader.
- [ ] **Unbounded result sets:** list/search/export/admin queries without `LIMIT` or pagination;
      `SELECT *` on wide tables.
- [ ] **Missing indexes:** filter/sort/join columns and foreign keys without indexes; leading-wildcard
      `LIKE '%x%'` / `ILIKE` without trigram/full-text index; functions on indexed columns.
- [ ] Offset pagination on large tables (prefer keyset); `COUNT(*)` on every request.
- [ ] Transactions held open across network calls; long locks; missing connection pooling (serverless
      without a pooler); pool size vs. instance count.
- [ ] Introspection (optional, read-only, user runs it): `assets/introspection-*` for index usage and
      table sizes.

## PF2. Backend and APIs

- [ ] Sequential awaits that could run in parallel (`await a; await b;` independent).
- [ ] Blocking work on the request path: image/PDF processing, email sending, large JSON parsing,
      sync crypto, CPU loops — move to a queue/worker.
- [ ] Missing caching for expensive, rarely changing data (with correct invalidation and tenant-aware
      keys); cache stampede protection.
- [ ] Outbound calls without timeouts; retries without backoff; chatty calls that could be batched.
- [ ] Payload size: large responses without compression or field selection.
- [ ] Memory: unbounded in-process caches, loading whole files/tables into memory, leaks in
      long-running workers.

## PF3. Frontend

- [ ] Bundle: largest dependencies, duplicate libraries (two date/chart libs), whole-library imports
      (`lodash`, icon packs), code that should be server-only shipped to the client, missing
      dynamic imports for heavy routes/components.
- [ ] Rendering: data waterfalls (sequential client fetches), missing `Suspense`/streaming,
      client components that could be server components, heavy work in render, missing memoization on
      large lists, no virtualization for long lists.
- [ ] Images and fonts: unoptimized images (no `next/image`/sizes/lazy loading), no width/height
      (CLS), render-blocking web fonts without `font-display`.
- [ ] Third-party scripts loaded synchronously in `<head>`.

## PF4. Infrastructure and delivery

- [ ] CDN/static caching headers; ISR/SSG where data allows; edge vs. region placement near the database.
- [ ] Cold starts (large serverless bundles), instance sizing, autoscaling limits.
- [ ] Background jobs: concurrency limits, batch sizes, dead-letter queues.

## PF5. Observability of performance

- [ ] Request timing / tracing exists for hot paths (APM, OpenTelemetry, platform analytics);
      slow-query logging on the database; Web Vitals reporting.

## Output requirements

`10-performance.md` (full version; `code-quality-audit` may already have written a short one —
merge by finding ID): hot-path table (`journey | endpoint/page | main cost | evidence`), PF1–PF5
results, **Top 5 wins** sorted by impact ÷ effort with the expected gain stated as measured or
estimated, and every `PERF-` finding in the standard template.
