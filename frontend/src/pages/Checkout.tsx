import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef, useState, type ChangeEvent, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Empty, Field, Loading } from "../components/ui";
import { api, ApiError, ksh, local } from "../lib/api";
import { useCart, useShop, useStore } from "../lib/store";
import { CouponForm, Totals, useCounties } from "./Cart";

const blank = { name: "", phone: "", email: "", address: "", county: "", town: "", estate: "", instructions: "" };
const newKey = () => (crypto.randomUUID?.() ?? `${Date.now()}-${Math.random().toString(36).slice(2)}`);

export default function Checkout() {
  const [form, setForm] = useState({ ...blank, county: local.get("phlaw.county", "") });
  const [method, setMethod] = useState("mpesa");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const key = useRef(newKey());
  const cart = useCart(form.county);
  const counties = useCounties();
  const shop = useShop().data;
  const { user, notify } = useStore();
  const client = useQueryClient();
  const navigate = useNavigate();
  const addresses = useQuery({ queryKey: ["addresses"], enabled: !!user, queryFn: () => api<any[]>("account/addresses/") });

  useEffect(() => { document.title = "Checkout | Phlaw Collections"; }, []);
  useEffect(() => {
    if (user) setForm((f) => ({ ...f, name: f.name || user.name, email: f.email || user.email, phone: f.phone || user.phone }));
  }, [user?.email]);

  const fill = (a: any) => setForm((f) => ({ ...f, ...Object.fromEntries(Object.keys(blank).filter((k) => k !== "email").map((k) => [k, a[k] ?? ""])) }));
  useEffect(() => { const a = addresses.data?.find((x) => x.is_default) ?? addresses.data?.[0]; if (a && !form.address) fill(a); }, [addresses.data]);

  const data = cart.data;
  if (!data) return <Loading />;
  if (!data.items.length && !busy) return <Empty title="Nothing to check out" to="/shop" action="Browse products">Your cart is empty.</Empty>;

  const codOk = data.cod_allowed && data.total <= (shop?.payments.cod_max ?? 0);
  const bind = (name: keyof typeof blank) => ({
    name, value: form[name], className: "field",
    onChange: (e: ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => setForm({ ...form, [name]: e.target.value }),
  });

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const order = await api("checkout/", "POST", { ...form, payment_method: method, idempotency_key: key.current, expected_total: data.total });
      local.set("phlaw.county", form.county);
      navigate(`/orders/${order.reference}`, { state: { placed: true } });
      client.invalidateQueries({ queryKey: ["cart"] });
    } catch (err) {
      const x = err as ApiError;
      setError(x.message);
      notify(x.message, true);
      if (x.status === 409) client.invalidateQueries({ queryKey: ["cart"] });
      setBusy(false);
    }
  };

  const methods = [
    ["mpesa", "M-Pesa", "Simulated in this prototype. No money moves."],
    ["card", "Card", "Simulated in this prototype. No card details are collected."],
    ["cod", "Cash on delivery", !form.county ? "Choose a county to check availability." : codOk ? "Pay when your order arrives." : `Not available here or above ${ksh(shop?.payments.cod_max ?? 0)}.`],
  ];

  return (
    <form onSubmit={submit} className="grid items-start gap-5 lg:grid-cols-[1fr_22rem]">
      <div className="space-y-5">
        <h1>Checkout</h1>
        {!user && <p className="text-sm">Checking out as a guest. <Link to="/account" className="link">Sign in</Link> to use saved addresses.</p>}
        <section className="panel p-4">
          <h2 className="mb-3">Delivery details</h2>
          {!!addresses.data?.length && (
            <div className="mb-3 flex flex-wrap gap-2">{addresses.data.map((a) => <button type="button" key={a.id} className="chip" onClick={() => fill(a)}>{a.label}: {a.town}</button>)}</div>
          )}
          <div className="grid gap-3 sm:grid-cols-2">
            <Field label="Full name"><input {...bind("name")} required minLength={2} autoComplete="name" /></Field>
            <Field label="Phone number" hint="For M-Pesa and the rider"><input {...bind("phone")} required type="tel" autoComplete="tel" placeholder="0712 345 678" /></Field>
            <Field label="Email (optional)" wide><input {...bind("email")} type="email" autoComplete="email" /></Field>
            <Field label="County"><select {...bind("county")} required><option value="">Choose county</option>{counties.map((c) => <option key={c}>{c}</option>)}</select></Field>
            <Field label="Town"><input {...bind("town")} required minLength={2} autoComplete="address-level2" /></Field>
            <Field label="Estate or neighbourhood"><input {...bind("estate")} /></Field>
            <Field label="Delivery address" hint="Street, building, house number"><input {...bind("address")} required minLength={3} autoComplete="street-address" /></Field>
            <Field label="Delivery instructions (optional)" wide><textarea {...bind("instructions")} className="field py-2" rows={2} maxLength={300} /></Field>
          </div>
        </section>
        <fieldset className="panel p-4">
          <legend className="sr-only">Payment method</legend>
          <h2 className="mb-3">Payment</h2>
          {methods.map(([value, label, note]) => (
            <label key={value} className={`mb-2 flex gap-3 rounded-lg border p-3 ${method === value ? "border-ink" : "border-line"}`}>
              <input type="radio" name="pay" value={value} checked={method === value} disabled={value === "cod" && !codOk} onChange={() => setMethod(value)} className="mt-1 accent-brand" />
              <span><span className="block font-semibold text-ink">{label}</span><span className="text-sm text-muted">{note}</span></span>
            </label>
          ))}
        </fieldset>
      </div>
      <aside className="panel space-y-4 p-4 lg:sticky lg:top-44">
        <h2>Your order</h2>
        <ul className="space-y-2">
          {data.items.map((l) => (
            <li key={l.id} className="flex gap-2 text-sm">
              <img src={l.image} alt="" className="size-12 rounded" />
              <span className="flex-1">{l.quantity} × {l.name}<span className="block text-muted">{[l.colour, l.size].filter(Boolean).join(", ")}</span></span>
              <span className="font-medium whitespace-nowrap">{ksh(l.total)}</span>
            </li>
          ))}
        </ul>
        <CouponForm cart={data} />
        <Totals cart={data} />
        {data.delivery_eta && <p className="text-sm text-muted">Arrives in {data.delivery_eta}.</p>}
        {error && <p role="alert" className="text-sm font-semibold text-brand">{error}</p>}
        <button className="btn-red w-full" disabled={busy || (method === "cod" && !codOk)}>{busy ? "Placing order…" : "Place order"}</button>
        <p className="text-xs text-muted">We hold your items for 15 minutes while you pay.</p>
      </aside>
    </form>
  );
}
