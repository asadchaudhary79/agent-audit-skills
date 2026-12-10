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
   bash -n shared/scripts/recon.sh
   ```
4. Test the skill on a real repository with at least one agent and mention which one in the PR.
5. Update `CHANGELOG.md` and bump versions.

## Reporting problems

Open an issue with the agent you used, the skill, what you expected and what happened. Never paste
secrets or private code into issues.
