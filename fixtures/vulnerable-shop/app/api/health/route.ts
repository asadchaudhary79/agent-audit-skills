import { NextResponse } from "next/server";

// Public liveness probe for the load balancer. Intentionally unauthenticated; returns no data.
export async function GET() {
  return NextResponse.json({ ok: true });
}
