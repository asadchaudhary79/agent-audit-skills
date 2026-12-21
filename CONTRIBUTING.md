# Contributing

Thanks for helping improve these audit skills.

## Ground rules

- Skills must stay **safe by default**: report-only, read-only live checks, no secret values in any
  output, evidence for every finding. PRs that weaken `shared/core-rules.md` will not be merged.
- Prefer concrete, checkable items ("UNIQUE constraint on `processed_events.event_id`") over vague
  advice ("handle duplicates properly").
- Keep each `SKILL.md` short and procedural. Put checklists and templates in `shared/`.

## Workflow

1. Edit files in `shared/` (rules, checklists, templates, assets, scripts) or a skill's `SKILL.md`.
2. Adding a skill: create `skills/<name>/SKILL.md` (folder name = `name`), then add it to `MAP` in
   `scripts/sync_shared.py`, the README skills table, and `.claude-plugin/marketplace.json`.
3. Run:
   ```bash
   python3 scripts/sync_shared.py
   python3 scripts/validate.py
   python3 scripts/validate_evals.py
   for t in scripts/test_*.py; do python3 "$t"; done
   bash -n shared/scripts/recon.sh
   ```
4. Run the skill's evals (`python3 scripts/run_evals.py --skill <name> --mode both`) or at least run
   the skill on `fixtures/vulnerable-shop` and score it with `scripts/score_fixture.py`. Put the
   before/after recall in the PR and say which agent you used.
5. New planted bug in the fixture? Add it to `fixtures/expected/vulnerable-shop.json` with its files,
   patterns, minimum severity and the skills that should find it.
6. Update `CHANGELOG.md` and bump versions.

## Adding a Semgrep rule

Add it to `shared/semgrep/agent-audit.yml` with `metadata.area`, `cwe` and `owasp`. It must find a
planted bug in a fixture (add one if needed, with ground truth) and must produce **zero** hits on
`fixtures/clean-shop`. Extend `scripts/test_prescan.py` with the expected hit.

## Reporting problems

Open an issue with the agent you used, the skill, what you expected and what happened. Never paste
secrets or private code into issues.
