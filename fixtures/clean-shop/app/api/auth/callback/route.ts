import { NextRequest, NextResponse } from "next/server";

function safeNext(value: string | null): string {
  if (!value || !value.startsWith("/") || value.startsWith("//") || value.includes("\\")) return "/";
  return value;
}

export async function GET(req: NextRequest) {
  const target = safeNext(req.nextUrl.searchParams.get("next"));
  return NextResponse.redirect(new URL(target, req.nextUrl.origin));
}
