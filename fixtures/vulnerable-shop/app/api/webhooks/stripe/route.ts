import { NextRequest, NextResponse } from "next/server";
import { query } from "@/lib/db";

export async function POST(req: NextRequest) {
  const event = await req.json();

  try {
    if (event.type === "checkout.session.completed") {
      const s = event.data.object;
      const orderId = s.metadata.orderId;

      const [order] = await query("SELECT * FROM orders WHERE id = $1", [orderId]);
      if (order.status !== "paid") {
        await query("UPDATE orders SET status = 'paid' WHERE id = $1", [orderId]);
      }

      await query(
        "INSERT INTO payments (order_id, stripe_payment_intent_id, amount) VALUES ($1, $2, $3)",
        [orderId, s.payment_intent, s.amount_total / 100]
      );
      await query(
        "UPDATE users SET credits = credits + (SELECT credits FROM products WHERE id = $1) WHERE id = $2",
        [order.product_id, s.metadata.userId]
      );
      await fetch("https://api.mail.example.invalid/send", {
        method: "POST",
        body: JSON.stringify({ to: s.customer_details.email, template: "receipt", orderId }),
      });
    }
  } catch (e) {}

  return NextResponse.json({ received: true });
}
