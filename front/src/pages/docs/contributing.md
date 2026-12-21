---
layout: ../../layouts/DocsLayout.astro
title: Contributing guide
description: Agent Audit Skills is open source under MIT. Here is how to report a problem, improve a skill, add a rule or a stack pack, and open a pull request.
editPath: src/pages/docs/contributing.md
---

Contributions of every size are welcome: a sharper checklist item, a new Semgrep rule, a stack pack for your framework, a planted bug in a test app, a fix to these docs, or an issue about something that went wrong in your project.

## Ground rules

- **Safe by default.** Skills stay report-only, live checks stay read-only, no output ever contains a secret value, and every finding has evidence. Pull requests that weaken `shared/core-rules.md` won't be merged.
- **Concrete over vague.** "UNIQUE constraint on `processed_events.event_id`" beats "handle duplicates properly".
- **Short skills.** Keep each `SKILL.md` procedural. Checklists and templates live in `shared/`.

## Set up

```bash
git clone https://github.com/<you>/agent-audit-skills.git
cd agent-audit-skills
python3 scripts/validate.py
```

The checks need only Python 3.9+. Install Semgrep (`pip install semgrep`) to run the rule tests.

## How the repository works

`shared/` is the single source of truth for rules, checklists, packs, templates, schemas, scripts and Semgrep rules. `scripts/sync_shared.py` copies what each skill needs into `skills/<name>/references/`, `assets/` and `scripts/`, so every skill folder is self-contained.

<div class="callout warn"><b>Edit shared/, not the copies</b><p>Files under <code>skills/*/references</code>, <code>assets</code> and <code>scripts</code> are generated. Change the file in <code>shared/</code>, then run <code>python3 scripts/sync_shared.py</code>.</p></div>

## Before you open a pull request

```bash
python3 scripts/sync_shared.py
python3 scripts/validate.py
python3 scripts/validate_evals.py
for t in scripts/test_*.py; do python3 "$t"; done
```

CI runs the same checks, plus an end-to-end run of the helpers on all three fixture apps.

## Report a problem

[Open an issue](https://github.com/asadchaudhary79/agent-audit-skills/issues/new) with the agent you used, the skill, what you expected and what happened. Never paste secrets or private code. Security problems in the skills themselves go through the [private advisory form](https://github.com/asadchaudhary79/agent-audit-skills/security/advisories/new).

## Add a Semgrep rule

1. Add the rule to `shared/semgrep/agent-audit.yml` with `metadata.area`, `cwe` and `owasp`.
2. It must find a planted bug in a fixture. Add one if needed, with ground truth in `fixtures/expected/`.
3. It must produce **zero** hits on `fixtures/clean-shop`.
4. Add the expected hit to `scripts/test_prescan.py`.

## Write a stack pack

1. Create `shared/packs/<stack>.md`: each item names the check, why it matters and where to look.
2. Add the stack's detection to `STACKS` in `shared/scripts/recon.py`.
3. List it in `shared/packs/README.md` and add it to the `PACKS` list in `scripts/sync_shared.py`.

## Plant a bug in a fixture

Add the bug to `fixtures/vulnerable-shop` (or `express-mongo-api`) and describe it in `fixtures/expected/<fixture>.json`: its files, patterns, minimum severity and the skills that should find it. Fixtures use **fake keys only**.

## Improve or add a skill

1. Edit `skills/<name>/SKILL.md`, or create a new folder whose name matches the `name` in its frontmatter.
2. For a new skill: add it to `MAP` in `scripts/sync_shared.py`, the README skills table and `.claude-plugin/marketplace.json`, and add evals in `evals/<name>.json`.
3. Run the skill on a fixture and score it with `scripts/score_fixture.py`. Put the before and after recall in the PR, and say which agent you used.
4. Update `CHANGELOG.md`.

## Pull request flow

1. Fork the repository and create a branch.
2. Make one focused change per commit.
3. Run the checks above.
4. Open a pull request that explains what changed and why, with fixture results if a skill changed.

The site and these docs live in `front/` (Astro). Every page has an "Edit this page on GitHub" link at the bottom.
