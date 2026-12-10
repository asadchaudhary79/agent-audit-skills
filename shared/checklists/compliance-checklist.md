# Compliance & Privacy Gap Checklist

This is an **engineering gap analysis**, not legal advice. Say so in the report.

## CMP0. Decide the applicable regimes

If `COMPLIANCE = auto`, infer from the domain, data and users, and explain why:
- Health data of US patients / covered entities → **HIPAA**.
- Card payments → **PCI-DSS** (scope depends on whether card data touches your servers).
- EU/UK users' personal data → **GDPR / UK GDPR**.
- B2B SaaS selling to enterprises → **SOC 2** readiness.
- Others when evident: CCPA/CPRA, PIPEDA, Australian Privacy Act, children's data (COPPA), local
  health/financial regulations.

## CMP1. Data map

Personal/sensitive data categories, where collected, where stored (tables/buckets), which third parties
receive them (processors/sub-processors), data residency, retention.

## CMP2. Control → evidence → gap

For each applicable regime, build a table: `control | what we found (evidence: file/config) | gap | finding ID`.

**HIPAA (technical safeguards):** access control and unique user ids; audit logs of PHI access;
integrity controls; transmission security (TLS); encryption at rest; automatic logoff; minimum
necessary access; BAA-capable vendors only (hosting, DB, email, error tracking, AI providers); PHI kept
out of logs, analytics, URLs and AI prompts without a BAA; backup and disaster recovery.

**PCI-DSS:** card data never touches servers (hosted checkout/Elements/tokenisation) → SAQ A/A-EP scope;
no PAN/CVV in logs or DB; webhook security; access control to payment dashboard keys; TLS.

**GDPR:** lawful basis and consent capture (and for cookies/analytics); privacy notice; data subject
rights — export (access/portability) and deletion actually implemented; retention limits; processor
list and DPAs; international transfers; breach detection/logging; privacy by default (minimal fields).

**SOC 2 readiness (engineering side):** change management (PR reviews, CI), access reviews,
least-privilege secrets, logging/monitoring, incident response runbook, backups, vendor management,
vulnerability management.

## CMP3. Privacy engineering

PII in URLs/analytics/error trackers/third-party scripts; over-returning APIs; public pages exposing
private records; account deletion and export; consent banner behaviour (non-essential trackers blocked
before consent).

## Output

`CMP-` findings, the data map, one control table per regime, and a short "what must exist before
launch" list.
