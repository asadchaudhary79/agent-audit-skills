import { NextRequest, NextResponse } from "next/server";
import { z } from "zod";
import { getSession } from "@/lib/auth";
import { stripe } from "@/lib/stripe";
import { query } from "@/lib/db";

const Body = z.object({ productId: z.number().int().positive() });

export async function POST(req: NextRequest) {
  const session = getSession(req);
  if (!session) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  const parsed = Body.safeParse(await req.json());
  if (!parsed.success) return NextResponse.json({ error: "Invalid input" }, { status: 400 });

  const [product] = await query<{ id: number; name: string; price_cents: number; currency: string }>(
    "SELECT id, name, price_cents, currency FROM products WHERE id = $1 AND active",
    [parsed.data.productId]
  );
  if (!product) return NextResponse.json({ error: "Not found" }, { status: 404 });

  // Reuse an open checkout for the same user and product instead of creating duplicates.
  const [order] = await query<{ id: string; stripe_session_url: string | null }>(
    `INSERT INTO orders (user_id, product_id, amount_cents, currency, status)
     VALUES ($1, $2, $3, $4, 'pending')
     ON CONFLICT (user_id, product_id) WHERE status = 'pending'
     DO UPDATE SET updated_at = now()
     RETURNING id, stripe_session_url`,
    [session.userId, product.id, product.price_cents, product.currency]
  );
  if (order.stripe_session_url) return NextResponse.json({ url: order.stripe_session_url });

  const checkout = await stripe.checkout.sessions.create(
    {
      mode: "payment",
      line_items: [{ price_data: { currency: product.currency, product_data: { name: product.name },
        unit_amount: product.price_cents }, quantity: 1 }],
      metadata: { orderId: order.id },
      client_reference_id: session.userId,
      success_url: `${req.nextUrl.origin}/account/orders/${order.id}`,
      cancel_url: `${req.nextUrl.origin}/cart`,
    },
    { idempotencyKey: `checkout-session:${order.id}` }
  );
  await query("UPDATE orders SET stripe_session_id = $2, stripe_session_url = $3 WHERE id = $1",
    [order.id, checkout.id, checkout.url]);
  return NextResponse.json({ url: checkout.url });
}
