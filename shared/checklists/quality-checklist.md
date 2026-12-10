# Code Quality, Performance, Testing & Tech Debt Checklist

## Q. Code quality & maintainability

- **Q1** Hotspots: largest files/functions, highest complexity, most-changed files
  (`git log --since=12.months --name-only --format= | sort | uniq -c | sort -rn | head -30`).
  Churn × complexity = refactor candidates. Top 10 table: `file | LOC | complexity (approx) | commits (12 mo) | why it matters`.
- **Q2** Duplication (copy-paste blocks; `jscpd` if available), dead code (unused exports/files/deps —
  `knip`, `ts-prune`, `depcheck`, `vulture`), commented-out code, TODO/FIXME/HACK count with the top
  examples.
- **Q3** Error handling: swallowed errors (empty `catch`), inconsistent error shapes, missing error
  boundaries, unhandled promise rejections, retries without backoff.
- **Q4** Readability: magic numbers, deep nesting, mixed responsibilities, inconsistent async patterns.
- **Q5** Frontend (if any): component size, prop drilling, effect misuse, client bundles pulling server
  code, hydration issues, accessibility basics (labels, alt text, contrast, keyboard), i18n.

## P. Performance

- **P1** Client: bundle size from build output, heavy deps shipped to the client, unoptimised images,
  fonts, third-party scripts.
- **P2** Server: slow work in the request path, missing caching, sequential awaits that could be
  parallel, large JSON payloads, missing pagination, heavy cold-start imports.
- **P3** DB: N+1 queries, missing indexes (cross-reference the database checklist), pooling for
  serverless.
- **P4** Top 5 performance wins ranked by impact/effort. **No load tests against live systems.**

## X. Testing & QA

- **X1** Test types present (unit/integration/e2e/contract/visual), frameworks, locations.
- **X2** Offline run results: count, pass/fail, runtime; coverage if measurable offline.
- **X3** Critical flows with **no** tests: auth, permissions, payments, data deletion, webhooks.
- **X4** Test quality: meaningful assertions? heavy mocking hiding bugs? flaky patterns (sleeps, real
  time, network)? tests run in CI and block merges?

## DOC. Documentation

README accuracy; API docs (OpenAPI?); ADRs; runbooks; `.env.example` completeness vs env vars read in
code; what a new developer would get stuck on.

## Tech debt register (required)

Every non-security debt item: `ID | area | description | impact | effort | suggested fix`, sorted by
impact ÷ effort. Include `DATA-`/`ARCH-` items that are debt rather than defects.
