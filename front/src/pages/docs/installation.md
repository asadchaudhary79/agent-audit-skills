---
layout: ../../layouts/DocsLayout.astro
title: Installation
description: Every way to install the skills, where they go for each agent, and how to update or remove them.
editPath: src/pages/docs/installation.md
---

The skills are plain folders. Installing means copying them into your agent's skills directory. No skill code runs during installation.

## Choose a method

| Method | Best for | Agents |
|---|---|---|
| [`npx skills`](#npx-skills) | Most people | 55+ agents, tracks each agent's folder |
| [One-command installer](#one-command-installer) | Installing for every agent on your machine at once | Claude Code, Codex, Cursor, Gemini CLI, Copilot, OpenCode, Goose |
| [Claude Code plugin](#claude-code-plugin) | Claude Code users who prefer plugins | Claude Code |
| [Manual copy](#manual-copy) | Full control, air-gapped machines | Any |
| [No skill support](#agents-without-skill-support) | ChatGPT and older agents | Any chat with repo access |

## npx skills

Needs Node.js. The `skills` CLI knows the current skills folder for each agent.

```bash
# See what is in the repository
npx skills add asadchaudhary79/agent-audit-skills --list

# Install every skill into the current project
npx skills add asadchaudhary79/agent-audit-skills --skill '*'

# Install globally for specific agents
npx skills add asadchaudhary79/agent-audit-skills --skill '*' -g -a claude-code -a codex -a cursor

# Install only what you need
npx skills add asadchaudhary79/agent-audit-skills --skill security-audit --skill database-audit
```

Update with `npx skills update`. Remove one with `npx skills remove <skill>`.

## One-command installer

Installs all 21 skills for every agent whose home folder exists on your machine, plus the shared `~/.agents/skills` folder.

```bash
# macOS · Linux · WSL · Git Bash
curl -fsSL https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.sh | bash
```

```powershell
# Windows PowerShell
irm https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.ps1 | iex
```

### Installer options

| Option (bash) | PowerShell | What it does |
|---|---|---|
| `--agent <name>` | `-Agent a,b` | Only these agents: `claude`, `codex`, `cursor`, `gemini`, `copilot`, `opencode`, `goose`, `agents`, `all`. Repeatable. |
| `--project` | `-Project` | Install into the current project instead of your home folder |
| `--skill <name>` | `-Skill a,b` | Only these skills. Repeatable. |
| `--ref <branch>` | `-Ref <tag>` | Install from a branch or tag, for example `v1.4.0` |
| `--uninstall` | `-Uninstall` | Remove the skills this installer added |

```bash
# Only Claude Code and Cursor
curl -fsSL https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.sh | bash -s -- --agent claude --agent cursor

# Only the database skill, into this project
curl -fsSL https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.sh | bash -s -- --project --skill database-audit
```

```powershell
# PowerShell with options
& ([scriptblock]::Create((irm https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.ps1))) -Agent claude,cursor -Skill database-audit
```

<div class="callout note"><b>Read it first if you like</b><p>The installers only copy folders from the GitHub repository. You can <a href="https://github.com/asadchaudhary79/agent-audit-skills/blob/main/install.sh">read install.sh</a> before running it.</p></div>

## Where the skills go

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

Agents move their folders from time to time. If one doesn't pick the skills up, use `npx skills`, which follows each agent's current path.

## Claude Code plugin

```text
/plugin marketplace add asadchaudhary79/agent-audit-skills
/plugin install agent-audit-skills@agent-audit-skills
```

Skills then appear namespaced, for example `/agent-audit-skills:security-audit`.

## Manual copy

Each folder under `skills/` is self-contained (its checklists and scripts are inside it).

```bash
git clone https://github.com/asadchaudhary79/agent-audit-skills.git
# Claude Code, all projects
cp -r agent-audit-skills/skills/* ~/.claude/skills/
# Claude Code, this project only
mkdir -p .claude/skills && cp -r agent-audit-skills/skills/* .claude/skills/
```

## Agents without skill support

Paste [`prompts/PROJECT_AUDIT_PROMPT.md`](https://github.com/asadchaudhary79/agent-audit-skills/blob/main/prompts/PROJECT_AUDIT_PROMPT.md) into an agent that can read the repository. Or point it at one skill:

```text
Read skills/database-audit/SKILL.md and follow it for this repo.
```

## Optional tools

The skills work without them. When installed, they make audits faster and more accurate.

| Tool | Used for |
|---|---|
| Python 3.9+ | Helper scripts: recon, prescan, verification, CSV and SARIF export |
| [Semgrep](https://semgrep.dev/docs/getting-started/) | 28 local rules, run offline |
| [gitleaks](https://github.com/gitleaks/gitleaks) | Secrets in files and git history (values redacted) |
| hadolint, zizmor, squawk | Dockerfiles, GitHub Actions, Postgres migrations |

## Update and uninstall

- **Update:** run the same install command again, or `npx skills update`.
- **Pin a version:** add `--ref v1.4.0` (bash) or `-Ref v1.4.0` (PowerShell).
- **Uninstall:** add `--uninstall` / `-Uninstall`, or `npx skills remove <skill>`.
