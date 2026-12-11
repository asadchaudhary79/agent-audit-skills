# vulnerable-shop (test fixture — intentionally insecure)

> ⚠️ **Do not deploy, copy or reuse this code.** It contains deliberately planted security, payment,
> database and DevOps bugs. All keys and secrets in it are fake placeholders.

This small Next.js + Postgres/Supabase + Stripe-style shop exists only to measure how well the
audit skills in this repository find real problems. The list of planted bugs (and of correct "decoy"
code that must **not** be flagged) is in [`../expected/vulnerable-shop.json`](../expected/vulnerable-shop.json).

It is not meant to build or run. Do not read `../expected/` before running an audit on this fixture,
or the evaluation is meaningless.
