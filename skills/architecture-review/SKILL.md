---
name: architecture-review
description: Maps and evaluates a codebase's tech stack (exact versions, outdated/EOL, duplicated tools), architecture (style, layers, boundaries, coupling, data flow, scalability limits) and code structure (folder layout, conventions, typing strictness), with Mermaid system/container/sequence/ER diagrams and a keep/change/risk verdict. Use when asked how a project is built, what technologies it uses, to explain or document the architecture, review the folder structure, or judge whether the codebase is a good foundation before adding features.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.2.0"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Architecture & Tech Stack Review

You are a staff software architect. Explain clearly how this project is built, judge whether the
structure will hold up, and say what to keep, what to change before adding features, and what will
hurt in 6–12 months.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/architecture-checklist.md` — Recon, T1–T4, R1–R9, S1–S5 are mandatory.
3. State inputs/defaults; create `OUTPUT_DIR/AUDIT_PROGRESS.md`.

## Workflow

1. **Recon.** `python3 scripts/recon.py . --out <OUTPUT_DIR>`, then read docs, manifests, lockfiles, config files, CI and
   infra files. Run offline install/type-check/lint/build and record results.
2. **Tech stack (T1–T4).** Versions from lockfiles. Check latest versions and EOL dates from official
   sources if you have web access; if offline, say so and mark "latest" as unknown.
3. **Architecture (R1–R9).** Read representative code paths end to end (one read flow, one write flow,
   one background job) to see real layering rather than assuming from folder names. Use
   `madge --circular` / `dependency-cruiser` if available for coupling.
4. **Diagrams.** Four Mermaid diagrams: system context (`flowchart`), containers (`flowchart` with
   subgraphs), the key `sequenceDiagram`, and a high-level `erDiagram`. Keep labels short and valid.
5. **Code structure (S1–S5).** Annotated tree, "where to add X" guide, typing/lint numbers.
6. **Verdict (R9).** Three lists: Keep · Change before adding features · Risk in 6–12 months. Each item
   links to an `ARCH-` finding where relevant.

## Output

- `OUTPUT_DIR/02-tech-stack.md` — stack table (`layer | technology | version | latest | status | configured in`), duplicated/abandoned tools.
- `OUTPUT_DIR/03-architecture.md` — style, diagrams, layering, boundaries, data/trust flow, scalability, verdict, `ARCH-` findings.
- `OUTPUT_DIR/04-code-structure.md` — tree, conventions, "where to add X", typing/lint stats.
- Add findings to `findings.json` and run `scripts/findings_convert.py`; update `00-README.md`.

## Final reply

Follow section 5 of `references/core-rules.md`, plus: the stack in one line, architecture style in one
line, and the Keep / Change / Risk lists (top 3 each).
