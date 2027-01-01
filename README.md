# Agent Audit Skills

[![validate](https://github.com/asadchaudhary79/agent-audit-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/asadchaudhary79/agent-audit-skills/actions/workflows/validate.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/asadchaudhary79/agent-audit-skills/badge)](https://scorecard.dev/viewer/?uri=github.com/asadchaudhary79/agent-audit-skills)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-21-8A2BE2)](https://agentskills.io)
[![Semgrep rules](https://img.shields.io/badge/Semgrep%20rules-58-0F766E)](shared/semgrep/agent-audit.yml)

<p align="center">
  <a href="https://agent-audit-skills.vercel.app">
    <img src=".github/readme/hero.webp" alt="Agent Audit Skills website: Audit any codebase with your AI, with a demo of a payment idempotency audit" width="100%">
  </a>
</p>

**Read-only audit skills for AI coding agents.** Point your agent at any codebase and get
evidence-backed Markdown reports covering security, APIs, the database, payments and idempotency,
tenant isolation, threat models, architecture, code quality, performance, accessibility, dependencies,
DevOps, AI agent configuration and compliance. You also get an action plan, a fix plan, a client
proposal and a plain-language production-readiness report you can send to a client.

The skills follow the open [Agent Skills](https://agentskills.io) standard (`SKILL.md`), so they work in
**Claude Code, OpenAI Codex, Cursor, Gemini CLI, GitHub Copilot, OpenCode, Goose** and other agents
that support skills. For a plain chat tool, use the single-prompt version in [`prompts/`](prompts/).

> **Why an agent and not just scanners?** In our test shop, scanners alone find **0 of the 11 planted
> database bugs**, such as money stored as floats, missing unique constraints and a row-level security
> policy that lets everyone in. Those take reading the schema and the code together. See the
> [full baseline](#tools-only-baseline).

> **Safe by design.** Every skill is report-only by default and treats every environment as
> production. Live checks are read-only. Secrets are never printed, only referred to by name. Every
> finding has to cite evidence (`file:line`, config key or command output). See
> [`shared/core-rules.md`](shared/core-rules.md).

---

**Website:** https://agent-audit-skills.vercel.app · step-by-step install and usage guide.

## Demo video

<p align="center">
  <a href="https://agent-audit-skills.vercel.app/demo/agent-audit-skills-demo.mp4">
    <img src=".github/readme/demo-poster.webp" alt="Watch the 3:35 demo: three skills run on OWASP NodeGoat" width="100%">
  </a>
</p>

Three skills run one by one on [OWASP NodeGoat](https://github.com/OWASP/NodeGoat), an app made vulnerable
on purpose for training: `quick-project-scan`, `security-audit` and `dependency-audit`. Every terminal
line, finding and report in the video comes from that run (26 findings, 25 verified against the code).
[Watch it](https://agent-audit-skills.vercel.app/demo/agent-audit-skills-demo.mp4) or
[download the MP4](front/public/demo/agent-audit-skills-demo.mp4).

## See it in action

<table>
  <tr>
    <td width="50%"><a href="https://agent-audit-skills.vercel.app/#how"><img src=".github/readme/how.webp" alt="How it works: from a repo to verified findings, in six steps"></a></td>
    <td width="50%"><a href="https://agent-audit-skills.vercel.app/#skills"><img src=".github/readme/skills.webp" alt="Twenty-one skills that write to one report folder"></a></td>
  </tr>
  <tr>
    <td align="center"><b>From a repo to verified findings.</b> Scanners go first, the agent reasons where tools are blind, and every finding is checked against the real code.</td>
    <td align="center"><b>21 skills, one report folder.</b> Your agent picks the right skill from what you ask, or you name one.</td>
  </tr>
  <tr>
    <td width="50%"><a href="https://agent-audit-skills.vercel.app/samples/findings.html"><img src=".github/readme/findings.webp" alt="findings.html developer report showing current code next to fixed code"></a></td>
    <td width="50%"><a href="https://agent-audit-skills.vercel.app/sample-report/"><img src=".github/readme/report.webp" alt="Client production readiness report with a go-live verdict"></a></td>
  </tr>
  <tr>
    <td align="center"><b>A developer report that shows the fix.</b> Each finding has the current code, the fixed code, do and don't rules and how to verify the fix.</td>
    <td align="center"><b>A report a client can read.</b> A plain-language go-live verdict with P0 to P3 priorities, exportable to PDF.</td>
  </tr>
  <tr>
    <td width="50%"><a href="https://agent-audit-skills.vercel.app/#stack"><img src=".github/readme/stack.webp" alt="Integrations: works with Claude Code, Codex, Cursor and other agents and outputs Markdown, JSON, CSV, SARIF and a CI gate"></a></td>
    <td width="50%"><a href="https://agent-audit-skills.vercel.app/#why"><img src=".github/readme/why.webp" alt="Why not just ask review my code: a plain prompt compared with a skill"></a></td>
  </tr>
  <tr>
    <td align="center"><b>Fits the stack you already run.</b> Seven agents in, and Markdown, JSON, CSV, SARIF and a CI gate out.</td>
    <td align="center"><b>Why not just ask "review my code"?</b> A skill gives the agent a method and asks for proof.</td>
  </tr>
</table>

<p align="center"><a href="https://agent-audit-skills.vercel.app"><b>Open the website →</b></a> · <a href="https://agent-audit-skills.vercel.app/sample-report/">Sample report</a> · <a href="https://agent-audit-skills.vercel.app/docs/">Docs</a></p>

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
| [`api-security-audit`](skills/api-security-audit/SKILL.md) | You expose an API (REST, GraphQL, RPC) and want the **OWASP API Top 10** checked operation by operation | `20-api-security.md` with an operation inventory |
| [`threat-model`](skills/threat-model/SKILL.md) | You need a **STRIDE** threat model with a data-flow diagram and trust boundaries, backed by code evidence | `19-threat-model.md` with Mermaid DFD and top risks |
| [`multi-tenant-isolation-audit`](skills/multi-tenant-isolation-audit/SKILL.md) | You run a SaaS and need to know if **one customer can see another's data** | `21-tenant-isolation.md` with a tenant-scope matrix |
| [`agent-config-audit`](skills/agent-config-audit/SKILL.md) | You want to know if a repo is **safe to open with an AI agent**: permissions, hooks, MCP servers, hidden instructions | `22-agent-config.md` with a capability matrix |
| [`ai-agent-security-audit`](skills/ai-agent-security-audit/SKILL.md) | Your app ships a **chatbot, copilot or tool-calling agent**: prompt injection, tools that act without confirmation, output handling, RAG and memory scoping (OWASP LLM + Agentic Top 10) | `26-ai-security.md` with a tool risk matrix and a ship verdict |
| [`performance-audit`](skills/performance-audit/SKILL.md) | The app is slow or about to scale: N+1 queries, unbounded results, indexes, bundle size | `10-performance.md` with the top 5 wins |
| [`accessibility-audit`](skills/accessibility-audit/SKILL.md) | You need a **WCAG 2.2 AA** review of the UI from the code | `23-accessibility.md` with a WCAG summary table |
| [`remediation-planner`](skills/remediation-planner/SKILL.md) | You have findings and need an ordered **fix plan** — or want them fixed one branch at a time, test first | `24-remediation-plan.md` (+ fix branches on request) |
| [`audit-to-proposal`](skills/audit-to-proposal/SKILL.md) | You need a client **proposal / SOW** with phases, hours and acceptance criteria from the findings | `25-proposal.md` |

All skills write into one folder (`docs/audit/<date>/` by default) and share finding IDs (`SEC-001`,
`DATA-004`, `PAY-002`, `API-003`, `TEN-001`…) and a `findings.csv`, so you can run them separately or together.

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

This installs all 21 skills for every agent it finds on your machine (Claude Code, Codex, Cursor,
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
Can one customer see another customer's data? Check tenant isolation.
Is this repo safe to open with Claude Code? Review the agent and MCP config.
Plan the fixes from docs/audit/2026-12-21/, then fix SEC-001 on its own branch.
Turn the audit into a proposal for Acme at 60 USD per hour.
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
| **SaaS / B2B before enterprise customers** | `multi-tenant-isolation-audit` → `api-security-audit` → `threat-model` |
| **Public or partner API** | `api-security-audit` → `threat-model` → `performance-audit` |
| **Adopting a third-party repo, skill pack or MCP server** | `agent-config-audit` → `dependency-audit` |
| **Launching an AI assistant or agent feature** | `ai-agent-security-audit` → `threat-model` → `api-security-audit` |
| **Slow app / traffic spike coming** | `performance-audit` → `database-audit` |
| **Public launch, public sector or EU (EAA)** | `accessibility-audit` → `client-readiness-report` |
| **After any audit: from findings to fixes and a signed scope** | `remediation-planner` → `audit-to-proposal` |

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
├── 19-threat-model.md                   # STRIDE table, data-flow diagram, trust boundaries
├── 20-api-security.md                   # OWASP API Top 10, operation inventory
├── 21-tenant-isolation.md               # tenant-scope matrix, cross-tenant scenarios
├── 22-agent-config.md                   # agent permissions, hooks, MCP servers
├── 23-accessibility.md                  # WCAG 2.2 AA summary
├── 24-remediation-plan.md               # ordered fix units, test first
├── 25-proposal.md                       # client scope of work with hours
├── 26-ai-security.md                    # AI features: tool risk matrix, ship verdict
├── findings.csv                         # import into Jira / Linear / Sheets
├── findings.html                        # developer report: current vs fixed code, how to verify
└── AUDIT_PROGRESS.md
```

Severity: 🔴 Critical · 🔴 High · 🟠 Medium · 🟢 Low · ℹ️ Info. Client priorities: 🔴 P0 Blocker ·
🟠 P1 High · 🟡 P2 Medium · 🟢 P3 Low. See [`shared/findings-format.md`](shared/findings-format.md).

---

## How a skill run works

Every skill follows the same accuracy pipeline. The helper scripts ship inside each skill folder and
use only the Python standard library (plus the scanners you already have installed).

```text
recon.py ──► prescan.py ──► agent review ──► false-positive gate ──► verify_findings.py ──► findings_convert.py
 (cached)    (tools first)   (logic bugs)     (refute Medium+)        (file:line + snippet)    (CSV + SARIF)
```

| Step | What it does |
|---|---|
| `recon.py` | Maps the repo once (stacks, entry points, env key names, payment files, churn) and caches `recon.json`, so later skills do not re-scan. Detects Next.js, Supabase, Stripe, Prisma, Django, FastAPI, Expo, Express, MongoDB and more to load the right **stack packs**. |
| `prescan.py` | Runs installed scanners first: Semgrep with **58 local rules** (offline), gitleaks (values redacted), hadolint, zizmor, squawk. CVE scanners only with `--allow-network`. Results are *candidates* the agent must confirm or reject. |
| Agent review | Spends its time where tools are blind: authorization and ownership, idempotency and races, business logic, the data model. |
| False-positive gate | Every Medium+ finding lists the controls that would make it false and checks them in the code (`stands` / `downgraded` / `refuted`). Severity follows a rubric with CVSS 4.0 and OWASP Top 10:2025 mapping. |
| `verify_findings.py` | Opens every reported `file:line` and checks the quoted code really is there; flags evidence that looks like a secret. Stops hallucinated findings. |
| `findings_convert.py` | Validates `findings.json`, applies accepted risks from `.audit-ignore.yml`, writes `findings.csv`, **`findings.sarif`** for the GitHub Security tab (with the fix in each alert) and **`findings.html`**, an offline developer report with the current and fixed code side by side. `--merge` combines results from parallel sub-agents. |
| `audit_diff.py` | Re-audits: only changed files are reviewed again, and `audit-diff.md` shows Fixed / Still open / New / Regressed. Findings rejected as false positives are remembered with the reason, and rechecked only when the code behind the rejection changes. |
| `issues_export.py` | Turns open findings into **GitHub issues**: one per finding with severity/area labels, a link to the line, the fix and before/after code. Preview by default; `--create` (through `gh`, only when you ask) skips findings that already have an issue. |
| `audit_gate.py` | CI gate: fails only on **new** open findings at or above a severity. Known findings in `.audit-baseline.json` and accepted risks don't block. |

### Review every pull request with the GitHub Action

```yaml
name: agent-audit
on: pull_request
permissions:
  contents: read
  pull-requests: read
  security-events: write   # upload findings.sarif to code scanning
jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with: { fetch-depth: 0, persist-credentials: false }
      - uses: asadchaudhary79/agent-audit-skills@v1.6.1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
          skill: change-review   # or security-audit, ai-agent-security-audit, ...
          fail_on: high
```

It runs the skill with Claude Code (report-only tools), uploads SARIF, keeps the report as a build
artifact, writes a summary on the run, and fails only on new findings. Fork pull requests are
skipped, and the baseline and `.audit-ignore.yml` are read from the base branch, so a pull request
can't accept its own findings. See [CI and code scanning](https://agent-audit-skills.vercel.app/docs/ci/).

---

## Quality: fixtures, evals and benchmarks

Skills are only useful if they find real problems, so this repository measures them.

| Fixture | Stack | What it measures |
|---|---|---|
| [`vulnerable-shop`](fixtures/vulnerable-shop/) | Next.js + Postgres/Supabase + Stripe | Recall on **61 planted bugs** (incl. agent config, AI features, accessibility, performance), plus 4 decoys that must not be flagged |
| [`express-mongo-api`](fixtures/express-mongo-api/) | Express 5 + MongoDB | Recall on **21 planted bugs** on a second stack, plus 2 decoys |
| [`python-api`](fixtures/python-api/) | FastAPI + SQLAlchemy, Django admin | Recall on **31 planted bugs** in Python, plus 3 decoys (incl. a signed `@csrf_exempt` webhook) |
| [`clean-shop`](fixtures/clean-shop/) | The fixed twin of vulnerable-shop | Precision: **no Medium+ findings** expected |

Ground truth lives in [`fixtures/expected/`](fixtures/expected/). All keys in fixtures are fake.

<a id="tools-only-baseline"></a>

**Tools-only baseline** (Semgrep rules + gitleaks, no agent reasoning, from `scripts/test_pipeline.py`):

| Fixture | Bugs found | False positives |
|---|---|---|
| vulnerable-shop | 18 / 61 | 0 |
| express-mongo-api | 12 / 21 | 0 |
| python-api | 26 / 31 | 0 |
| clean-shop | — | 0 |

By area in vulnerable-shop, the scanners alone find:

| Area | Bugs found |
|---|---|
| Security | 8 / 12 |
| Payments | 4 / 8 |
| **Database** | **0 / 11** |
| Other (DevOps, dependencies, agent config, AI, accessibility, performance, compliance, tests) | 6 / 30 |

The python-api rules were written together with that fixture, so its tools-only number is high by design; on three real Python projects (full-stack-fastapi-template, djangoproject.com, NetBox) the new Python rules flagged 2 candidates in total (a `shell=True` command and a `@csrf_exempt` GraphQL view), both worth a look.

A skill run with an agent must beat this baseline; the remaining bugs (IDOR, double spend, race
conditions, schema design, compliance) need reasoning. Agent benchmarks per skill will be published
in releases.

- **[`scripts/score_fixture.py`](scripts/score_fixture.py)** scores any audit's `findings.json`:
  recall, decoy and clean-fixture false positives, under-rated severities, leaked secret values.
- **[`evals/`](evals/)** holds positive, negative (should-not-trigger) and clean-fixture evals for every
  skill, in the [Agent Skills eval format](https://agentskills.io/skill-creation/evaluating-skills).
- **[`scripts/run_evals.py`](scripts/run_evals.py)** runs each eval **with and without** the skill in a
  fresh workspace, checks the assertions and writes a benchmark.

```bash
# Score an audit you ran yourself on a fixture
python3 scripts/score_fixture.py --findings path/to/docs/audit/<date>/findings.json \
    --expected fixtures/expected/vulnerable-shop.json --skill security-audit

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
├── skills/                 # 20 installable skills (each one self-contained)
│   └── <skill>/
│       ├── SKILL.md
│       ├── references/     # copied from shared/ by scripts/sync_shared.py
│       ├── assets/         # read-only DB introspection SQL, Semgrep rules
│       └── scripts/        # recon.py, prescan.py, verify_findings.py, findings_convert.py, audit_diff.py, audit_gate.py
├── shared/                 # single source of truth: rules, rubric, checklists, packs, templates,
│                           #   schemas, helper scripts, Semgrep rules
├── fixtures/               # vulnerable-shop, express-mongo-api, python-api, clean-shop + ground truth
├── evals/                  # evals for every skill (positive + negative)
├── prompts/                # single-prompt version for chat tools
├── install.sh / install.ps1  # one-command installers
├── scripts/
│   ├── sync_shared.py      # copy shared/ files into skills
│   ├── validate.py         # validate skills against the Agent Skills spec
│   ├── validate_evals.py   # validate eval files
│   ├── score_fixture.py    # score an audit against fixture ground truth
│   ├── run_evals.py        # run evals with/without skills and benchmark
│   └── test_*.py           # CI self-tests (scorer, converter, verifier, recon, prescan, diff, pipeline)
└── .claude-plugin/         # Claude Code marketplace + plugin manifest
```

## Contributing

Edit files in `shared/`, never the copies inside `skills/*/references`. Then run:

```bash
python3 scripts/sync_shared.py
python3 scripts/validate.py
python3 scripts/validate_evals.py
for t in scripts/test_*.py; do python3 "$t"; done   # Semgrep needed for prescan/pipeline tests
```

CI runs all of these on every push. If you change a skill's behaviour, run its evals
(`scripts/run_evals.py`) and include the before/after results in your PR. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Disclaimer

These skills help an AI agent produce an engineering review. They do not replace a professional
penetration test, a legal compliance assessment or human judgement. Use them only on code you own or
are authorized to audit. Always review reports before sharing them, especially the client report.

## License

[MIT](LICENSE) © 2026 Muhammad Asad Mushtaq
