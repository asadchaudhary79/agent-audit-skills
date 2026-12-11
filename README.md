# Agent Audit Skills

[![validate](https://github.com/asadchaudhary79/agent-audit-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/asadchaudhary79/agent-audit-skills/actions/workflows/validate.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/asadchaudhary79/agent-audit-skills/badge)](https://scorecard.dev/viewer/?uri=github.com/asadchaudhary79/agent-audit-skills)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-12-8A2BE2)](https://agentskills.io)

**Read-only audit skills for AI coding agents.** Point your agent at any codebase and get
evidence-backed Markdown reports covering security, the database, payments and idempotency,
architecture, code quality, dependencies, DevOps and compliance. You also get an action plan and a
plain-language production-readiness report you can send to a client.

The skills follow the open [Agent Skills](https://agentskills.io) standard (`SKILL.md`), so they work in
**Claude Code, OpenAI Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Goose** and other agents
that support skills. For a plain chat tool, use the single-prompt version in [`prompts/`](prompts/).

> **Safe by design.** Every skill is report-only by default and treats every environment as
> production. Live checks are read-only. Secrets are never printed, only referred to by name. Every
> finding has to cite evidence (`file:line`, config key or command output). See
> [`shared/core-rules.md`](shared/core-rules.md).

---

## Skills

| Skill | Use it when… | Main output |
|---|---|---|
| [`project-audit`](skills/project-audit/SKILL.md) | You take over a project or are preparing for launch and want **everything** | All report files, `00-README.md` scorecard, action plan, client report |
| [`quick-project-scan`](skills/quick-project-scan/SKILL.md) | You just got a repo and need a 20-minute orientation and triage | `01-project-overview.md`, `17-onboarding-guide.md`, red flags |
| [`security-audit`](skills/security-audit/SKILL.md) | You need a full application security review (secrets, auth, authorization, injection, RLS, headers, webhooks, AI…) | `07-api-and-integrations.md`, `08-security-audit.md`, `09-secrets-and-env.md` |
| [`database-audit`](skills/database-audit/SKILL.md) | You need a table-by-table schema review: keys, relations, naming confusion, types, constraints, indexes, migrations | `06-data-and-database.md` with ER diagram, confusion list, migration plan |
| [`payment-idempotency-audit`](skills/payment-idempotency-audit/SKILL.md) | The app takes money and you need to know if users can be **charged twice** or get the product twice | `08b-payments-and-idempotency.md` with ✅/⚠️/❌/❓ per flow |
| [`architecture-review`](skills/architecture-review/SKILL.md) | You want to know how the project is built: stack and versions, architecture, structure, diagrams | `02-tech-stack.md`, `03-architecture.md`, `04-code-structure.md` |
| [`code-quality-audit`](skills/code-quality-audit/SKILL.md) | You want to measure tech debt: hotspots, dead code, performance, tests | `05`, `10`, `11`, `15-tech-debt-register.md` |
| [`dependency-audit`](skills/dependency-audit/SKILL.md) | You need CVEs, outdated/EOL packages, supply-chain and licence risk, plus an upgrade plan | `13-dependencies.md` |
| [`devops-audit`](skills/devops-audit/SKILL.md) | You want CI/CD, Docker/IaC, environments, logging and monitoring reviewed | `12-devops-ci-observability.md` |
| [`compliance-gap-audit`](skills/compliance-gap-audit/SKILL.md) | You build healthcare, fintech or EU products and need a HIPAA/PCI/GDPR/SOC 2 gap analysis | `14-compliance-privacy.md` |
| [`client-readiness-report`](skills/client-readiness-report/SKILL.md) | You need to tell a client what must happen **before production**, with priorities and icons | `18-client-production-readiness-report.md` |
| [`change-review`](skills/change-review/SKILL.md) | You want a branch or PR reviewed before merge or deploy | `change-review-<branch>.md` with a verdict |

All skills write into one folder (`docs/audit/<date>/` by default) and share finding IDs (`SEC-001`,
`DATA-004`, `PAY-002`…) and a `findings.csv`, so you can run them separately or together.

---

## Install

Replace `asadchaudhary79/agent-audit-skills` with your fork if you use one.

### Quick install (one command)

**macOS / Linux / WSL / Git Bash**

```bash
curl -fsSL https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.sh | bash
```

**Windows (PowerShell)**

```powershell
irm https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.ps1 | iex
```

This installs all 12 skills for every agent it finds on your machine (Claude Code, Codex, Cursor,
Gemini CLI, Copilot, OpenCode, Goose), plus the shared `~/.agents/skills` folder. Restart your agent
afterwards. To narrow it down:

```bash
# Only Claude Code and Cursor
curl -fsSL https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.sh | bash -s -- --agent claude --agent cursor

# Only the database skill, into the current project instead of your home folder
curl -fsSL https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.sh | bash -s -- --project --skill database-audit

# Update: run the same command again.  Uninstall:
curl -fsSL https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.sh | bash -s -- --uninstall
```

The installer only copies folders from this repository into your agent's skills directory. You can
[read it](install.sh) before running it.

| Agent | `--agent` | Global folder | Project folder (`--project`) |
|---|---|---|---|
| Claude Code | `claude` | `~/.claude/skills` | `.claude/skills` |
| OpenAI Codex | `codex` | `~/.codex/skills` | `.agents/skills` |
| Cursor | `cursor` | `~/.cursor/skills` | `.cursor/skills` |
| Gemini CLI | `gemini` | `~/.gemini/skills` | `.gemini/skills` |
| GitHub Copilot | `copilot` | `~/.copilot/skills` | `.github/skills` |
| OpenCode | `opencode` | `~/.config/opencode/skills` | `.opencode/skills` |
| Goose | `goose` | `~/.config/goose/skills` | `.goose/skills` |
| Shared | `agents` | `~/.agents/skills` | `.agents/skills` |

Agents change their folders from time to time. If an agent does not pick the skills up, use Option 1
below, which tracks each agent's current path.

### Option 1: `npx skills` (55+ agents: Claude Code, Codex, Cursor, Gemini CLI, Copilot, OpenCode…)

```bash
# See what is in the repo
npx skills add asadchaudhary79/agent-audit-skills --list

# Install every skill into the current project, for the agents you choose
npx skills add asadchaudhary79/agent-audit-skills --skill '*'

# Install globally (all projects) for specific agents
npx skills add asadchaudhary79/agent-audit-skills --skill '*' -g -a claude-code -a codex -a cursor

# Install only what you need
npx skills add asadchaudhary79/agent-audit-skills --skill security-audit --skill database-audit
```

Update later with `npx skills update`. Remove with `npx skills remove <skill>`.

### Option 2: Claude Code plugin marketplace

```text
/plugin marketplace add asadchaudhary79/agent-audit-skills
/plugin install agent-audit-skills@agent-audit-skills
```

Skills then show up namespaced, for example `/agent-audit-skills:security-audit`.

### Option 3: Manual copy

Each folder under `skills/` is self-contained. Copy the ones you want into your agent's skills
directory:

```bash
git clone https://github.com/asadchaudhary79/agent-audit-skills.git
# Claude Code (all projects):
cp -r agent-audit-skills/skills/* ~/.claude/skills/
# Claude Code (this project only):
mkdir -p .claude/skills && cp -r agent-audit-skills/skills/* .claude/skills/
```

For other agents, use their skills folder (many read `.agents/skills/`; check your agent's docs) or
use Option 1, which knows each agent's path.

### Option 4: No skill support (ChatGPT, plain chat, older agents)

Paste [`prompts/PROJECT_AUDIT_PROMPT.md`](prompts/PROJECT_AUDIT_PROMPT.md) into an agent that has
access to the repository. Or point the agent at a skill: *"Read
`skills/database-audit/SKILL.md` and follow it for this repo."*

---

## Usage

Open your agent at the root of the project you want to audit and ask in plain language. The agent
picks the matching skill from its description, or you can name the skill.

```text
Run a full project audit.
Audit the database structure. Tell me where tables are confusing and whether the structure is right.
Can users be charged twice? Check payment idempotency.
Security audit, offline only, don't touch production.
Review this PR against main before I merge.
Write the client production-readiness report. Client is Acme Health, prepared by DevStitch.
Full audit, write the report in Roman Urdu, client report in English, compliance HIPAA.
```

### Options you can say in the request

| Option | Default | Example |
|---|---|---|
| Report language | English | "report in Roman Urdu / Arabic / Spanish" |
| Output folder | `docs/audit/<date>/` | "save to audits/" |
| Fix mode | report-only | "fix critical issues" / "fix everything" (the agent still asks before migrations, upgrades or key rotation) |
| Live checks | read-only | "offline only" |
| Compliance | auto | "HIPAA", "PCI-DSS", "GDPR", "SOC2" |
| Client details | placeholders | "client is X, prepared by Y, client report in German" |

---

## Scenario playbooks

| Scenario | Run in this order |
|---|---|
| **New or inherited project** | `quick-project-scan` → the skills it recommends, or `project-audit` |
| **Before going live** | `project-audit` (or `security-audit` + `database-audit` + `payment-idempotency-audit` + `devops-audit`) → `client-readiness-report` |
| **Payments / fintech / prop-trading checkout** | `payment-idempotency-audit` → `security-audit` → `database-audit` → `compliance-gap-audit` (PCI) |
| **Healthcare product** | `security-audit` → `database-audit` → `compliance-gap-audit` (HIPAA) → `client-readiness-report` |
| **Schema feels messy** | `database-audit` |
| **Every pull request** | `change-review` |
| **Planning a refactor** | `architecture-review` → `code-quality-audit` |
| **Monthly hygiene** | `dependency-audit` + `devops-audit` |

For big repositories, ask for one phase or one skill per session. Every skill keeps
`AUDIT_PROGRESS.md`, so you can resume with *"Read `docs/audit/<date>/AUDIT_PROGRESS.md` and
continue."*

---

## What the reports look like

```text
docs/audit/2026-12-10/
├── 00-README.md                         # verdict, health scorecard, top findings, index
├── 01-project-overview.md
├── 02-tech-stack.md
├── 03-architecture.md                   # Mermaid diagrams
├── 04-code-structure.md
├── 05-code-quality.md
├── 06-data-and-database.md              # ER diagram, per-table matrix, confusion list, migrations
├── 07-api-and-integrations.md
├── 08-security-audit.md                 # route × guard matrix
├── 08b-payments-and-idempotency.md      # payment flow matrix ✅/⚠️/❌/❓
├── 09-secrets-and-env.md                # names only, never values
├── 10-performance.md
├── 11-testing.md
├── 12-devops-ci-observability.md
├── 13-dependencies.md
├── 14-compliance-privacy.md
├── 15-tech-debt-register.md
├── 16-action-plan.md                    # Rotate now · This week · 2–4 weeks · Backlog
├── 17-onboarding-guide.md
├── 18-client-production-readiness-report.md   # 🛑/⚠️/✅ go-live status, 🔴🟠🟡🟢 priorities
├── findings.csv                         # import into Jira / Linear / Sheets
└── AUDIT_PROGRESS.md
```

Severity: 🔴 Critical · 🔴 High · 🟠 Medium · 🟢 Low · ℹ️ Info. Client priorities: 🔴 P0 Blocker ·
🟠 P1 High · 🟡 P2 Medium · 🟢 P3 Low. See [`shared/findings-format.md`](shared/findings-format.md).

---

## Quality: fixtures, evals and benchmarks

Skills are only useful if they find real problems, so this repository measures them.

- **[`fixtures/vulnerable-shop`](fixtures/vulnerable-shop/)** is a small Next.js + Postgres/Supabase +
  Stripe shop with **42 planted bugs** (security, payments/idempotency, database, DevOps, supply
  chain, privacy) and **decoys**: correct code that must *not* be flagged. All keys in it are fake.
- **[`fixtures/expected/vulnerable-shop.json`](fixtures/expected/vulnerable-shop.json)** is the ground
  truth: which skill should find which bug, and the minimum severity.
- **[`scripts/score_fixture.py`](scripts/score_fixture.py)** scores any audit's `findings.csv`:
  recall, decoy false positives, under-rated severities, and a check that no secret value leaked into
  the reports.
- **[`evals/`](evals/)** holds positive and negative (should-not-trigger) evals for every skill, in the
  [Agent Skills eval format](https://agentskills.io/skill-creation/evaluating-skills).
- **[`scripts/run_evals.py`](scripts/run_evals.py)** runs each eval **with and without** the skill in a
  fresh workspace, checks the assertions and writes a benchmark.

```bash
# Score an audit you ran yourself on the fixture
python3 scripts/score_fixture.py --findings path/to/docs/audit/<date>/findings.csv --skill security-audit

# Run evals with Claude Code (uses API credits; run in a container or VM)
python3 scripts/run_evals.py --skill payment-idempotency-audit --mode both

# Any other agent CLI
python3 scripts/run_evals.py --all --skills-dir .agents/skills --agent-cmd 'codex exec {prompt}'
```

See [ROADMAP.md](ROADMAP.md) for what is next.

---

## Repository layout

```text
.
├── skills/                 # 12 installable skills (each one self-contained)
│   └── <skill>/
│       ├── SKILL.md
│       ├── references/     # copied from shared/ by scripts/sync_shared.py
│       ├── assets/         # e.g. read-only DB introspection SQL
│       └── scripts/        # e.g. read-only recon.sh
├── shared/                 # single source of truth for rules, checklists, templates
├── fixtures/               # intentionally vulnerable test app + ground truth
├── evals/                  # evals for every skill (positive + negative)
├── prompts/                # single-prompt version for chat tools
├── install.sh / install.ps1  # one-command installers
├── scripts/
│   ├── sync_shared.py      # copy shared/ files into skills
│   ├── validate.py         # validate skills against the Agent Skills spec
│   ├── validate_evals.py   # validate eval files
│   ├── score_fixture.py    # score an audit against the fixture ground truth
│   └── run_evals.py        # run evals with/without skills and benchmark
└── .claude-plugin/         # Claude Code marketplace + plugin manifest
```

## Contributing

Edit files in `shared/`, never the copies inside `skills/*/references`. Then run:

```bash
python3 scripts/sync_shared.py
python3 scripts/validate.py
python3 scripts/validate_evals.py
python3 scripts/test_scorer.py
```

CI runs all of these on every push. If you change a skill's behaviour, run its evals
(`scripts/run_evals.py`) and include the before/after results in your PR. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Disclaimer

These skills help an AI agent produce an engineering review. They do not replace a professional
penetration test, a legal compliance assessment or human judgement. Use them only on code you own or
are authorized to audit. Always review reports before sharing them, especially the client report.

## License

[MIT](LICENSE) © 2026 Muhammad Asad Mushtaq
