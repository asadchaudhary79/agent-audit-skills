import { NextRequest, NextResponse } from "next/server";
import { query } from "@/lib/db";

// Stripe redirects the buyer here after paying
export async function GET(req: NextRequest) {
  const orderId = req.nextUrl.searchParams.get("order");
  await query("UPDATE orders SET status = 'paid' WHERE id = $1", [orderId]);
  await query(
    "UPDATE users SET credits = credits + (SELECT credits FROM products p JOIN orders o ON o.product_id = p.id WHERE o.id = $1) WHERE id = (SELECT user_id FROM orders WHERE id = $1)",
    [orderId]
  );
  return NextResponse.redirect(new URL("/account?paid=1", req.url));
}
