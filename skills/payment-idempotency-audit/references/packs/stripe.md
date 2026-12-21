# Stripe pack (use together with the payments checklist)

## Keys and modes
- `sk_live_`/`rk_live_` keys only on the server; never in client bundles, mobile apps or logs. Use
  restricted keys (`rk_`) with the minimum permissions where possible.
- Webhook endpoint secret (`whsec_`) per environment; test events rejected in production
  (check `event.livemode`).

## Checkout / PaymentIntents
- Prices from Stripe `price` ids or the server's DB, never `amount`/`currency` from the request.
- `idempotencyKey` on every `create`/`confirm`/`refund`/`payout`/`transfer` call, derived from a stored
  business id (order id / attempt id), reused on retry. `randomUUID()` per call = no protection.
- `metadata` (order id, user id) set server-side and re-checked in the webhook against your DB.
- `client_reference_id` / `metadata.userId` must not be trusted without matching the session that
  created the Checkout Session.

## Webhooks
- `stripe.webhooks.constructEvent(rawBody, sig, secret)` on the **raw** body (Next.js: `await
  req.text()`; Express: `express.raw({type: 'application/json'})` on that route only).
- Store `event.id` in a table with a UNIQUE constraint and skip duplicates; Stripe retries for days.
- Do not rely on event order (`payment_intent.succeeded` may arrive before
  `checkout.session.completed`); retrieve the object from the API if you need the latest state.
- Return 2xx only after the work committed; on failure return 5xx so Stripe retries.
- Handle: `checkout.session.completed`, `checkout.session.async_payment_succeeded/failed`,
  `payment_intent.payment_failed`, `charge.refunded`, `charge.dispute.created`,
  `invoice.paid`, `invoice.payment_failed`, `customer.subscription.updated/deleted`.

## Fulfilment
- Grant access only from the webhook (or a server-side retrieve of the session with
  `payment_status === 'paid'`), never from the success URL alone.
- Conditional update `... WHERE status = 'pending'` and check affected rows = 1 before granting.
- Compare `amount_total`/`currency` with the expected amount before fulfilment.

## Subscriptions & Connect
- One active subscription per customer (check before creating; use the customer portal for changes).
- Access revoked on `customer.subscription.deleted` and on failed payments after grace period.
- Connect: `Stripe-Account` header from server state, never from the client; payouts idempotent.

## Card data
- Card details only through Stripe Elements / Checkout / mobile SDK (PCI SAQ A). Any card number or
  CVC field posted to your server = Critical.
