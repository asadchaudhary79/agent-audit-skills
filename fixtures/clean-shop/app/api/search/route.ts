import { NextRequest, NextResponse } from "next/server";
import { query } from "@/lib/db";

const SORTS: Record<string, string> = { name: "name ASC", price: "price_cents ASC", newest: "id DESC" };

export async function GET(req: NextRequest) {
  const q = (req.nextUrl.searchParams.get("q") ?? "").slice(0, 100);
  const order = SORTS[req.nextUrl.searchParams.get("sort") ?? "name"] ?? SORTS.name;
  const pattern = "%" + q.replace(/[\\%_]/g, (c) => "\\" + c) + "%";
  const rows = await query(
    "SELECT id, name, price_cents FROM products WHERE name ILIKE $1 ORDER BY " + order + " LIMIT 50",
    [pattern]
  );
  return NextResponse.json(rows);
}
