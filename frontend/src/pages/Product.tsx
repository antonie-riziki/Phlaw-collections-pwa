import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Heart, Ruler, Truck } from "lucide-react";
import { useEffect, useState, type FormEvent, type MouseEvent } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Price, Rail } from "../components/ProductCard";
import { Countdown, ErrorState, Loading, Modal, Stars } from "../components/ui";
import { api, day, ksh } from "../lib/api";
import { useAdd, useStore } from "../lib/store";
import type { Card, Detail } from "../lib/types";

const CHARTS: Record<string, [string[], string[][]]> = {
  women: [["Size", "Bust (cm)", "Waist (cm)", "Hips (cm)"], [["S", "84-89", "66-71", "90-95"], ["M", "90-95", "72-77", "96-101"], ["L", "96-102", "78-84", "102-108"], ["XL", "103-110", "85-92", "109-116"], ["XXL", "111-118", "93-100", "117-124"], ["28", "—", "71", "94"], ["30", "—", "76", "99"], ["32", "—", "81", "104"], ["34", "—", "86", "109"], ["36", "—", "91", "114"]]],
  men: [["Size", "Chest (cm)", "Waist (cm)"], [["S", "88-94", "73-79"], ["M", "95-101", "80-86"], ["L", "102-108", "87-93"], ["XL", "109-116", "94-101"], ["XXL", "117-124", "102-110"], ["28", "—", "71"], ["30", "—", "76"], ["32", "—", "81"], ["34", "—", "86"], ["36", "—", "91"]]],
  kids: [["Size", "Height (cm)", "Chest (cm)"], [["3-4 yrs", "98-104", "55-57"], ["5-6 yrs", "110-116", "59-61"], ["7-8 yrs", "122-128", "63-66"], ["9-10 yrs", "134-140", "69-72"]]],
  baby: [["Size", "Height (cm)", "Weight (kg)"], [["0-3 m", "up to 62", "up to 6"], ["3-6 m", "62-68", "6-8"], ["6-12 m", "68-80", "8-10"], ["12-18 m", "80-86", "10-12"]]],
  shoes: [["EU size", "UK size", "Foot length (cm)"], [["26", "8 child", "16.5"], ["28", "10 child", "17.8"], ["30", "11.5 child", "19"], ["32", "13 child", "20.5"], ["34", "2", "21.8"], ["36", "3.5", "23"], ["37", "4", "23.5"], ["38", "5", "24"], ["39", "6", "25"], ["40", "6.5", "25.5"], ["41", "7", "26"], ["42", "8", "27"], ["43", "9", "27.5"], ["44", "10", "28"]]],
};

function Gallery({ product, colour }: { product: Detail; colour: string }) {
  // Photos of the chosen colour first, followed by general shots.
  const images = [...product.images.filter((i) => colour && i.colour === colour), ...product.images.filter((i) => !i.colour),
    ...(colour ? [] : product.images.filter((i) => i.colour))];
  const [at, setAt] = useState(0);
  const [origin, setOrigin] = useState("50% 50%");
  const [hover, setHover] = useState(false);
  const [zoom, setZoom] = useState(false);
  useEffect(() => setAt(0), [colour, product.id]);
  const current = images[at] ?? images[0];
  const move = (e: MouseEvent) => {
    const r = e.currentTarget.getBoundingClientRect();
    setOrigin(`${((e.clientX - r.left) / r.width) * 100}% ${((e.clientY - r.top) / r.height) * 100}%`);
  };
  return (
    <div>
      <button className="panel block w-full cursor-zoom-in overflow-hidden" onMouseMove={move} onMouseEnter={() => setHover(true)} onMouseLeave={() => setHover(false)}
        onClick={() => setZoom(true)} aria-label="Enlarge image">
        <img src={current.url} alt={current.alt} className="aspect-square w-full object-cover transition-transform duration-150"
          style={{ transformOrigin: origin, transform: hover && matchMedia("(hover: hover)").matches ? "scale(1.9)" : undefined }} />
      </button>
      <div className="mt-2 flex gap-2 overflow-x-auto">
        {images.map((i, n) => (
          <button key={i.url} onClick={() => setAt(n)} aria-label={`Show image ${n + 1}`} aria-current={n === at}
            className={`w-18 shrink-0 overflow-hidden rounded-lg border-2 ${n === at ? "border-ink" : "border-line"}`}>
            <img src={i.url} alt="" className="aspect-square" />
          </button>
        ))}
      </div>
      <Modal open={zoom} onClose={() => setZoom(false)} title={product.name}>
        <div className="max-h-[70vh] overflow-auto"><img src={current.url} alt={current.alt} className="w-[180%] max-w-none sm:w-full" /></div>
      </Modal>
    </div>
  );
}

function ReviewForm({ slug }: { slug: string }) {
  const { user, notify } = useStore();
  const client = useQueryClient();
  const [rating, setRating] = useState(5);
  const [comment, setComment] = useState("");
  if (!user) return <p className="text-sm text-muted"><Link className="link" to="/account">Sign in</Link> to review items you have received.</p>;
  const submit = async (e: FormEvent) => {
    e.preventDefault();
    try {
      await api(`products/${slug}/reviews/`, "POST", { rating, comment });
      notify("Review published"); setComment("");
      client.invalidateQueries({ queryKey: ["product", slug] });
    } catch (err) { notify((err as Error).message, true); }
  };
  return (
    <form onSubmit={submit} className="flex flex-col gap-2 sm:flex-row">
      <select aria-label="Rating" className="field sm:!w-32" value={rating} onChange={(e) => setRating(Number(e.target.value))}>
        {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{n} stars</option>)}
      </select>
      <input aria-label="Your review" className="field" maxLength={600} placeholder="How was it?" value={comment} onChange={(e) => setComment(e.target.value)} />
      <button className="btn-black">Post review</button>
    </form>
  );
}

function Together({ product, others }: { product: Detail; others: Card[] }) {
  const { add } = useAdd();
  const navigate = useNavigate();
  const ready = others.filter((o) => o.quick_variant_id);
  return (
    <section className="panel p-4">
      <h2 className="mb-3">Frequently bought together</h2>
      <div className="flex flex-wrap items-center gap-3">
        {[product, ...others].map((p, i) => (
          <div key={p.id} className="flex items-center gap-3">
            {i > 0 && <span aria-hidden className="text-2xl text-muted">+</span>}
            <Link to={`/product/${p.slug}`} className="w-28"><img src={p.image} alt="" className="rounded-lg" /><p className="line-clamp-2 text-xs">{p.name}</p><p className="text-sm font-semibold">{ksh(p.price)}</p></Link>
          </div>
        ))}
        {ready.length > 0 && (
          <button className="btn-line" onClick={async () => { try { for (const o of ready) await add(o.quick_variant_id!); navigate("/cart"); } catch { /* reported by the cart */ } }}>
            Add {ready.length === 1 ? "the extra item" : `${ready.length} extras`} to cart
          </button>
        )}
      </div>
    </section>
  );
}

export default function Product() {
  const { slug = "" } = useParams();
  const query = useQuery({ queryKey: ["product", slug], queryFn: () => api<Detail>(`products/${slug}/`) });
  const { add, pending } = useAdd();
  const { wishlist, toggleWish, notify } = useStore();
  const navigate = useNavigate();
  const [colour, setColour] = useState("");
  const [size, setSize] = useState("");
  const [qty, setQty] = useState(1);
  const [chart, setChart] = useState(false);
  const product = query.data;

  useEffect(() => {
    if (!product) return;
    document.title = `${product.name} | Phlaw Collections`;
    const first = product.variants.find((v) => v.available) ?? product.variants[0];
    setColour(first?.colour ?? "");
    setSize(new Set(product.variants.map((v) => v.size)).size === 1 ? first?.size ?? "" : "");
    setQty(1);
  }, [product?.id]);

  if (query.error) return <ErrorState error={query.error} retry={() => query.refetch()} />;
  if (!product) return <Loading />;

  const colours = [...new Set(product.variants.map((v) => v.colour).filter(Boolean))];
  const sizes = [...new Set(product.variants.map((v) => v.size).filter(Boolean))];
  const variant = product.variants.find((v) => v.colour === colour && v.size === size);
  const soldOut = !product.variants.some((v) => v.available);
  const price = variant?.price_override && !product.flash_ends_at ? variant.price_override : product.price;
  const max = Math.min(variant?.available ?? 1, 20);

  const buy = async (then?: string) => {
    if (!variant) return notify("Choose a size first", true);
    try { await add(variant.id, qty); if (then) navigate(then); } catch { /* reported by the cart */ }
  };
  const option = (label: string, on: boolean, available: boolean, pick: () => void) => (
    <button key={label} onClick={pick} disabled={!available} aria-pressed={on}
      className={`min-h-11 min-w-11 rounded-md border px-3 text-sm ${on ? "border-ink bg-ink text-white" : "border-line bg-white"} disabled:text-muted disabled:line-through`}>
      {label}
    </button>
  );
  const actions = (
    <>
      <button className="btn-line flex-1" disabled={soldOut || pending} onClick={() => buy()}>Add to cart</button>
      <button className="btn-red flex-1" disabled={soldOut || pending} onClick={() => buy("/checkout")}>Buy now</button>
    </>
  );

  return (
    <div className="space-y-8 pb-16 lg:pb-0">
      <nav aria-label="Breadcrumb" className="text-sm text-muted">
        <Link to="/" className="hover:text-ink">Home</Link>
        {product.parent && <> / <Link className="hover:text-ink" to={`/shop?category=${product.parent.slug}`}>{product.parent.name}</Link></>}
        {" / "}<Link className="hover:text-ink" to={`/shop?category=${product.category.slug}`}>{product.category.name}</Link>
      </nav>

      <div className="grid gap-6 lg:grid-cols-2 lg:gap-10">
        <Gallery product={product} colour={colour} />
        <div className="space-y-4">
          <div>
            <h1>{product.name}</h1>
            <a href="#reviews" className="mt-1 inline-block"><Stars value={product.rating} count={product.review_count} /></a>
          </div>
          <div>
            <Price price={price} previous={product.previous_price} big />
            {product.discount_percent > 0 && <p className="font-semibold text-brand">You save {ksh(product.previous_price! - price)} ({product.discount_percent}% off)</p>}
            {product.flash_ends_at && <p className="text-sm">Flash price. <Countdown to={product.flash_ends_at} /></p>}
          </div>

          {colours.length > 0 && (
            <fieldset>
              <legend className="mb-1 text-sm font-semibold text-ink">Colour: {colour}</legend>
              <div className="flex flex-wrap gap-2">
                {colours.map((c) => option(c, c === colour, product.variants.some((v) => v.colour === c && v.available), () => {
                  setColour(c);
                  if (!product.variants.some((v) => v.colour === c && v.size === size && v.available) && sizes.length > 1) setSize("");
                  setQty(1);
                }))}
              </div>
            </fieldset>
          )}
          {sizes.length > 0 && (
            <fieldset>
              <legend className="mb-1 text-sm font-semibold text-ink">Size{size && `: ${size}`}</legend>
              <div className="flex flex-wrap gap-2">
                {sizes.map((s) => option(s, s === size, product.variants.some((v) => v.size === s && v.colour === colour && v.available), () => { setSize(s); setQty(1); }))}
              </div>
              {CHARTS[product.size_chart] && <button className="link mt-2 inline-flex items-center gap-1 text-sm" onClick={() => setChart(true)}><Ruler size={15} /> Size chart</button>}
            </fieldset>
          )}

          <p className={`font-semibold ${soldOut || (variant && !variant.available) ? "text-brand" : "text-good"}`} aria-live="polite">
            {soldOut ? "Out of stock" : !variant ? "Choose a size to see availability" : !variant.available ? "This option is out of stock"
              : variant.available <= 5 ? `Only ${variant.available} left` : "In stock"}
          </p>

          <div className="flex items-center gap-3">
            <div className="flex items-center rounded-md border border-line bg-white">
              <button className="size-11 text-lg" aria-label="Decrease quantity" disabled={qty <= 1} onClick={() => setQty(qty - 1)}>−</button>
              <output className="w-8 text-center font-semibold" aria-label="Quantity">{qty}</output>
              <button className="size-11 text-lg" aria-label="Increase quantity" disabled={qty >= max} onClick={() => setQty(qty + 1)}>+</button>
            </div>
            <button className="btn-line" aria-pressed={wishlist.includes(product.id)} onClick={() => toggleWish(product.id)}>
              <Heart size={17} className={wishlist.includes(product.id) ? "fill-brand text-brand" : ""} />{wishlist.includes(product.id) ? "Saved" : "Save"}
            </button>
          </div>
          <div className="hidden gap-3 lg:flex">{actions}</div>

          <div className="panel p-3 text-sm">
            <p className="mb-1 flex items-center gap-2 font-semibold text-ink"><Truck size={17} /> Estimated delivery</p>
            {product.delivery.map((d) => <p key={d.zone} className="flex justify-between gap-3"><span>{d.zone}: {d.eta}</span><span className="font-medium">{ksh(d.fee)}</span></p>)}
            <Link to="/help" className="link mt-1 inline-block">All delivery areas and returns</Link>
          </div>
        </div>
      </div>

      <div className="fixed inset-x-0 bottom-14 z-20 flex gap-2 border-t border-line bg-white p-2 lg:hidden">{actions}</div>

      <div className="grid gap-4 lg:grid-cols-2">
        <section className="panel p-4">
          <h2 className="mb-2">Description</h2>
          <p className="max-w-prose">{product.description}</p>
        </section>
        <section className="panel p-4">
          <h2 className="mb-2">Specifications</h2>
          <dl className="text-sm">
            {Object.entries({ ...product.specifications, Brand: product.brand, SKU: product.sku }).map(([k, v]) => (
              <div key={k} className="flex justify-between gap-4 border-b border-line py-1.5"><dt className="text-muted">{k}</dt><dd className="text-right font-medium">{v}</dd></div>
            ))}
          </dl>
        </section>
      </div>

      {product.together.length > 0 && <Together product={product} others={product.together} />}

      <section id="reviews" className="panel scroll-mt-48 space-y-3 p-4">
        <h2>Customer reviews</h2>
        {product.reviews.length === 0 && <p className="text-muted">No reviews yet.</p>}
        {product.reviews.map((r) => (
          <div key={r.id} className="border-b border-line pb-3">
            <p className="flex flex-wrap items-center gap-2 text-sm"><Stars value={r.rating} /><strong>{r.name}</strong><span className="text-muted">{day(r.created_at)}{r.is_mock && " (sample review)"}</span></p>
            <p>{r.comment}</p>
          </div>
        ))}
        <ReviewForm slug={slug} />
      </section>

      <section><h2 className="mb-3">Related products</h2><Rail products={product.related} /></section>

      <Modal open={chart} onClose={() => setChart(false)} title="Size chart">
        {CHARTS[product.size_chart] && (
          <table className="w-full text-left text-sm">
            <thead><tr>{CHARTS[product.size_chart][0].map((h) => <th key={h} className="border-b-2 border-ink py-2">{h}</th>)}</tr></thead>
            <tbody>{CHARTS[product.size_chart][1].filter((row) => sizes.includes(row[0])).map((row) => <tr key={row[0]}>{row.map((c, i) => <td key={i} className="border-b border-line py-2">{c}</td>)}</tr>)}</tbody>
          </table>
        )}
        <p className="mt-3 text-sm text-muted">General guide. If you are between sizes, choose the larger one.</p>
      </Modal>
    </div>
  );
}
