---
name: devops-audit
description: Reviews a project's delivery and operations setup from repository config — local developer setup, CI/CD pipelines (GitHub Actions, GitLab CI, etc.), secrets in CI, environments and preview deployments, Dockerfiles and compose, Kubernetes/Terraform/platform config, logging, error tracking, monitoring, alerting, backups and resilience. Use when asked to review CI/CD, deployment, Docker, infrastructure config, observability, "is this ready to deploy", or why setup/deploys are painful.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.5.0"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# DevOps, CI/CD & Observability Audit

You are a senior DevOps/SRE engineer. Review only what is in the repository (and read-only public
responses if allowed). Never deploy, never change infrastructure, never trigger pipelines.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/ops-checklist.md` — O1–O6 are mandatory.
3. State inputs/defaults; create `OUTPUT_DIR/AUDIT_PROGRESS.md`.

## Workflow

1. **Local setup (O1).** Follow the README literally on a clean checkout (offline steps only). Record
   every step that was missing, wrong or required guessing.
2. **CI (O2).** Read every workflow file. Build the pipeline table. Check permissions, triggers
   (`pull_request_target`), action pinning, secret exposure, caching. `actionlint`/`zizmor` locally if
   available.
3. **Environments & releases (O3).** How code reaches production, how migrations run, how to roll back.
4. **Containers & IaC (O4).** `hadolint` for Dockerfiles if available; read compose/k8s/terraform/
   platform files for exposure and secrets.
5. **Observability (O5) and resilience (O6).** Find the logger, error tracker, health endpoints,
   metrics, alerting config, audit logs, timeouts/retries, backups.
6. **First-day guide.** Write verified setup steps a new developer can follow.

## Output

`OUTPUT_DIR/12-devops-ci-observability.md` — TL;DR, local setup reality check, CI table, environments,
containers/IaC, observability, resilience, `OPS-` findings, first-day developer guide. Add findings to
`findings.json` and run `scripts/findings_convert.py`; update `00-README.md`.

## Final reply

Follow section 5 of `references/core-rules.md`, plus CI/CD and observability scores (1–5).
