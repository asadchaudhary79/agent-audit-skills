import { describe, expect, it } from "vitest";
import { POST } from "@/app/api/webhooks/stripe/route";
import { NextRequest } from "next/server";

describe("stripe webhook", () => {
  it("rejects unsigned events", async () => {
    const req = new NextRequest("https://shop.test/api/webhooks/stripe", { method: "POST", body: "{}" });
    expect((await POST(req)).status).toBe(400);
  });
});
