---
layout: ../../layouts/DocsLayout.astro
title: Quality, fixtures and evals
description: Skills are only useful if they find real problems, so the repository measures them against apps with known bugs.
editPath: src/pages/docs/quality.md
---

## Fixture apps

| Fixture | Stack | Measures |
|---|---|---|
| `vulnerable-shop` | Next.js, Postgres/Supabase, Stripe | Recall on **61 planted bugs** (security, payments, database, DevOps, agent config, AI features, accessibility, performance), plus 4 decoys that must not be flagged |
| `express-mongo-api` | Express 5, MongoDB | Recall on **21 planted bugs** on a second stack, plus 2 decoys |
| `python-api` | FastAPI, SQLAlchemy, Django admin | Recall on **31 planted bugs** in Python, plus 3 decoys |
| `clean-shop` | The fixed twin of vulnerable-shop, latest versions | Precision: **no Medium or higher findings** expected |

Ground truth lives in `fixtures/expected/`. Every key in the fixtures is fake.

## Tools-only baseline

Semgrep rules and gitleaks alone, with no agent reasoning, as run by `scripts/test_pipeline.py` in CI:

| Fixture | Bugs found | False positives |
|---|---|---|
| vulnerable-shop | 18 of 61 | 0 |
| express-mongo-api | 12 of 21 | 0 |
| python-api | 26 of 31 | 0 |
| clean-shop | — | 0 |

By area in vulnerable-shop, the scanners alone find:

| Area | Bugs found |
|---|---|
| Security | 8 of 12 |
| Payments | 4 of 8 |
| **Database** | **0 of 11** |
| Other (DevOps, dependencies, agent config, AI, accessibility, performance, compliance, tests) | 6 of 30 |

The python-api rules were written together with that fixture, so its tools-only number is high by design; on three real Python projects (full-stack-fastapi-template, djangoproject.com, NetBox) the new Python rules flagged 2 candidates in total (a `shell=True` command and a `@csrf_exempt` GraphQL view), both worth a look.

The rest (IDOR, double spend, race conditions, schema design, compliance) needs the agent's review. A skill run with an agent must beat this baseline.

## Score an audit

```bash
python3 scripts/score_fixture.py \
  --findings path/to/docs/audit/<date>/findings.json \
  --expected fixtures/expected/vulnerable-shop.json --skill security-audit
```

It reports recall, decoy and clean-fixture false positives, under-rated severities and any leaked secret values.

## Evals

`evals/` holds positive, negative (should not trigger) and clean-fixture evals for every skill, in the Agent Skills eval format. `scripts/run_evals.py` runs each one **with and without** the skill in a fresh workspace and writes a benchmark.

```bash
# Claude Code (uses API credits; run in a container or VM)
python3 scripts/run_evals.py --skill payment-idempotency-audit --mode both

# Any other agent CLI
python3 scripts/run_evals.py --all --skills-dir .agents/skills --agent-cmd 'codex exec {prompt}'
```

## What CI checks on every change

- shared files are in sync with every skill;
- every skill follows the Agent Skills spec;
- eval files are well-formed;
- self-tests for the scorer, converter, verifier, recon, prescan, diff and merge;
- every Semgrep rule hits its planted bug and stays silent on `clean-shop`;
- the full helper pipeline runs on all three fixtures with no false positives and no secret values in reports.
