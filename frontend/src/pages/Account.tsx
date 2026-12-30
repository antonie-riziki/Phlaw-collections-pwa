import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState, type FormEvent } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { Empty, Field, Loading } from "../components/ui";
import { api, day, ksh } from "../lib/api";
import { useShop, useStore } from "../lib/store";
import { useCounties } from "./Cart";

const values = (e: FormEvent<HTMLFormElement>) => { e.preventDefault(); return Object.fromEntries(new FormData(e.currentTarget)) as Record<string, string>; };

function Auth() {
  const [mode, setMode] = useState<"login" | "register" | "forgot">("login");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const { setUser, notify } = useStore();
  const title = { login: "Sign in", register: "Create an account", forgot: "Reset your password" }[mode];
  const submit = async (e: FormEvent<HTMLFormElement>) => {
    const body = values(e);
    setError(""); setBusy(true);
    try {
      const r = await api(`auth/${mode === "forgot" ? "reset" : mode}/`, "POST", body);
      if (mode === "forgot") notify(r.message); else setUser(r.user);
    } catch (err) { setError((err as Error).message); }
    finally { setBusy(false); }
  };
  return (
    <form key={mode} onSubmit={submit} className="panel mx-auto max-w-md space-y-3 p-5">
      <h1>{title}</h1>
      {mode === "register" && <Field label="Full name"><input name="name" className="field" required minLength={2} autoComplete="name" /></Field>}
      <Field label="Email"><input name="email" type="email" className="field" required autoComplete="email" /></Field>
      {mode === "register" && <Field label="Phone (optional)"><input name="phone" type="tel" className="field" autoComplete="tel" /></Field>}
      {mode !== "forgot" && <Field label="Password" hint={mode === "register" ? "At least 8 characters, not a common password" : undefined}>
        <input name="password" type="password" className="field" required autoComplete={mode === "login" ? "current-password" : "new-password"} /></Field>}
      {error && <p role="alert" className="text-sm font-semibold text-brand">{error}</p>}
      <button className="btn-red w-full" disabled={busy}>{mode === "forgot" ? "Send reset link" : title}</button>
      <div className="flex flex-wrap justify-between gap-2 text-sm">
        <button type="button" className="link" onClick={() => { setMode(mode === "register" ? "login" : "register"); setError(""); }}>{mode === "register" ? "I have an account" : "Create an account"}</button>
        {mode !== "forgot" ? <button type="button" className="link" onClick={() => setMode("forgot")}>Forgot password</button>
          : <button type="button" className="link" onClick={() => setMode("login")}>Back to sign in</button>}
      </div>
      <p className="text-sm text-muted">You can also <Link to="/track" className="link">track an order</Link> or check out without an account.</p>
    </form>
  );
}

function Orders() {
  const q = useQuery({ queryKey: ["orders", "mine"], queryFn: () => api<any[]>("orders/") });
  if (!q.data) return <Loading />;
  if (!q.data.length) return <Empty title="No orders yet" to="/shop" action="Start shopping">Orders you place while signed in show here.</Empty>;
  return (
    <ul className="panel divide-y divide-line">
      {q.data.map((o) => (
        <li key={o.reference}><Link to={`/orders/${o.reference}`} className="flex flex-wrap items-center justify-between gap-2 p-3 hover:bg-paper">
          <span><strong>{o.reference}</strong> <span className="text-sm text-muted">{day(o.created_at)}, {o.items.length} item{o.items.length > 1 ? "s" : ""}</span></span>
          <span className="text-sm font-semibold">{o.status_label}</span><span className="font-bold">{ksh(o.total)}</span>
        </Link></li>
      ))}
    </ul>
  );
}

function Addresses() {
  const q = useQuery({ queryKey: ["addresses"], queryFn: () => api<any[]>("account/addresses/") });
  const counties = useCounties();
  const client = useQueryClient();
  const { notify, user } = useStore();
  const [editing, setEditing] = useState<any>(null);
  const act = async (path: string, method: string, body: unknown, done: string) => {
    try { await api(path, method, body); await client.invalidateQueries({ queryKey: ["addresses"] }); notify(done); setEditing(null); }
    catch (e) { notify((e as Error).message, true); }
  };
  if (!q.data) return <Loading />;
  if (editing) {
    const input = (name: string, label: string, required = true) => <Field label={label}><input name={name} className="field" required={required} defaultValue={editing[name] ?? ""} /></Field>;
    return (
      <form className="panel grid gap-3 p-4 sm:grid-cols-2" onSubmit={(e) => {
        const body = { ...values(e), is_default: new FormData(e.currentTarget).has("is_default") };
        act(`account/addresses/${editing.id ? `${editing.id}/` : ""}`, editing.id ? "PATCH" : "POST", body, "Address saved");
      }}>
        {input("label", "Label (Home, Work)")}{input("name", "Recipient")}{input("phone", "Phone")}
        <Field label="County"><select name="county" className="field" required defaultValue={editing.county ?? ""}><option value="">Choose county</option>{counties.map((c) => <option key={c}>{c}</option>)}</select></Field>
        {input("town", "Town")}{input("estate", "Estate", false)}{input("address", "Delivery address")}{input("instructions", "Instructions", false)}
        <label className="flex items-center gap-2 text-sm"><input type="checkbox" name="is_default" defaultChecked={editing.is_default} className="accent-brand" /> Use by default</label>
        <div className="flex gap-2 sm:col-span-2"><button className="btn-red">Save address</button><button type="button" className="btn-line" onClick={() => setEditing(null)}>Cancel</button></div>
      </form>
    );
  }
  return (
    <div className="space-y-3">
      <button className="btn-black" onClick={() => setEditing({ name: user?.name, phone: user?.phone, label: "Home" })}>Add address</button>
      {!q.data.length && <p className="text-muted">No saved addresses yet.</p>}
      {q.data.map((a) => (
        <div key={a.id} className="panel flex flex-wrap items-center justify-between gap-2 p-3">
          <p className="text-sm"><strong>{a.label}</strong>{a.is_default && " (default)"}<br />{a.name}, {a.phone}<br />{a.address}, {a.town}, {a.county}</p>
          <div className="flex gap-3"><button className="link text-sm" onClick={() => setEditing(a)}>Edit</button>
            <button className="text-sm underline" onClick={() => confirm("Delete this address?") && act(`account/addresses/${a.id}/`, "DELETE", undefined, "Address deleted")}>Delete</button></div>
        </div>
      ))}
    </div>
  );
}

function ProfileForms() {
  const { user, setUser, notify } = useStore();
  const categories = useShop().data?.categories ?? [];
  const prefs = user!.preferences;
  const [favourites, setFavourites] = useState<string[]>(prefs.favourite_categories ?? []);
  const run = async (fn: () => Promise<void>) => { try { await fn(); } catch (e) { notify((e as Error).message, true); } };
  return (
    <div className="grid gap-4 md:grid-cols-2">
      <form className="panel space-y-3 p-4" onSubmit={(e) => {
        const v = values(e);
        run(async () => {
          const r = await api("auth/me/", "PATCH", { name: v.name, phone: v.phone, preferences: { favourite_categories: favourites, clothing_size: v.clothing_size, shoe_size: v.shoe_size, email_offers: "email_offers" in v, sms_updates: "sms_updates" in v } });
          setUser(r.user); notify("Profile saved");
        });
      }}>
        <h2>Profile and preferences</h2>
        <Field label="Name"><input name="name" className="field" defaultValue={user!.name} required /></Field>
        <Field label="Phone"><input name="phone" type="tel" className="field" defaultValue={user!.phone} /></Field>
        <div className="grid grid-cols-2 gap-3">
          <Field label="Clothing size"><input name="clothing_size" className="field" defaultValue={prefs.clothing_size ?? ""} /></Field>
          <Field label="Shoe size"><input name="shoe_size" className="field" defaultValue={prefs.shoe_size ?? ""} /></Field>
        </div>
        <p className="text-sm font-medium">Categories you shop most</p>
        <div className="flex flex-wrap gap-2">{categories.map((c) => {
          const on = favourites.includes(c.slug);
          return <button type="button" key={c.slug} aria-pressed={on} className={`chip ${on ? "border-ink bg-ink text-white" : ""}`} onClick={() => setFavourites(on ? favourites.filter((x) => x !== c.slug) : [...favourites, c.slug])}>{c.name}</button>;
        })}</div>
        <label className="flex gap-2 text-sm"><input type="checkbox" name="email_offers" defaultChecked={prefs.email_offers} className="accent-brand" /> Email me offers</label>
        <label className="flex gap-2 text-sm"><input type="checkbox" name="sms_updates" defaultChecked={prefs.sms_updates} className="accent-brand" /> SMS me order updates</label>
        <button className="btn-red">Save profile</button>
      </form>
      <form className="panel space-y-3 self-start p-4" onSubmit={(e) => {
        const v = values(e); const form = e.currentTarget;
        run(async () => { await api("auth/password/", "POST", v); notify("Password changed"); form.reset(); });
      }}>
        <h2>Security</h2>
        <Field label="Current password"><input name="current" type="password" className="field" required autoComplete="current-password" /></Field>
        <Field label="New password"><input name="password" type="password" className="field" required minLength={8} autoComplete="new-password" /></Field>
        <button className="btn-black">Change password</button>
      </form>
    </div>
  );
}

export default function Account() {
  const { user, userReady, setUser, notify } = useStore();
  const [params, setParams] = useSearchParams();
  const tab = params.get("tab") ?? "orders";
  useEffect(() => { document.title = "Your account | Phlaw Collections"; }, []);
  if (!userReady) return <Loading />;
  if (!user) return <Auth />;
  const signOut = async () => { try { await api("auth/logout/", "POST"); setUser(null); notify("Signed out"); } catch (e) { notify((e as Error).message, true); } };
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h1>Hello, {user.name.split(" ")[0]}</h1>
        <div className="flex gap-2">
          {user.is_staff && <Link to="/admin" className="btn-black">Store dashboard</Link>}
          <button className="btn-line" onClick={signOut}>Sign out</button>
        </div>
      </div>
      <div className="flex gap-2 overflow-x-auto">
        {[["orders", "Orders"], ["addresses", "Addresses"], ["profile", "Profile and security"]].map(([id, label]) => (
          <button key={id} aria-current={tab === id} className={`chip ${tab === id ? "border-ink bg-ink text-white" : ""}`} onClick={() => setParams({ tab: id })}>{label}</button>
        ))}
        <Link to="/wishlist" className="chip">Wishlist</Link>
      </div>
      {tab === "orders" ? <Orders /> : tab === "addresses" ? <Addresses /> : <ProfileForms />}
    </div>
  );
}

export function ResetPassword() {
  const [params] = useSearchParams();
  const { notify } = useStore();
  const navigate = useNavigate();
  const [error, setError] = useState("");
  return (
    <form className="panel mx-auto max-w-md space-y-3 p-5" onSubmit={async (e) => {
      const { password } = values(e);
      try { await api("auth/reset/confirm/", "POST", { uid: params.get("uid"), token: params.get("token"), password }); notify("Password updated. Sign in with it."); navigate("/account"); }
      catch (err) { setError((err as Error).message); }
    }}>
      <h1>Set a new password</h1>
      <Field label="New password"><input name="password" type="password" className="field" required minLength={8} autoComplete="new-password" /></Field>
      {error && <p role="alert" className="text-sm font-semibold text-brand">{error}</p>}
      <button className="btn-red w-full">Save password</button>
    </form>
  );
}
