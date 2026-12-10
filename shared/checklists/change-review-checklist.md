# Change / Pull-Request Review Checklist

Review only what the diff touches, plus anything the diff can affect (callers, routes, migrations,
config). Get the diff with `git diff <base>...HEAD`, `git log <base>..HEAD`, or `gh pr diff <n>` (read
only). Never push, comment on the PR, approve or merge unless the user asks.

## CR1. Understand the change

Summary of intent (from PR title/description/commits), files changed, new dependencies, new env vars,
new routes/endpoints, new tables/columns, deleted code.

## CR2. Security (on changed code)

- New/changed routes, server actions, RPCs, webhooks: auth + authorization + ownership checks on the
  server, before side effects.
- Input validation on new fields; mass assignment.
- Injection: SQL/NoSQL/command/path/template; XSS sinks; SSRF on new outbound fetches; open redirects.
- Secrets: hard-coded keys, new client-exposed env vars, secrets in logs.
- New file uploads, new public storage, new CORS/CSP/cookie changes.
- AI features: prompt injection into tools; caller-scoped permissions.

## CR3. Database changes

- Migration safety: locking on large tables (adding NOT NULL without default, index without
  `CONCURRENTLY`), destructive drops/renames, backfill needed, reversible?
- Constraints/indexes/FKs for new columns; naming consistent with existing schema; RLS/policies for new
  tables; types (money, timestamps).
- ORM schema, migration and generated types in sync.

## CR4. Payments & money (if touched)

Idempotency keys, webhook dedupe, conditional status updates, server-side amounts, race conditions —
apply the payments checklist to changed flows.

## CR5. Correctness & quality

Edge cases, error handling, null/undefined paths, concurrency, backwards compatibility of APIs and
stored data, feature flags, dead code left behind, tests added/updated for the change, lint/type-check
pass.

## CR6. Operations

Config/env changes documented; deploy order (migration before code?); rollback plan; logging and
metrics for the new path; performance (N+1, unbounded queries, heavy client imports).

## Output

File `OUTPUT_DIR/change-review-<branch-or-pr>.md` with:
- **Verdict:** ✅ Approve · ⚠️ Approve with changes · ❌ Request changes (blocking).
- Findings table: `ID (CHG-…) | severity | file:line | issue | fix`.
- Blocking items first; then suggestions; then "looks good" notes.
- Deploy notes (migrations, env vars, order).
