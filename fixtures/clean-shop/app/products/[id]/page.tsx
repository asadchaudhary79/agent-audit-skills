import { notFound } from "next/navigation";
import { query } from "@/lib/db";

export default async function ProductPage({ params }: { params: Promise<{ id: string }> }) {
  const id = Number((await params).id);
  if (!Number.isInteger(id) || id <= 0) notFound();
  const [product] = await query("SELECT name, description, price_cents FROM products WHERE id = $1 AND active", [id]);
  if (!product) notFound();
  const reviews = await query("SELECT author_name, body FROM reviews WHERE product_id = $1 ORDER BY id DESC LIMIT 20", [id]);
  return (
    <main>
      <h1>{product.name}</h1>
      <p>{product.description}</p>
      <section>
        {reviews.map((r: { author_name: string; body: string }, i: number) => (
          <article key={i}>
            <strong>{r.author_name}</strong>
            <p>{r.body}</p>
          </article>
        ))}
      </section>
    </main>
  );
}
