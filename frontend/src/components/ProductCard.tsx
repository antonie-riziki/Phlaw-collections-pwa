import { Heart, ShoppingCart } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { ksh } from "../lib/api";
import { useAdd, useStore } from "../lib/store";
import type { Card } from "../lib/types";
import { Stars } from "./ui";

export function Price({ price, previous, big }: { price: number; previous: number | null; big?: boolean }) {
  return (
    <p className="flex flex-wrap items-baseline gap-x-2">
      <span className={`font-display font-bold text-ink ${big ? "text-3xl" : "text-base"}`}>{ksh(price)}</span>
      {previous && <span className={`text-muted line-through ${big ? "text-base" : "text-xs"}`}><span className="sr-only">Was </span>{ksh(previous)}</span>}
    </p>
  );
}

export default function ProductCard({ p }: { p: Card }) {
  const { wishlist, toggleWish } = useStore();
  const { add, pending } = useAdd();
  const navigate = useNavigate();
  const wished = wishlist.includes(p.id);
  const out = p.status === "out";

  return (
    <article className="panel group relative flex h-full flex-col overflow-hidden transition-shadow hover:shadow-[0_8px_24px_-12px_rgba(0,0,0,.28)]">
      <Link to={`/product/${p.slug}`} className="block">
        <img src={p.image} alt="" loading="lazy" width={400} height={400}
          className={`aspect-square w-full object-cover ${out ? "opacity-50" : ""}`} />
      </Link>
      {p.discount_percent > 0 && (
        <span className="slant absolute top-2 left-0 bg-brand py-0.5 pr-4 pl-3 text-xs font-semibold text-white">-{p.discount_percent}%</span>
      )}
      <button onClick={() => toggleWish(p.id)} aria-pressed={wished}
        aria-label={`${wished ? "Remove" : "Save"} ${p.name} ${wished ? "from" : "to"} wishlist`}
        className="absolute top-1.5 right-1.5 grid size-10 place-items-center rounded-full bg-white/90">
        <Heart size={18} className={wished ? "fill-brand text-brand" : "text-ink"} />
      </button>
      <div className="flex flex-1 flex-col gap-1 p-3">
        <Link to={`/product/${p.slug}`} className="line-clamp-2 min-h-[2.5em] text-sm leading-tight font-medium text-ink hover:text-brand">{p.name}</Link>
        <Stars value={p.rating} count={p.review_count} />
        <Price price={p.price} previous={p.previous_price} />
        <p className={`text-xs font-medium ${out ? "text-muted" : p.status === "low" ? "text-brand" : "text-good"}`}>
          {out ? "Out of stock" : p.status === "low" ? `Only ${p.stock} left` : "In stock"}
        </p>
        <button className="btn-line btn-sm mt-auto w-full" disabled={out || pending}
          onClick={() => p.quick_variant_id ? add(p.quick_variant_id).catch(() => {}) : navigate(`/product/${p.slug}`)}>
          {p.quick_variant_id ? <><ShoppingCart size={15} aria-hidden /> Add to cart</> : "Choose options"}
        </button>
      </div>
    </article>
  );
}

export const Grid = ({ products, cols = "lg:grid-cols-5" }: { products: Card[]; cols?: string }) => (
  <div className={`grid grid-cols-2 gap-3 md:grid-cols-3 ${cols}`}>{products.map((p) => <ProductCard key={p.id} p={p} />)}</div>
);

export const Rail = ({ products }: { products: Card[] }) => (
  <div className="rail">{products.map((p) => <div key={p.id} className="w-44 sm:w-56"><ProductCard p={p} /></div>)}</div>
);
