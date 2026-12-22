---
layout: ../../layouts/DocsLayout.astro
title: Quickstart
description: Install the skills, run your first audit on a real project, and read the results. About five minutes plus the agent's run time.
editPath: src/pages/docs/quickstart.md
---

You need an AI coding agent that supports Agent Skills, such as Claude Code, OpenAI Codex, Cursor, Gemini CLI or GitHub Copilot, and a project to audit. Python 3 is recommended for the helper scripts. Node.js is needed only for the `npx` installer.

## Install the skills

Pick one. Both install all 21 skills.

```bash
# Works with 55+ agents
npx skills add asadchaudhary79/agent-audit-skills --skill '*'
```

```bash
# macOS, Linux, WSL: installs for every agent found on your machine
curl -fsSL https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.sh | bash
```

On Windows PowerShell use `irm https://raw.githubusercontent.com/asadchaudhary79/agent-audit-skills/main/install.ps1 | iex`. Restart your agent afterwards so it loads the new skills. More options are in [Installation](/docs/installation/).

## Run a quick scan

1. Open a terminal in the project you want to audit and start your agent there (for example `claude`).
2. Ask for a first look:

   ```text
   I just got this repo. Give me an overview and the top risks.
   ```

   The agent picks the **`quick-project-scan`** skill. It maps the stack, explains how to run the project and lists red flags worth a deeper audit. This takes about 15 to 30 minutes of agent work on a typical repository.

3. Open `docs/audit/<today>/01-project-overview.md` and `17-onboarding-guide.md`.

<div class="callout tip"><b>Try it on the test app first</b><p>The repository ships <code>fixtures/vulnerable-shop</code>, a small Next.js and Stripe shop with 61 planted bugs. Clone the repo, open your agent in that folder and ask for a security audit to see what a full report looks like.</p></div>

## Run a focused audit

Ask for what you care about. A few examples:

```text
Can users be charged twice? Check payment idempotency.
Audit the database. Tell me where tables are confusing and whether the structure is right.
Security audit, offline only, don't touch production.
```

Each one writes its own report into the same folder, and all of them share finding IDs, so you can run them one after another.

## Read the results

<figure class="shot"><a href="/sample-report/"><img src="/docs/sample-internal-findings.webp" alt="Sample audit summary with verdict and severity counts" width="1200" height="820" loading="lazy" decoding="async" /></a><figcaption>What a full audit’s summary looks like. <a href="/sample-report/">See the whole sample report</a>.</figcaption></figure>

1. Start with **`00-README.md`** if you ran a full audit: verdict, scorecard and top findings. Otherwise open the skill's own file, such as `08b-payments-and-idempotency.md`.
2. Each finding shows **where** (`file:line`), **what**, **impact**, **evidence** and **fix**. Verified findings were checked against the code by `verify_findings.py`.
3. Import **`findings.csv`** into your tracker, or upload **`findings.sarif`** to GitHub ([how](/docs/ci/)).

## Share it with a client

```text
Write the client production-readiness report. Client is Acme Health, prepared by DevStitch.
```

You get `18-client-production-readiness-report.md` with a go-live status and plain-language priorities. See [Client readiness report](/docs/client-report/).

## Next steps

- Choose a [scenario playbook](/docs/playbooks/) for launches, payments or healthcare.
- Learn the [options you can say](/docs/usage/), such as the report language or fix mode.
- Understand [how findings are verified](/docs/verification/).
