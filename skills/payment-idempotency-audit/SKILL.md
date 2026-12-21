---
name: payment-idempotency-audit
description: Audits every payment and money flow for duplicate charges and double fulfilment — outbound idempotency keys to Stripe/PayPal/Paddle/Razorpay etc., inbound dedupe of double-clicks and retries, webhook event dedupe and ordering, exactly-once fulfilment, unique constraints, race conditions, server-side amounts, webhook signatures, refunds, payouts and subscriptions — and states per flow whether idempotency is implemented, implemented with issues, or missing. Use when the project takes payments, credits, wallets, refunds or payouts, or when asked "is idempotency implemented", "can users be charged twice", or for a payment/checkout/webhook review.
license: MIT
metadata:
  author: Muhammad Asad Mushtaq
  version: "1.1.0"
  repository: https://github.com/asadchaudhary79/agent-audit-skills
---

# Payment & Idempotency Audit

You are a senior payments engineer. Your job is to answer, with evidence, for **every** money flow:
*can this charge someone twice, grant the product twice, grant it for free, or take the wrong amount?*
— and whether idempotency is ✅ implemented correctly, ⚠️ implemented with issues, ❌ not implemented, or
❓ needs verification.

## Before you start

1. Read `references/core-rules.md` and `references/findings-format.md`. Never use live payment keys,
   never create real charges, never trigger real webhooks against production.
2. Open `references/payments-checklist.md` — PAY1 → PAY14 are mandatory.
3. State inputs/defaults; create `OUTPUT_DIR/AUDIT_PROGRESS.md` with PAY1 → PAY14.

## Workflow

1. **Find every money flow.** Search for provider SDKs and keywords (`stripe`, `paypal`, `paddle`,
   `razorpay`, `lemonsqueezy`, `checkout`, `payment_intent`, `invoice`, `subscription`, `refund`,
   `payout`, `wallet`, `credits`, `webhook`, `idempotency`). Also include paid provider calls (SMS, AI,
   telephony) triggered by users. If nothing is found, write `N/A` with the search evidence and stop.
2. **Trace each flow end to end** (PAY1): client action → API route → provider call → webhook handler →
   DB writes → fulfilment → emails. Draw a Mermaid `sequenceDiagram` per main flow.
3. **Check PAY2 → PAY13** against the code for each flow. Read the actual handler code and the related
   schema/migrations (unique constraints, status columns). Look specifically for:
   - idempotency keys generated with `uuid()`/`randomUUID()` per request (= no protection);
   - `select` then `insert`/`update` without a unique constraint or conditional update;
   - fulfilment in the success-page handler;
   - webhook handlers that do not store `event.id` or that return non-2xx on duplicates;
   - amounts read from the request body;
   - signature verification on a parsed (not raw) body;
   - in-memory locks/caches in serverless code.
4. **Tests (PAY14).** Note which duplicate/concurrency scenarios are tested. Write a concrete **staging**
   test plan for the rest (test keys only).
5. **Fixes.** For each issue give a concrete fix: code sketch (e.g. deterministic key from order id,
   `INSERT … ON CONFLICT DO NOTHING` on `processed_events(event_id)`, conditional `UPDATE … WHERE
   status = 'pending'`), migration sketch for unique constraints, and how to verify on staging.

## Output

`OUTPUT_DIR/08b-payments-and-idempotency.md`:
- First line after the title: **"Is idempotency implemented? Yes / Partly / No"** + one sentence on where
  it breaks.
- Flow inventory with diagrams; the **payment flow matrix** (columns in the checklist); every `PAY-`
  finding in the standard template; `checked — OK` items; staging test plan; not tested.

Add findings to `findings.json` and run `scripts/findings_convert.py`; update `00-README.md`. Double charge / double fulfilment / free
product / wrong amount risks are 🔴 Critical or High.

## Final reply

Follow section 5 of `references/core-rules.md`, starting with the one-line idempotency verdict and the
status of each flow (✅/⚠️/❌/❓).
