import { NextRequest, NextResponse } from "next/server";

// Display only. Fulfilment happens exclusively in the verified Stripe webhook.
export async function GET(req: NextRequest) {
  return NextResponse.redirect(new URL("/account/orders", req.url));
}
