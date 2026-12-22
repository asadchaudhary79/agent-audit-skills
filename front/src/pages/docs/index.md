---
layout: ../../layouts/DocsLayout.astro
title: Agent Audit Skills documentation
description: Twenty-one skills that turn your AI coding agent into a careful auditor of security, APIs, databases, payments, tenancy, AI features, performance and accessibility, with fix plans and reports you can hand to a client.
editPath: src/pages/docs/index.md
---

<div class="hero-card">
  <div>
    <h3>Run your first audit in five minutes</h3>
    <p>Install the skills, open your agent in a project and ask one question. You get a report with every finding checked against the real code.</p>
    <a class="btn btn-primary btn-sm" href="/docs/quickstart/">Open quickstart →</a>
  </div>
  <div class="hero-chat">
    <div class="q">Can users be charged twice? Check payment idempotency.</div>
    <div class="a">❌ The Stripe webhook adds credits on every retry. There is no <code>event.id</code> dedupe.<small>PAY-004 · app/api/webhooks/stripe/route.ts:21</small></div>
  </div>
</div>

## Explore the guides

<div class="cards">
  <a class="card" href="/docs/installation/"><div class="ci">⬇</div><b>Install</b><span>One command for Claude Code, Codex, Cursor, Gemini CLI, Copilot and more.</span></a>
  <a class="card" href="/docs/usage/"><div class="ci">💬</div><b>Ask in plain language</b><span>How the agent picks a skill, and the options you can say.</span></a>
  <a class="card" href="/docs/playbooks/"><div class="ci">🧭</div><b>Pick a playbook</b><span>Which skills to run for a new project, a launch, payments or healthcare.</span></a>
  <a class="card" href="/docs/reports/"><div class="ci">📁</div><b>Read the reports</b><span>What each file in <code>docs/audit/&lt;date&gt;/</code> contains.</span></a>
  <a class="card" href="/docs/pipeline/"><div class="ci">⚙</div><b>How a run works</b><span>Recon, scanners, review, false-positive gate, verification, report.</span></a>
  <a class="card" href="/docs/ci/"><div class="ci">✓</div><b>Use it in CI</b><span>Upload <code>findings.sarif</code> to the GitHub Security tab.</span></a>
</div>

## What you get from one run

1. **A folder of Markdown reports** in `docs/audit/<date>/`: overview, architecture with diagrams, database review, security, payments, dependencies, DevOps, compliance, an action plan and an onboarding guide.
2. **`findings.json`**, the single source of truth, converted to **`findings.csv`** for Jira, Linear or Sheets and **`findings.sarif`** for GitHub code scanning.
3. **A client report** with a go-live status (🛑 not ready, ⚠️ ready with conditions, ✅ ready) and 🔴 P0 to 🟢 P3 priorities in plain language.

## Core concepts

| Concept | What it means |
|---|---|
| **Skill** | A folder with a `SKILL.md` your agent reads when your request matches its description. Each skill is self-contained. |
| **Finding** | One problem with an ID (`SEC-001`, `PAY-002`…), severity, confidence, location, evidence and a fix. |
| **Candidate** | A scanner hit. It is a lead, not a finding, until the agent confirms it in the code. |
| **False-positive gate** | Every Medium or higher finding lists what would make it false and checks for it. |
| **Verification** | `verify_findings.py` checks that every `file:line` and quoted snippet really exists. |
| **Stack pack** | Extra checks for a framework (Next.js, Supabase, Stripe…), loaded only when that stack is detected. |
| **Accepted risk** | A finding your team chose to accept, recorded in `.audit-ignore.yml` with a reason and an expiry date. |

<div class="callout note"><b>Safe by default</b><p>Skills are report-only. They don't change your code, never print secret values, and treat every environment as production. Read the <a href="/docs/safety/">safety model</a>.</p></div>
