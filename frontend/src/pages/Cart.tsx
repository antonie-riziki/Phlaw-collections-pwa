import { useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { Empty, ErrorState, Loading } from "../components/ui";
import { ksh, local } from "../lib/api";
import { useCart, useCartAction, useShop } from "../lib/store";
import type { Cart as CartType, CartLine } from "../lib/types";

export const useCounties = () => (useShop().data?.zones.flatMap((z) => z.counties) ?? []).slice().sort();

export function Totals({ cart }: { cart: CartType }) {
  const row = (label: string, value: string, className = "") => <div className={`flex justify-between gap-3 ${className}`}><dt>{label}</dt><dd>{value}</dd></div>;
  return (
    <dl className="space-y-1.5 text-sm">
      {row("Subtotal", ksh(cart.subtotal))}
      {cart.bundles.map((b) => <div key={b.name}>{row(`${b.name} bundle`, `−${ksh(b.amount)}`, "text-good")}</div>)}
      {cart.coupon_discount > 0 && row(`Code ${cart.coupon_code}`, `−${ksh(cart.coupon_discount)}`, "text-good")}
      {row("Delivery", !cart.delivery_known ? "Choose your county" : cart.delivery_fee ? ksh(cart.delivery_fee) : "Free")}
      {row(cart.delivery_known ? "Total" : "Total before delivery", ksh(cart.total), "border-t border-line pt-2 font-display text-lg font-bold text-ink")}
    </dl>
  );
}

function Line({ line, saved }: { line: CartLine; saved?: boolean }) {
  const action = useCartAction();
  const patch = (body: object, done?: string) => action.mutate({ path: `cart/items/${line.id}/`, method: "PATCH", body, done });
  const label = (o: { size: string; colour: string }) => [o.colour, o.size].filter(Boolean).join(", ");
  return (
    <li className="flex gap-3 p-3">
      <Link to={`/product/${line.slug}`} className="shrink-0"><img src={line.image} alt="" className="size-24 rounded-lg sm:size-28" /></Link>
      <div className="min-w-0 flex-1">
        <div className="flex justify-between gap-3">
          <Link to={`/product/${line.slug}`} className="font-medium text-ink">{line.name}</Link>
          <p className="font-display font-bold whitespace-nowrap">{ksh(line.total)}</p>
        </div>
        <p className="text-sm text-muted">{ksh(line.unit_price)} each</p>
        {!saved && line.quantity > line.available && <p role="alert" className="text-sm font-semibold text-brand">{line.available ? `Only ${line.available} left. Lower the quantity.` : "Out of stock. Remove or save for later."}</p>}
        <div className="mt-2 flex flex-wrap items-center gap-2">
          {line.options.length > 1 && (
            <select aria-label={`Option for ${line.name}`} className="field !min-h-9 !w-auto text-sm" value={line.variant_id} onChange={(e) => patch({ variant_id: Number(e.target.value) })}>
              {line.options.map((o) => <option key={o.id} value={o.id} disabled={!o.available && o.id !== line.variant_id}>{label(o)}{!o.available ? " (out of stock)" : ""}</option>)}
            </select>
          )}
          {!saved && (
            <select aria-label={`Quantity of ${line.name}`} className="field !min-h-9 !w-auto text-sm" value={line.quantity} onChange={(e) => patch({ quantity: Number(e.target.value) })}>
              {Array.from({ length: Math.max(Math.min(line.available, 20), line.quantity) }, (_, i) => <option key={i + 1} value={i + 1}>Qty {i + 1}</option>)}
            </select>
          )}
          <button className="link text-sm" onClick={() => patch({ saved_for_later: !saved }, saved ? "Moved to your cart" : "Saved for later")}>{saved ? "Move to cart" : "Save for later"}</button>
          <button className="text-sm text-muted underline" onClick={() => action.mutate({ path: `cart/items/${line.id}/`, method: "DELETE", done: "Removed" })}>Remove</button>
        </div>
      </div>
    </li>
  );
}

export function CouponForm({ cart }: { cart: CartType }) {
  const action = useCartAction();
  const [code, setCode] = useState("");
  const apply = (value: string, done: string) => action.mutate({ path: "cart/coupon/", method: "POST", body: { code: value }, done }, { onSuccess: () => setCode("") });
  return (
    <div>
      <form className="flex gap-2" onSubmit={(e: FormEvent) => { e.preventDefault(); if (code.trim()) apply(code, "Discount code applied"); }}>
        <input className="field uppercase" placeholder="Discount code" aria-label="Discount code" value={code} onChange={(e) => setCode(e.target.value)} />
        <button className="btn-line" disabled={action.isPending}>Apply</button>
      </form>
      {cart.entered_code && (
        <p className="mt-1 text-sm">{cart.coupon_message ?? `${cart.entered_code} applied.`} <button className="link" onClick={() => apply("", "Code removed")}>Remove code</button></p>
      )}
    </div>
  );
}

export default function Cart() {
  const [county, setCounty] = useState(() => local.get("phlaw.county", ""));
  const cart = useCart(county);
  const counties = useCounties();
  useEffect(() => { document.title = "Your cart | Phlaw Collections"; }, []);
  if (cart.error) return <ErrorState error={cart.error} retry={() => cart.refetch()} />;
  const data = cart.data;
  if (!data) return <Loading />;
  const blocked = data.items.some((l) => l.quantity > l.available);

  return (
    <div className="space-y-6">
      <h1>Your cart</h1>
      {data.items.length === 0 ? <Empty title="Your cart is empty" to="/shop" action="Start shopping">Items you add appear here.</Empty> : (
        <div className="grid items-start gap-5 lg:grid-cols-[1fr_22rem]">
          <ul className="panel divide-y divide-line">{data.items.map((l) => <Line key={l.id} line={l} />)}</ul>
          <aside className="panel space-y-4 p-4 lg:sticky lg:top-44">
            <h2>Order summary</h2>
            <label className="block text-sm font-medium">Deliver to
              <select className="field mt-1" value={county} onChange={(e) => { setCounty(e.target.value); local.set("phlaw.county", e.target.value); }}>
                <option value="">Choose county</option>{counties.map((c) => <option key={c}>{c}</option>)}
              </select>
            </label>
            {data.delivery_eta && <p className="text-sm text-muted">Arrives in {data.delivery_eta}.</p>}
            <CouponForm cart={data} />
            <Totals cart={data} />
            {blocked ? <p className="text-sm font-semibold text-brand">Fix the quantities above to check out.</p>
              : <Link to="/checkout" className="btn-red w-full">Go to checkout</Link>}
          </aside>
        </div>
      )}
      {data.saved.length > 0 && (
        <section><h2 className="mb-2">Saved for later</h2><ul className="panel divide-y divide-line">{data.saved.map((l) => <Line key={l.id} line={l} saved />)}</ul></section>
      )}
    </div>
  );
}
