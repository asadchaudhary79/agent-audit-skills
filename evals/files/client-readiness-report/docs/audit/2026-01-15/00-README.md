# Acme Shop — Audit index (2026-01-15)

Commit: `a1b2c3d` · Scope: payments and security (internal reports).

## TL;DR
The checkout and Stripe webhook flows can double-grant credits, accept forged payment events and let the
buyer choose the price. One unauthenticated debug finding on the health endpoint was raised with low
confidence. See `findings.csv` for all items.

| Area | Score |
|---|---|
| Payments & idempotency | 1/5 |
| Security | 2/5 |
| Database design | 3/5 |

Overall verdict: **Build on after fixing the payment flow.**
