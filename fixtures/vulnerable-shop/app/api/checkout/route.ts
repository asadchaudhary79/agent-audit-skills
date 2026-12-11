import { NextRequest, NextResponse } from "next/server";
import { randomUUID } from "crypto";
import { getSession } from "@/lib/auth";
import { stripe } from "@/lib/stripe";
import { query } from "@/lib/db";

export async function POST(req: NextRequest) {
  const session = getSession(req);
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const { productId, amount, currency } = await req.json();

  const [order] = await query(
    "INSERT INTO orders (user_id, product_id, amount, status) VALUES ($1, $2, $3, 'pending') RETURNING id",
    [session.userId, productId, amount]
  );

  const checkout = await stripe.checkout.sessions.create(
    {
      mode: "payment",
      line_items: [
        { price_data: { currency, product_data: { name: `Product ${productId}` }, unit_amount: amount }, quantity: 1 },
      ],
      metadata: { orderId: order.id, userId: session.userId },
      success_url: `${req.nextUrl.origin}/api/checkout/success?order=${order.id}`,
      cancel_url: `${req.nextUrl.origin}/cart`,
    },
    { idempotencyKey: randomUUID() }
  );
  return NextResponse.json({ url: checkout.url });
}
