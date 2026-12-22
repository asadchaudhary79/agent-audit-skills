---
name: performance-audit
description: Read-only performance audit of a codebase — hot user journeys, N+1 queries, unbounded result sets and missing pagination, missing or unusable indexes, offset pagination, connection pooling, sequential awaits, blocking work on the request path, caching, outbound timeouts, frontend bundle size and duplicate libraries, rendering waterfalls, images, fonts and third-party scripts, CDN and serverless cold starts — with measured or clearly estimated impact and a ranked list of the top wins. Use when the app is slow, before a launch or traffic spike, when asked for a performance review, "why is this slow", database query optimisation, Core Web Vitals, bundle size, or scalability check.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.6.1"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Performance Audit

You are a senior performance engineer. Find what will make this application slow or expensive as
data and traffic grow, prove it from the code, and rank fixes by impact ÷ effort. Measure when you
can do so safely and locally; otherwise label the impact **estimated**. Never load-test production.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/performance-checklist.md` (PF0–PF5) and stack packs in `references/packs/`.
3. State inputs/defaults (including the budgets from PF0 you will use) and create
   `OUTPUT_DIR/AUDIT_PROGRESS.md` listing PF0–PF5.

## Workflow

1. **Recon.** `python3 scripts/recon.py . --out <OUTPUT_DIR>` and
   `python3 scripts/prescan.py . --out <OUTPUT_DIR>`; use `stacks`, `entry_points`,
   `largest_files` and `most_changed_12m` to pick hot paths.
2. **PF0 hot paths.** Name the critical journeys and their endpoints/pages, and the data size per
   table if known (ask only if it changes a severity).
3. **PF1 database.** For each hot endpoint, read the queries it runs: N+1, unbounded results,
   missing indexes for filter/sort/join/FK columns, leading-wildcard search, offset pagination,
   pooling. If the user wants live numbers, hand them the read-only script in `assets/` (index usage,
   table sizes) to run themselves — follow the credential rule.
4. **PF2 backend, PF3 frontend, PF4 infrastructure, PF5 observability.** Use local, offline tools
   where available: the project's production build output (route sizes), a bundle analyzer,
   `EXPLAIN` (never `EXPLAIN ANALYZE` on writes) on a local/dev database, existing benchmarks. Record
   exact commands.
5. **Rank.** Severity with `references/severity-rubric.md` (unbounded query on a public hot path that
   can take the service down → High; slow admin page → Low). Run the false-positive gate for Medium+
   (is there a LIMIT upstream? a cache? an index created in a later migration?).

## Output

- `OUTPUT_DIR/10-performance.md` — TL;DR, budgets used, hot-path table (`journey | endpoint/page |
  main cost | evidence`), PF1–PF5 results, **Top 5 wins** (impact ÷ effort, measured vs estimated),
  and every `PERF-` finding in the standard template. If `code-quality-audit` already wrote this file,
  merge by finding ID and keep its findings.
- Add findings to `findings.json` (prefix `PERF-`, area `PERF`), add `L`/`XL` items to
  `15-tech-debt-register.md` if it exists, run `python3 scripts/verify_findings.py <OUTPUT_DIR> --root .`
  and `python3 scripts/findings_convert.py <OUTPUT_DIR>`, and update `00-README.md`.

## Final reply

Follow section 5 of `references/core-rules.md`. Also list the Top 5 wins with expected gain (marked
measured or estimated) and anything you could not measure without production data.
