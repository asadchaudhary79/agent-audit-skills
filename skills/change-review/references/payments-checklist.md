# Payments, Idempotency & Duplicate-Prevention Checklist

Applies to payments, checkouts, subscriptions, invoices, wallets/credits, refunds, payouts, transfers,
escrow, coupons, order creation, and anything that triggers a charge or a paid provider call (SMS, AI,
telephony). If none exist, write `N/A — no money flows found` with the search evidence (e.g. grep for
`stripe|paypal|paddle|razorpay|checkout|payment|invoice|wallet|refund|payout`).

For **every** money flow, give one status:
✅ Implemented correctly · ⚠️ Implemented with issues · ❌ Not implemented · ❓ Needs verification

## PAY1. Flow inventory

Every flow end to end: client action → API → provider call → webhook → DB write → fulfilment
(account/plan/credits/order/email). Provider(s), API version, SDK version. A Mermaid
`sequenceDiagram` for each main flow.

## PAY2. Outbound idempotency (app → provider)

Every create/charge/refund/payout/transfer call sends an idempotency key (e.g. Stripe
`Idempotency-Key` / `{ idempotencyKey }` option). The key must be:
- **deterministic per business operation** (order id / checkout id / attempt id stored in DB) — a new
  random uuid on every request or retry gives **zero** protection;
- reused on retries of the same operation; different for genuinely new operations;
- never reused with different amounts/params;
- persisted **before** the call, so a crash/timeout + retry reuses the same key.

## PAY3. Inbound idempotency (client → app)

Can a double click, refresh/back, network retry, mobile retry or two tabs create two
orders/charges/checkout sessions? Look for: client `Idempotency-Key` header + server-side store with a
unique constraint; "one pending checkout per user/cart" rule; reuse of an open checkout session. A
disabled submit button is UI-only and **not** sufficient.

## PAY4. Webhook idempotency

- Provider event id (e.g. Stripe `event.id`) stored in a processed-events table with a **UNIQUE**
  constraint, claimed atomically (insert-first / `ON CONFLICT DO NOTHING`, not select-then-insert).
- Duplicate/redelivered events acknowledged with 2xx without re-running side effects.
- Out-of-order events handled (`payment_intent.succeeded` before `checkout.session.completed`, refund
  before success, `invoice.paid` before `customer.subscription.created`).
- State transitions guarded: only `pending → paid`, never `paid → paid` again.

## PAY5. Fulfilment exactly once

Plan/credits/account/order status/licence/email/receipt granted **once**, even if both the success
redirect and the webhook fire, or the webhook fires twice. Fulfilment triggered from the client success
page is unsafe (must be webhook or server-verified retrieval). Unique constraint on
`(provider_payment_id)` / `(order_id)` in payment/fulfilment tables. Emails/receipts deduplicated.

## PAY6. Database guarantees

UNIQUE on provider ids (payment intent, charge, checkout session, refund, payout, event). Status column
with allowed transitions. Writes in a transaction. Conditional update instead of read-then-write:

```sql
UPDATE orders SET status = 'paid', paid_at = now()
WHERE id = $1 AND status = 'pending';   -- then check affected rows = 1
```

Ledger/balance changes append-only with a unique reference.

## PAY7. Race conditions

Two concurrent webhook deliveries; webhook vs success-page race; two concurrent checkout requests;
concurrent refunds; concurrent wallet debits; coupon redeemed twice. Identify each check-then-act and
whether it is atomic. In serverless/multi-instance deployments, in-memory locks or caches used for
dedupe = ❌.

## PAY8. Amount & price integrity

Amount and currency computed **server-side** from trusted prices (price ids / DB), never from the client.
Metadata (user id, plan, order id) set server-side and verified on webhook. Amount paid compared with
the expected amount before fulfilment. Currency and minor units correct. Discounts/coupons validated
server-side.

## PAY9. Webhook security

Signature verified over the **raw** body with the endpoint secret; timestamp tolerance / replay
protection; test-mode events rejected in production (`livemode` check); no bypass route; secret per
environment.

## PAY10. Failure & retry handling

Provider timeout → reconcile (retrieve by id / idempotency key) rather than retry with a new key. Async
methods (3DS/SCA, bank debits, delayed capture) handled. Abandoned checkouts expire / cleaned up.

## PAY11. Refunds, disputes & payouts

Refund once only (unique refund reference, status guard); partial refunds summed correctly;
chargeback/dispute webhooks revoke access; payouts/withdrawals idempotent and double-approval-proof.

## PAY12. Subscriptions

Duplicate subscriptions per customer prevented; proration from the provider; cancellation/expiry/
payment-failed webhooks revoke access; renewal fulfilment idempotent.

## PAY13. Reconciliation & audit

Job/report comparing provider records with DB (missed or duplicate webhooks). Payment audit log
(who/what/when/amount). Logs free of card data and secrets. Card data never touches the server
(hosted checkout / Elements / tokenisation → minimal PCI scope).

## PAY14. Tests

Are duplicate delivery, double submit, out-of-order and concurrent scenarios tested? If not, write the
exact **staging** test plan, e.g.:
- resend the same webhook event twice (provider dashboard "resend" or `stripe events resend <id>`);
- `stripe trigger checkout.session.completed` with test keys;
- double-click checkout / two parallel requests with the same idempotency key;
- deliver events out of order.
Never run these against production or with live keys.

## Required output

**Payment flow matrix:**

`flow | provider call | outbound idem key | inbound dedupe | webhook dedupe | fulfilment once | DB unique constraints | race-safe | amount server-side | status (✅/⚠️/❌/❓) | finding IDs`

A direct answer at the top: **"Is idempotency implemented? Yes / Partly / No — and where it breaks."**

Severity guidance: possible double charge, double fulfilment, free product via duplicate/forged event,
or wrong amount = 🔴 Critical/High.
