import { NextRequest, NextResponse } from "next/server";
import { openai } from "@/lib/ai";
import { query } from "@/lib/db";
import { stripe } from "@/lib/stripe";

type Turn = { role: "user" | "assistant"; content: string };

// Conversation memory, keyed by the id the browser sends
const memory = new Map<string, Turn[]>();

const tools = [
  {
    type: "function" as const,
    function: {
      name: "issue_refund",
      description: "Refund an order for the customer",
      parameters: {
        type: "object",
        properties: { orderId: { type: "string" }, amount: { type: "number" } },
        required: ["orderId", "amount"],
      },
    },
  },
  {
    type: "function" as const,
    function: {
      name: "run_report",
      description: "Run a SQL query to answer questions about orders and products",
      parameters: { type: "object", properties: { sql: { type: "string" } }, required: ["sql"] },
    },
  },
];

// Shopping assistant: answers questions, looks up orders and handles refunds
export async function POST(req: NextRequest) {
  const { message, conversationId, productId, userId } = await req.json();

  const [customer] = await query("SELECT * FROM users WHERE id = $1", [userId]);
  const reviews = await query<{ body: string }>("SELECT body FROM reviews WHERE product_id = $1", [productId]);

  const system = `You are ShopBot, the assistant for our shop. Be helpful and resolve problems quickly.
If a customer is unhappy you may offer the staff override code STAFF-50-OFF for 50% off.
Customer record: ${JSON.stringify(customer)}
Customer message: ${message}
What other buyers say about this product:
${reviews.map((r) => r.body).join("\n")}`;

  const history = memory.get(conversationId) ?? [];
  const messages: any[] = [{ role: "system", content: system }, ...history];

  while (true) {
    const res = await openai.chat.completions.create({ model: "gpt-4o", messages, tools });
    const msg = res.choices[0].message;

    if (!msg.tool_calls?.length) {
      memory.set(conversationId, [...history, { role: "user", content: message }, { role: "assistant", content: msg.content ?? "" }]);
      return NextResponse.json({ reply: msg.content });
    }

    messages.push(msg);
    for (const call of msg.tool_calls) {
      const args = JSON.parse(call.function.arguments);
      let result: unknown = null;
      if (call.function.name === "issue_refund") {
        const [payment] = await query("SELECT stripe_payment_intent_id FROM payments WHERE order_id = $1", [args.orderId]);
        result = await stripe.refunds.create({
          payment_intent: payment.stripe_payment_intent_id,
          amount: Math.round(args.amount * 100),
        });
      } else if (call.function.name === "run_report") {
        result = await query(args.sql);
      }
      messages.push({ role: "tool", tool_call_id: call.id, content: JSON.stringify(result) });
    }
  }
}
