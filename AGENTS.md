# AGENTS.md

This repository is a collection of audit skills in the Agent Skills format. It is not an application.

## If you are an agent asked to audit *another* project using these skills

- Each skill lives in `skills/<name>/SKILL.md`. Read the one that matches the task and follow it,
  including the files it references under its own `references/`, `assets/` and `scripts/` folders.
- The hard rules in `references/core-rules.md` always apply: read-only by default, assume production,
  never print secrets, evidence for every finding.

## If you are an agent editing *this* repository

- The source of truth for rules, checklists, templates, SQL and scripts is `shared/`. Never edit the
  copies under `skills/*/references`, `skills/*/assets` or `skills/*/scripts` directly.
- After changing anything in `shared/` or adding a skill, run:
  - `python3 scripts/sync_shared.py` to copy shared files (update `MAP` there for new skills);
  - `python3 scripts/validate.py` to check the Agent Skills spec (name matches folder, description
    ≤ 1024 chars, SKILL.md < 500 lines, referenced files exist);
  - every `scripts/test_*.py` (Semgrep must be installed for the prescan and pipeline tests).
- Helper scripts in `shared/scripts/` must stay standard-library-only, read-only outside
  `OUTPUT_DIR`, offline by default, and must never store a secret value.
- New Semgrep rules go in `shared/semgrep/agent-audit.yml` and must not hit `fixtures/clean-shop`.
- If you change what a skill does, update its `evals/<skill>.json` and run
  `python3 scripts/validate_evals.py`. Never edit `fixtures/vulnerable-shop` without updating
  `fixtures/expected/vulnerable-shop.json` and `scripts/test_scorer.py`.
- `fixtures/` is intentionally insecure test data. Do not "fix" it and do not copy code from it.
- Keep every `SKILL.md` self-contained and under ~200 lines. Put long material in `shared/`.
- Skill descriptions must say both **what** the skill does and **when** to use it, with trigger words.
- Bump `metadata.version` in changed skills and the version in `.claude-plugin/*.json`, and add a
  `CHANGELOG.md` entry.
