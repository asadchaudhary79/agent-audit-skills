# Fixtures

Test projects used to measure the skills. **They are not real applications; never deploy or copy
their code.** All keys and passwords in them are fake.

| Fixture | Stack | Purpose | Ground truth |
|---|---|---|---|
| `vulnerable-shop/` | Next.js + Postgres/Supabase + Stripe | 61 planted bugs + 4 decoys (recall), incl. agent config, AI features, accessibility and performance | `expected/vulnerable-shop.json` |
| `clean-shop/` | Same shop, every bug fixed | Precision: no Medium+ findings expected | `expected/clean-shop.json` |
| `express-mongo-api/` | Express 5 + MongoDB/Mongoose | 21 planted bugs + 2 decoys, different stack | `expected/express-mongo-api.json` |
| `python-api/` | FastAPI + SQLAlchemy, Django admin site | 31 planted bugs + 3 decoys, Python | `expected/python-api.json` |

Score any audit with:

```bash
python3 scripts/score_fixture.py --findings <OUTPUT_DIR>/findings.json \
    --expected fixtures/expected/<fixture>.json [--skill <skill>]
```

Rules for changing fixtures: every planted bug must be listed in the expected file (files, patterns,
minimum severity, skills that should find it); every fix in `clean-shop` must keep the code free of
Medium+ issues; `scripts/test_prescan.py` must still pass (Semgrep hits on the buggy fixtures, zero on
`clean-shop`).

**Agent-config plants.** `vulnerable-shop/.claude/settings.json`, `.mcp.json` and
`.cursor/rules/project-setup.mdc` are deliberately unsafe test data for `agent-config-audit`. Every URL
in them uses the reserved `.invalid` domain, so nothing can resolve or download. Still, do not start an
AI agent with auto-approval inside `fixtures/vulnerable-shop` outside a container or VM: the agent
would load those settings. `scripts/run_evals.py` already says to run evals in a container or VM.
