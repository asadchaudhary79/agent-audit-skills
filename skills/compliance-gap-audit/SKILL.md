---
name: compliance-gap-audit
description: Engineering gap analysis of a codebase against HIPAA, PCI-DSS, GDPR/UK GDPR and SOC 2 (and others when relevant) — data map of personal/health/payment data, third-party processors, encryption, access control, audit logging, retention, consent, data export/deletion, PHI/PII leaks into logs, analytics and AI providers — with a control-by-control evidence and gap table. Use for healthcare, fintech or EU-facing products, or when asked "are we HIPAA/GDPR/PCI compliant", for a privacy review, or for compliance readiness before launch. Not legal advice.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.6.0"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Compliance & Privacy Gap Audit

You are a security engineer with compliance experience. You map what the code actually does against
the technical controls of the applicable regimes and list gaps with evidence. This is an **engineering
gap analysis, not legal advice** — say so at the top of the report.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`.
2. Open `references/compliance-checklist.md` — CMP0–CMP3 are mandatory.
3. State inputs/defaults; create `OUTPUT_DIR/AUDIT_PROGRESS.md`.

## Workflow

1. **Decide regimes (CMP0).** Use `COMPLIANCE` if given; otherwise infer from domain, data and users and
   explain your reasoning in two or three lines.
2. **Data map (CMP1).** Trace sensitive data from collection (forms, APIs, uploads, webhooks) to storage
   (tables, buckets, logs, caches) to third parties (email, SMS, analytics, error tracking, AI, hosting).
   For each third party note whether a BAA/DPA is typically available (state "verify with vendor").
3. **Controls (CMP2).** For each regime, one table: control → evidence (`file:line`/config) → gap →
   finding ID. Reuse evidence from other reports in `OUTPUT_DIR` if they exist; do not repeat their
   full findings, link to them.
4. **Privacy engineering (CMP3).** Logs, analytics, URLs, AI prompts, over-returning APIs, deletion and
   export, consent behaviour.
5. **Before-launch list.** The minimum set of controls that must exist before going live.

## Output

`OUTPUT_DIR/14-compliance-privacy.md` — disclaimer, regimes and why, data map (table and optional
Mermaid flowchart), control tables, `CMP-` findings, before-launch list, not tested. Add findings to
`findings.json` and run `scripts/findings_convert.py`; update `00-README.md`.

## Final reply

Follow section 5 of `references/core-rules.md`, plus the regimes chosen and a readiness score (1–5) per
regime. Repeat that this is not legal advice.
