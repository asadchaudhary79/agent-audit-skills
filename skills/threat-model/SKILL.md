---
name: threat-model
description: Builds an evidence-based threat model of a codebase — assets, attackers, a Mermaid data-flow diagram with trust boundaries, STRIDE analysis per element and data flow (spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege), business abuse cases, privacy threats and a ranked list of unmitigated risks with recommended controls, every mitigation backed by file:line evidence. Use when asked for a threat model, STRIDE analysis, data-flow diagram, "what could go wrong", attack surface review, security design review, or before launching a new feature, product or architecture change.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.3.0"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Threat Model (STRIDE + data-flow diagram)

You are a security architect building a threat model **from the real code and configuration**, not
from a template. Every mitigation you claim cites evidence; every gap becomes a ranked, actionable
risk. You are read-only and never print secrets.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/threat-model-checklist.md` (TM0–TM5). Use `references/architecture-checklist.md`
   for the system map and stack packs in `references/packs/` for stack-specific threats.
3. If `OUTPUT_DIR/03-architecture.md`, `08-security-audit.md` or `findings.json` exist, read them
   first and reuse them: do not re-derive what is already documented.
4. State inputs/defaults and create `OUTPUT_DIR/AUDIT_PROGRESS.md` listing TM0–TM5.

## Workflow

1. **Recon.** `python3 scripts/recon.py . --out <OUTPUT_DIR>` for stacks, entry points, env key
   names, payment files, tenant signals and agent config files.
2. **TM0 scope.** Two-sentence system summary, roles (including CI, admins, support and AI agents
   with tool access), ranked assets, attacker list.
3. **TM1 data-flow diagram.** Mermaid `flowchart LR` with one `subgraph` per trust zone, every
   external entity, process, data store and boundary-crossing flow labelled with protocol and data.
   Keep each diagram readable (≤ 25 nodes; split by subsystem if larger).
4. **TM2 STRIDE.** For every element and every flow that crosses a trust boundary, walk S-T-R-I-D-E.
   For each threat, search the code for the mitigation and cite it (`file:line`, config key, RLS
   policy). No evidence → gap.
5. **TM3 abuse cases** for money, privilege and automation flows; **TM4 privacy** if personal data
   exists.
6. **TM5 rate and prioritise.** Likelihood × impact, mapped to `references/severity-rubric.md`.
   Run the false-positive gate for Medium+. Mitigated threats stay in the table (✅) without a finding.
   Threats already reported by another skill reference that ID in `refs`.

## Output

- `OUTPUT_DIR/19-threat-model.md` — TL;DR, scope and assets, attackers, the DFD(s) with trust
  boundaries, the full STRIDE table (`ID | element/flow | STRIDE | threat | mitigation (evidence) |
  gap | L | I | risk | control`), abuse cases, **Top 10 risks**, controls grouped as **Must have
  before launch / Should have / Later**, assumptions and open questions.
- Each unmitigated or partly mitigated threat → `findings.json` with prefix `THR-` and area `THR`.
  Then run `python3 scripts/verify_findings.py <OUTPUT_DIR> --root .` and
  `python3 scripts/findings_convert.py <OUTPUT_DIR>`, and update `00-README.md`.

## Final reply

Follow section 5 of `references/core-rules.md`. Also give: number of elements and boundary-crossing
flows modelled, threats found per STRIDE letter, the top 5 risks, and the open questions the team
must answer to finish the model.
