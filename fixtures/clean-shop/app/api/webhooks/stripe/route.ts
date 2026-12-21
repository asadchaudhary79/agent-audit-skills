import { NextRequest, NextResponse } from "next/server";
import Stripe from "stripe";
import { stripe } from "@/lib/stripe";
import { tx } from "@/lib/db";

export async function POST(req: NextRequest) {
  const raw = await req.text();
  const sig = req.headers.get("stripe-signature") ?? "";
  let event: Stripe.Event;
  try {
    event = stripe.webhooks.constructEvent(raw, sig, process.env.STRIPE_WEBHOOK_SECRET!);
  } catch {
    return NextResponse.json({ error: "invalid signature" }, { status: 400 });
  }
  if (!event.livemode && process.env.NODE_ENV === "production") {
    return NextResponse.json({ ignored: "test event" });
  }

  if (event.type === "checkout.session.completed" || event.type === "checkout.session.async_payment_succeeded") {
    const s = event.data.object as Stripe.Checkout.Session;
    if (s.payment_status !== "paid") return NextResponse.json({ received: true });

    await tx(async (db) => {
      // 1. Claim the event exactly once.
      const claimed = await db.query(
        "INSERT INTO processed_events (event_id, type) VALUES ($1, $2) ON CONFLICT (event_id) DO NOTHING",
        [event.id, event.type]
      );
      if (claimed.rowCount === 0) return;

      // 2. Move the order from pending to paid only if amount and currency match.
      const paid = await db.query(
        `UPDATE orders SET status = 'paid', paid_at = now(), stripe_payment_intent_id = $2
         WHERE id = $1 AND status = 'pending' AND amount_cents = $3 AND currency = $4
         RETURNING user_id, product_id`,
        [s.metadata?.orderId, s.payment_intent, s.amount_total, s.currency]
      );
      if (paid.rowCount !== 1) return;

      // 3. Ledger row (unique per payment intent) and credits in the same transaction.
      const { user_id, product_id } = paid.rows[0];
      await db.query(
        "INSERT INTO payments (order_id, stripe_payment_intent_id, amount_cents, currency) VALUES ($1, $2, $3, $4)",
        [s.metadata?.orderId, s.payment_intent, s.amount_total, s.currency]
      );
      await db.query(
        "UPDATE users SET credits = credits + (SELECT credits FROM products WHERE id = $1) WHERE id = $2",
        [product_id, user_id]
      );
      await db.query(
        "INSERT INTO outbox (kind, payload) VALUES ('receipt_email', jsonb_build_object('order_id', $1::uuid))",
        [s.metadata?.orderId]
      );
    });
  }
  // Errors inside tx() propagate: Next.js returns 500 and Stripe retries the event.
  return NextResponse.json({ received: true });
}
