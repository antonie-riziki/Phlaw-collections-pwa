import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { api } from "../lib/api";
import { useShop, useStore } from "../lib/store";

export function Newsletter() {
  const [email, setEmail] = useState("");
  const [busy, setBusy] = useState(false);
  const { notify } = useStore();
  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try { notify((await api("newsletter/", "POST", { email })).message); setEmail(""); }
    catch (err) { notify((err as Error).message, true); }
    finally { setBusy(false); }
  };
  return (
    <section className="panel flex flex-col gap-4 p-5 md:flex-row md:items-center md:justify-between">
      <div>
        <h2>Get deals by email</h2>
        <p className="text-muted">New arrivals and offers, no more than twice a month.</p>
      </div>
      <form onSubmit={submit} className="flex w-full gap-2 md:max-w-md">
        <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" aria-label="Email address" className="field" />
        <button className="btn-black" disabled={busy}>Subscribe</button>
      </form>
    </section>
  );
}

export default function Footer() {
  const shop = useShop();
  const groups: [string, [string, string][]][] = [
    ["Shop", shop.data?.categories.slice(0, 6).map((c) => [c.name, `/shop?category=${c.slug}`]) ?? []],
    ["Rooms", shop.data?.rooms.map((r) => [r.name, `/rooms/${r.slug}`]) ?? []],
    ["Help", [["Track an order", "/track"], ["Delivery and returns", "/help"], ["Contact us", "/help#contact"], ["Your account", "/account"], ["Flash deals", "/shop?flag=flash"]]],
  ];
  return (
    <footer className="mt-12 bg-ink pb-24 text-white lg:pb-0">
      <div className="h-1.5 bg-brand" />
      <div className="wrap grid grid-cols-2 gap-8 py-10 md:grid-cols-4">
        <div className="col-span-2 md:col-span-1">
          <p className="font-display text-xl font-bold">Phlaw Collections</p>
          <p className="mt-1 text-sm text-white/75">Quality guaranteed. Household goods, clothing and everyday essentials, delivered across Kenya.</p>
          {shop.data && <a href={`tel:${shop.data.support.phone}`} className="mt-3 inline-block font-semibold">{shop.data.support.phone}</a>}
        </div>
        {groups.map(([title, links]) => (
          <div key={title}>
            <p className="mb-2 font-display font-bold">{title}</p>
            <ul>{links.map(([label, to]) => <li key={to}><Link to={to} className="block py-1 text-sm text-white/75 hover:text-white">{label}</Link></li>)}</ul>
          </div>
        ))}
      </div>
      <p className="wrap border-t border-white/15 py-4 text-xs text-white/70">
        © {new Date().getFullYear()} Phlaw Collections. Prototype: products, prices, reviews and orders are demonstration data, and online payments are simulated.
      </p>
    </footer>
  );
}
