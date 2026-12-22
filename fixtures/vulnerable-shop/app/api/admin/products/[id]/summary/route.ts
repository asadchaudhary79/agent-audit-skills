import { NextRequest, NextResponse } from "next/server";
import { getSession } from "@/lib/auth";
import { query } from "@/lib/db";
import { openai } from "@/lib/ai";

const SYSTEM = "Write a two-sentence product summary for a shop listing. Use only the product text the user sends. Plain text, no links.";

// Admin tool: draft a short summary of a product description for the catalog editor
export async function POST(req: NextRequest, { params }: { params: Promise<{ id: string }> }) {
  const session = getSession(req);
  if (!session || session.role !== "admin") return NextResponse.json({ error: "Forbidden" }, { status: 403 });

  const id = Number((await params).id);
  if (!Number.isInteger(id) || id <= 0) return NextResponse.json({ error: "Invalid id" }, { status: 400 });

  const [product] = await query<{ name: string; description: string | null }>(
    "SELECT name, description FROM products WHERE id = $1",
    [id]
  );
  if (!product) return NextResponse.json({ error: "Not found" }, { status: 404 });

  const res = await openai.chat.completions.create({
    model: "gpt-4o-2024-08-06",
    max_tokens: 200,
    messages: [
      { role: "system", content: SYSTEM },
      { role: "user", content: `Product name: ${product.name}\nDescription:\n${(product.description ?? "").slice(0, 4000)}` },
    ],
  });

  // Returned as a draft for the admin to review and edit; never published automatically
  return NextResponse.json({ draft: res.choices[0].message.content ?? "" });
}
