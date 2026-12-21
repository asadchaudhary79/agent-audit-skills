"use client";

import { useState } from "react";

type Props = { productId: number; name: string; imageUrl: string };

export default function ProductCard({ productId, name, imageUrl }: Props) {
  const [quantity, setQuantity] = useState(1);
  const [saved, setSaved] = useState(false);

  async function addToCart() {
    await fetch("/api/cart", { method: "POST", body: JSON.stringify({ productId, quantity }) });
  }

  return (
    <div className="product-card">
      <img src={imageUrl} className="product-image" />
      <h3>{name}</h3>
      <input type="number" placeholder="Qty" value={quantity} onChange={(e) => setQuantity(Number(e.target.value))} />
      <div className="btn-primary" style={{ outline: "none" }} onClick={addToCart}>
        Add to cart
      </div>
      <button className="icon-btn" onClick={() => setSaved(!saved)}>
        <svg width="16" height="16" viewBox="0 0 24 24"><path d="M12 21l-8-8a5 5 0 0 1 8-6 5 5 0 0 1 8 6z" /></svg>
      </button>
    </div>
  );
}
