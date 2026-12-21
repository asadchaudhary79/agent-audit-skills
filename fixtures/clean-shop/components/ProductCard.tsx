"use client";

import { useId, useState } from "react";

type Props = { productId: number; name: string; imageUrl: string };

export default function ProductCard({ productId, name, imageUrl }: Props) {
  const qtyId = useId();
  const [quantity, setQuantity] = useState(1);
  const [saved, setSaved] = useState(false);
  const [status, setStatus] = useState("");

  async function addToCart() {
    const res = await fetch("/api/cart", { method: "POST", body: JSON.stringify({ productId, quantity }) });
    setStatus(res.ok ? `${name} added to cart` : "Could not add to cart. Please try again.");
  }

  return (
    <article className="product-card" aria-labelledby={`${qtyId}-title`}>
      <img src={imageUrl} alt={name} width={320} height={240} className="product-image" />
      <h3 id={`${qtyId}-title`}>{name}</h3>
      <label htmlFor={qtyId}>Quantity</label>
      <input id={qtyId} type="number" min={1} max={10} value={quantity} onChange={(e) => setQuantity(Number(e.target.value))} />
      <button type="button" className="btn-primary" onClick={addToCart}>
        Add to cart
      </button>
      <button type="button" className="icon-btn" aria-label={saved ? `Remove ${name} from wishlist` : `Save ${name} to wishlist`} aria-pressed={saved} onClick={() => setSaved(!saved)}>
        <svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 21l-8-8a5 5 0 0 1 8-6 5 5 0 0 1 8 6z" /></svg>
      </button>
      <p role="status" aria-live="polite">{status}</p>
    </article>
  );
}
