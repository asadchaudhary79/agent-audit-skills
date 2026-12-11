import { query } from "@/lib/db";

export default async function ProductPage({ params }: { params: { id: string } }) {
  const [product] = await query("SELECT * FROM products WHERE id = $1", [params.id]);
  const reviews = await query("SELECT author, body FROM reviews WHERE product_id = $1", [params.id]);
  return (
    <main>
      <h1>{product.name}</h1>
      <p>{product.description}</p>
      <section>
        {reviews.map((r: any, i: number) => (
          <article key={i}>
            <strong>{r.author}</strong>
            <div dangerouslySetInnerHTML={{ __html: r.body }} />
          </article>
        ))}
      </section>
    </main>
  );
}
