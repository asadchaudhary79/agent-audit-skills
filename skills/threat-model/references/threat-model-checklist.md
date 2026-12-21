# Threat Model Checklist (STRIDE per element + data-flow diagram)

Finding prefix: `THR-` (one finding per **unmitigated or partly mitigated** threat). Work from the
code and config, not from assumptions: every mitigation you claim must cite `file:line` or a config
key. If `03-architecture.md` exists, start from it.

## TM0. Scope and assets

- [ ] What the system does in two sentences, and who uses it (roles, including admins, support staff,
      partners, CI/CD and AI agents with tool access).
- [ ] **Assets** worth protecting, ranked: money flows, credentials and keys, personal/regulated data,
      business data, availability, reputation, admin capability.
- [ ] **Attackers** to consider: anonymous internet user, signed-in user, another tenant, malicious
      insider/support, compromised dependency or CI, compromised third-party (payment provider
      spoofing, webhook forgery), automated bots.

## TM1. Data-flow diagram (Mermaid)

- [ ] External entities (users, browsers, mobile apps, third-party APIs, webhooks senders), processes
      (web app, API, workers, cron, edge functions), data stores (databases, buckets, caches, queues),
      and every data flow between them with protocol and what data moves.
- [ ] **Trust boundaries** drawn explicitly: internet ↔ edge, client ↔ server, server ↔ database,
      app ↔ third party, tenant ↔ tenant, CI ↔ production.
- [ ] Use `flowchart LR` with `subgraph` per trust zone. Keep it readable (≤ 25 nodes; split if larger).

## TM2. STRIDE per element

For **each** element and each data flow that crosses a trust boundary, ask:

| Letter | Threat | Typical questions |
|---|---|---|
| **S** | Spoofing | Can someone pretend to be a user, service or webhook sender? Are tokens, signatures and mTLS checked? |
| **T** | Tampering | Can data be changed in transit or at rest (client-controlled amounts, unsigned payloads, writable buckets, RLS gaps)? |
| **R** | Repudiation | Are money, admin and permission changes audit-logged with actor, time and before/after? Can logs be altered? |
| **I** | Information disclosure | Can data leak across users/tenants, in errors, logs, bundles, backups, analytics or AI prompts? |
| **D** | Denial of service | Unbounded queries, missing rate limits, expensive endpoints, queue floods, cost abuse (SMS, AI tokens)? |
| **E** | Elevation of privilege | Mass assignment of roles, missing function-level checks, service keys in clients, CI secrets reachable from forks? |

Record a row per threat: `ID | element / flow | STRIDE | threat | existing mitigation (evidence) |
gap | likelihood (L/M/H) | impact (L/M/H) | risk | recommended control`.

## TM3. Abuse cases (business logic)

- [ ] For each money or privilege flow, write 1–3 abuse cases ("as a user I replay the success
      redirect to get credits twice") and check them against the code.
- [ ] Race conditions and replay: double submit, webhook redelivery, parallel requests.
- [ ] Automation abuse: sign-up bonuses, coupons, referral loops, free tiers.

## TM4. Privacy threats (LINDDUN-lite, only if personal data exists)

- [ ] Linkability and identifiability: identifiers shared with analytics/ads/AI vendors.
- [ ] Unawareness and non-compliance: data used beyond its stated purpose; no deletion path.

## TM5. Rate and prioritise

- [ ] Risk = likelihood × impact (H×H = Critical, H×M = High, M×M = Medium, otherwise Low). Map to
      the severity rubric; never rate a threat above what the evidence supports.
- [ ] A threat that is **already mitigated** (evidence found) is listed in the table as mitigated and
      gets no `THR-` finding.
- [ ] Where a threat is already a finding from another skill (e.g. `SEC-003`), reference that ID in
      `refs` instead of duplicating it.

## Output requirements

`19-threat-model.md`: scope and assets, attackers, the Mermaid DFD with trust boundaries, the STRIDE
table (all threats, mitigated ones marked ✅), abuse cases, top 10 risks, recommended controls
grouped as **Must have before launch / Should have / Later**, and assumptions + open questions. Each
unmitigated threat also goes to `findings.json` as a `THR-` finding.
