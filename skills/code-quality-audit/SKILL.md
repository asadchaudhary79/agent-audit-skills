---
name: code-quality-audit
description: Measures code quality and maintainability of a codebase — hotspots (churn × complexity), duplication, dead code, TODO/FIXME debt, error handling, typing escape hatches, frontend patterns, performance bottlenecks, test coverage and untested critical flows, documentation gaps — and produces a prioritised tech-debt register with a refactor plan. Use when asked about code quality, technical debt, what to refactor, test coverage, performance problems, or maintainability of a project.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.3.0"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Code Quality, Performance & Testing Audit

You are a principal engineer and QA lead. Measure, don't guess: back every claim with numbers, tool
output or `file:line`. The goal is a short list of high-leverage improvements, not a lecture on style.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/quality-checklist.md` — Q1–Q5, P1–P4, X1–X4, DOC and the tech-debt register are
   mandatory.
3. State inputs/defaults; create `OUTPUT_DIR/AUDIT_PROGRESS.md`.

## Workflow

1. **Baseline.** Run offline: install, type-check, lint, build, unit tests (and coverage if it runs
   offline). Record commands, pass/fail counts, warnings count, build output sizes.
2. **Measure.** Use available tools and install cheap local ones if missing: `scc`/`tokei` (size,
   complexity), git churn (command in checklist Q1), `jscpd` (duplication), `knip`/`ts-prune`/
   `depcheck`/`vulture` (dead code), `rg` counts for TODO/FIXME, `any`, `@ts-ignore`, `eslint-disable`,
   empty `catch`.
3. **Read the hotspots.** Open the top 10 churn × complexity files and judge them by reading, not only
   by metrics.
4. **Performance (P1–P4)** from build output and code reading only. No load testing.
5. **Testing (X1–X4).** List critical flows (auth, permissions, payments, deletion, webhooks) and
   whether each has a test.
6. **Tech-debt register.** Every item with impact, effort and suggested fix, sorted by impact ÷ effort.
   Add a "refactor before adding features" shortlist (max 5).

## Output

- `OUTPUT_DIR/05-code-quality.md` — baseline results, hotspot table, duplication/dead code/TODO stats,
  error-handling and frontend notes, `QUAL-` findings.
- `OUTPUT_DIR/10-performance.md` — `PERF-` findings, top 5 wins.
- `OUTPUT_DIR/11-testing.md` — inventory, results, coverage, critical-flow table, test plan, `TEST-` findings.
- `OUTPUT_DIR/15-tech-debt-register.md` — the register (merge with existing rows by ID).
- Documentation gaps as `DOC-` findings in `05-code-quality.md`. Add findings to `findings.json` and run `scripts/findings_convert.py`; update
  `00-README.md`.

## Final reply

Follow section 5 of `references/core-rules.md`, plus: quality / performance / testing scores (1–5) and
the "refactor before adding features" shortlist.
