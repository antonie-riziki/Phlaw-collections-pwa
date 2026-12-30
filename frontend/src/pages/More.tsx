import { useQuery } from "@tanstack/react-query";
import { useEffect, useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";
import { Grid } from "../components/ProductCard";
import { Empty, ErrorState, Field, Loading } from "../components/ui";
import { api, ksh } from "../lib/api";
import { useAdd, useShop, useStore } from "../lib/store";
import type { Card, Collection } from "../lib/types";

export function Categories() {
  const shop = useShop().data;
  const { hash } = useLocation();
  useEffect(() => { document.title = "Categories | Phlaw Collections"; }, []);
  useEffect(() => { if (hash && shop) document.querySelector(hash)?.scrollIntoView(); }, [hash, shop]);
  if (!shop) return <Loading />;
  return (
    <div className="space-y-6">
      <h1>All categories</h1>
      <div className="grid gap-3 md:grid-cols-2">
        {shop.categories.map((c) => (
          <section key={c.slug} className="panel flex gap-3 p-3">
            <img src={c.image} alt="" className="size-20 shrink-0 rounded-lg" />
            <div>
              <h2 className="text-lg"><Link to={`/shop?category=${c.slug}`}>{c.name}</Link></h2>
              <div className="mt-2 flex flex-wrap gap-1.5">{c.children.map((s) => <Link key={s.slug} to={`/shop?category=${s.slug}`} className="chip text-xs">{s.name}</Link>)}</div>
            </div>
          </section>
        ))}
      </div>
      <h2 id="rooms" className="scroll-mt-48">Shop by room</h2>
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-3">
        {shop.rooms.map((r) => <Link key={r.slug} to={`/rooms/${r.slug}`} className="panel overflow-hidden"><img src={r.image} alt="" className="aspect-[3/2] w-full object-cover" /><p className="p-3 font-semibold">{r.name}</p></Link>)}
      </div>
    </div>
  );
}

function BundleView({ slug }: { slug: string }) {
  const q = useQuery({ queryKey: ["collection", slug], queryFn: () => api<Collection>(`collections/${slug}/`) });
  const { add, pending } = useAdd();
  const navigate = useNavigate();
  if (q.error) return <ErrorState error={q.error} />;
  if (!q.data?.products) return <Loading />;
  const b = q.data;
  const items = b.products!;
  const full = items.reduce((s, p) => s + p.price, 0);
  const ready = items.filter((p) => p.quick_variant_id && p.status !== "out");
  const choose = items.filter((p) => !p.quick_variant_id);
  return (
    <div className="space-y-4">
      <h1>{b.name}</h1>
      <p className="text-muted">{b.description} Buy one of each and {b.bundle_percent}% comes off at checkout.</p>
      <div className="panel flex flex-wrap items-center justify-between gap-3 p-4">
        <p><span className="font-display text-2xl font-bold">{ksh(full - Math.floor(full * b.bundle_percent / 100))}</span> <span className="text-muted line-through">{ksh(full)}</span></p>
        <button className="btn-red" disabled={pending || !ready.length} onClick={async () => {
          try { for (const p of ready) await add(p.quick_variant_id!); if (!choose.length) navigate("/cart"); } catch { /* reported by the cart */ }
        }}>Add {ready.length === items.length ? "the whole set" : `${ready.length} of ${items.length} items`} to cart</button>
      </div>
      {choose.length > 0 && <p className="text-sm">Pick a colour or size yourself for: {choose.map((p, i) => <span key={p.id}>{i > 0 && ", "}<Link className="link" to={`/product/${p.slug}`}>{p.name}</Link></span>)}</p>}
      <Grid products={items} />
    </div>
  );
}

export function Bundles() {
  const { slug } = useParams();
  const home = useQuery({ queryKey: ["home"], queryFn: () => api("home/") });
  useEffect(() => { document.title = "Bundles | Phlaw Collections"; }, []);
  if (slug) return <BundleView slug={slug} />;
  if (!home.data) return <Loading />;
  return (
    <div className="space-y-4">
      <h1>Shopping bundles</h1>
      <div className="grid gap-3 md:grid-cols-2">
        {home.data.bundles.map((b: Collection) => (
          <Link key={b.slug} to={`/bundles/${b.slug}`} className="panel p-4 hover:border-ink">
            <div className="grid grid-cols-5 gap-1">{b.products?.map((p) => <img key={p.id} src={p.image} alt="" className="rounded" />)}</div>
            <h2 className="mt-3">{b.name}</h2><p className="text-muted">{b.description}</p><p className="font-semibold text-good">Save {b.bundle_percent}%</p>
          </Link>
        ))}
      </div>
    </div>
  );
}

export function Wishlist() {
  const { wishlist } = useStore();
  const q = useQuery({ queryKey: ["wish", wishlist.join()], enabled: wishlist.length > 0, queryFn: () => api<{ results: Card[] }>(`products/?page_size=48&ids=${wishlist.join()}`) });
  useEffect(() => { document.title = "Wishlist | Phlaw Collections"; }, []);
  return (
    <div className="space-y-4">
      <h1>Your wishlist</h1>
      {!wishlist.length ? <Empty title="Nothing saved yet" to="/shop" action="Find something">Tap the heart on a product to keep it here.</Empty>
        : q.error ? <ErrorState error={q.error} retry={() => q.refetch()} /> : !q.data ? <Loading /> : <Grid products={q.data.results} />}
    </div>
  );
}

export function Help() {
  const shop = useShop().data;
  const help = useQuery({ queryKey: ["help"], queryFn: () => api<{ topic: string; answer: string }[]>("help/") });
  const { notify } = useStore();
  const { hash } = useLocation();
  const [sending, setSending] = useState(false);
  useEffect(() => { document.title = "Delivery, returns and help | Phlaw Collections"; }, []);
  useEffect(() => { if (hash && shop) document.querySelector(hash)?.scrollIntoView(); }, [hash, shop]);
  const send = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = e.currentTarget;
    setSending(true);
    try { notify((await api("contact/", "POST", Object.fromEntries(new FormData(form)))).message); form.reset(); }
    catch (err) { notify((err as Error).message, true); }
    finally { setSending(false); }
  };
  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <h1>Delivery, returns and help</h1>
      <section className="panel overflow-x-auto p-4">
        <h2 className="mb-2">Delivery charges</h2>
        <table className="w-full min-w-md text-left text-sm">
          <thead><tr className="border-b-2 border-ink"><th className="py-2">Zone</th><th>Fee</th><th>Time</th><th>Free over</th></tr></thead>
          <tbody>{shop?.zones.map((z) => <tr key={z.name} className="border-b border-line align-top"><td className="py-2 pr-3"><strong>{z.name}</strong><br /><span className="text-muted">{z.counties.join(", ")}</span></td><td className="pr-3 whitespace-nowrap">{ksh(z.fee)}</td><td className="pr-3">{z.eta}</td><td className="whitespace-nowrap">{z.free_over ? ksh(z.free_over) : "—"}</td></tr>)}</tbody>
        </table>
      </section>
      {help.data?.map((h) => <details key={h.topic} className="panel p-4"><summary className="font-semibold">{h.topic}</summary><p className="mt-2">{h.answer}</p></details>)}
      <form id="contact" onSubmit={send} className="panel scroll-mt-48 space-y-3 p-4">
        <h2>Contact us</h2>
        <Field label="Your name"><input name="name" className="field" required maxLength={100} /></Field>
        <Field label="Phone or email"><input name="contact" className="field" required maxLength={120} /></Field>
        <Field label="Message"><textarea name="body" className="field py-2" rows={4} required maxLength={1000} /></Field>
        <button className="btn-red" disabled={sending}>Send message</button>
      </form>
    </div>
  );
}
