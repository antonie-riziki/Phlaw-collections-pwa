import { useQuery } from "@tanstack/react-query";
import { ChevronDown, Clock, Heart, Home, LayoutGrid, Search, ShoppingCart, TrendingUp, User } from "lucide-react";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link, NavLink, useLocation, useNavigate, useSearchParams } from "react-router-dom";
import { api, ksh, local } from "../lib/api";
import { useCart, useShop, useStore } from "../lib/store";
import type { Card } from "../lib/types";

function SearchBox() {
  const [params] = useSearchParams();
  const [q, setQ] = useState(params.get("q") ?? "");
  const [term, setTerm] = useState("");
  const [open, setOpen] = useState(false);
  const box = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();
  const location = useLocation();
  const shop = useShop();
  const recent = local.get<string[]>("phlaw.searches", []);

  useEffect(() => { const t = setTimeout(() => setTerm(q.trim()), 220); return () => clearTimeout(t); }, [q]);
  useEffect(() => { setOpen(false); setQ(params.get("q") ?? ""); }, [location.pathname, location.search]);

  const suggest = useQuery({
    queryKey: ["suggest", term], enabled: open && term.length > 1,
    queryFn: () => api<{ products: Card[]; categories: { name: string; slug: string }[]; corrected: string | null }>(`search/suggest/?q=${encodeURIComponent(term)}`),
  });

  const go = (value: string) => {
    const v = value.trim();
    if (!v) return;
    local.set("phlaw.searches", [v, ...recent.filter((r) => r !== v)].slice(0, 5));
    setOpen(false);
    navigate(`/shop?q=${encodeURIComponent(v)}`);
  };
  const submit = (e: FormEvent) => { e.preventDefault(); go(q); };
  const data = term.length > 1 ? suggest.data : undefined;

  return (
    <div ref={box} className="relative w-full"
      onBlur={(e) => !box.current?.contains(e.relatedTarget) && setOpen(false)}
      onKeyDown={(e) => e.key === "Escape" && setOpen(false)}>
      <form role="search" onSubmit={submit} className="flex overflow-hidden rounded-md border-2 border-ink bg-white focus-within:border-brand">
        <input type="search" value={q} onChange={(e) => { setQ(e.target.value); setOpen(true); }} onFocus={() => setOpen(true)}
          placeholder="Search sufuria, school shoes, towels" aria-label="Search products"
          className="min-h-10 min-w-0 flex-1 px-3 text-[15px] outline-none" />
        <button className="grid w-12 place-items-center bg-ink text-white" aria-label="Search"><Search size={18} /></button>
      </form>
      {open && (
        <div className="absolute inset-x-0 top-full z-40 mt-1 max-h-[70vh] overflow-y-auto rounded-xl border border-line bg-white p-2 shadow-xl">
          {!data && (
            <>
              {recent.map((r) => <button key={r} onClick={() => go(r)} className="flex w-full items-center gap-2 rounded px-2 py-2 text-left hover:bg-paper"><Clock size={15} className="text-muted" />{r}</button>)}
              <p className="mt-1 flex items-center gap-2 px-2 py-1 text-sm font-semibold text-ink"><TrendingUp size={15} /> Popular searches</p>
              <div className="flex flex-wrap gap-2 p-2">{shop.data?.popular_searches.map((s) => <button key={s} className="chip" onClick={() => go(s)}>{s}</button>)}</div>
            </>
          )}
          {data && (
            <>
              {data.corrected && <p className="px-2 py-1 text-sm text-muted">Showing matches for “{data.corrected}”</p>}
              {data.categories.map((c) => <Link key={c.slug} to={`/shop?category=${c.slug}`} className="block rounded px-2 py-2 font-medium hover:bg-paper">{c.name} (category)</Link>)}
              {data.products.map((p) => (
                <Link key={p.id} to={`/product/${p.slug}`} className="flex items-center gap-3 rounded px-2 py-1.5 hover:bg-paper">
                  <img src={p.image} alt="" className="size-11 rounded" />
                  <span className="min-w-0 flex-1 truncate text-sm">{p.name}</span>
                  <span className="text-sm font-semibold">{ksh(p.price)}</span>
                </Link>
              ))}
              {!data.products.length && !data.categories.length
                ? <p className="px-2 py-3 text-sm text-muted">Nothing matches “{term}”. Try a simpler word such as “pot” or “bag”.</p>
                : <button onClick={() => go(q)} className="link px-2 py-2 text-sm">See all results</button>}
            </>
          )}
        </div>
      )}
    </div>
  );
}

function CategoryBar() {
  const shop = useShop();
  const [open, setOpen] = useState<string | null>(null);
  const location = useLocation();
  useEffect(() => setOpen(null), [location.pathname, location.search]);
  const active = shop.data?.categories.find((c) => c.slug === open);

  return (
    <nav aria-label="Categories" className="relative border-t border-line" onMouseLeave={() => setOpen(null)}
      onKeyDown={(e) => e.key === "Escape" && setOpen(null)}>
      {/* Desktop: menu bar with panels. Mobile: a swipeable strip. */}
      <ul className="wrap hidden justify-between gap-1 lg:flex">
        {shop.data?.categories.map((c) => (
          <li key={c.slug} onMouseEnter={() => setOpen(c.slug)} className="flex items-center">
            <Link to={`/shop?category=${c.slug}`} className={`py-2.5 text-[13px] font-medium whitespace-nowrap hover:text-brand ${open === c.slug ? "text-brand" : "text-ink"}`}>
              {c.name.replace(" & Personal Care", " & Care").replace(" Essentials", "")}
            </Link>
            <button aria-label={`Show ${c.name} subcategories`} aria-expanded={open === c.slug} onClick={() => setOpen(open === c.slug ? null : c.slug)} className="p-1">
              <ChevronDown size={13} />
            </button>
          </li>
        ))}
      </ul>
      <ul className="no-bar flex gap-2 overflow-x-auto px-4 py-2 lg:hidden">
        {shop.data?.categories.map((c) => <li key={c.slug}><Link className="chip" to={`/shop?category=${c.slug}`}>{c.name}</Link></li>)}
      </ul>
      {active && (
        <div className="absolute inset-x-0 top-full z-40 hidden border-y border-line bg-white shadow-lg lg:block">
          <div className="wrap flex gap-8 py-5">
            <ul className="grid flex-1 grid-cols-3 content-start gap-x-6">
              {active.children.map((s) => <li key={s.slug}><Link to={`/shop?category=${s.slug}`} className="block py-1.5 text-sm hover:text-brand">{s.name}</Link></li>)}
              <li><Link to={`/shop?category=${active.slug}`} className="link mt-2 inline-block text-sm">Shop all {active.name}</Link></li>
            </ul>
            <img src={active.image} alt="" className="size-40 rounded-lg" />
          </div>
        </div>
      )}
    </nav>
  );
}

function Count({ n }: { n: number }) {
  return n > 0 ? <span className="absolute -top-1.5 -right-2 grid min-w-4.5 place-items-center rounded-full bg-brand px-1 text-[11px] font-semibold text-white">{n}</span> : null;
}

export default function Header() {
  const shop = useShop();
  const cart = useCart();
  const { user, wishlist } = useStore();
  const announcement = shop.data?.banners.announcement[0];
  const icon = "relative flex flex-col items-center text-[11px] font-medium text-ink hover:text-brand";
  return (
    <header className="sticky top-0 z-30 bg-white">
      {announcement && <p className="bg-ink px-4 py-1.5 text-center text-[13px] text-white">{announcement.title}</p>}
      <div className="border-b border-line">
        <div className="wrap flex flex-wrap items-center gap-x-6 gap-y-2 py-2">
          <Link to="/" aria-label="Phlaw Collections home" className="mr-auto lg:mr-0"><img src="/brand/logo.png" alt="Phlaw Collections" className="h-11 w-auto lg:h-14" /></Link>
          <div className="order-last w-full lg:order-none lg:w-auto lg:flex-1"><SearchBox /></div>
          <Link to="/account" className={`${icon} max-lg:hidden`}><User size={22} />{user ? user.name.split(" ")[0] : "Sign in"}</Link>
          <Link to="/wishlist" className={icon}><span className="relative"><Heart size={22} /><Count n={wishlist.length} /></span>Wishlist</Link>
          <Link to="/cart" className={icon}><span className="relative"><ShoppingCart size={22} /><Count n={cart.data?.count ?? 0} /></span>Cart</Link>
        </div>
      </div>
      <div className="border-b border-line"><CategoryBar /></div>
    </header>
  );
}

export function BottomNav() {
  const cart = useCart();
  const { wishlist } = useStore();
  const items = [
    { to: "/", label: "Home", Icon: Home, n: 0 }, { to: "/categories", label: "Categories", Icon: LayoutGrid, n: 0 },
    { to: "/wishlist", label: "Wishlist", Icon: Heart, n: wishlist.length },
    { to: "/cart", label: "Cart", Icon: ShoppingCart, n: cart.data?.count ?? 0 }, { to: "/account", label: "Account", Icon: User, n: 0 },
  ];
  return (
    <nav aria-label="Main" className="fixed inset-x-0 bottom-0 z-30 grid grid-cols-5 border-t border-line bg-white pb-[env(safe-area-inset-bottom)] lg:hidden">
      {items.map(({ to, label, Icon, n }) => (
        <NavLink key={to} to={to} end={to === "/"} className={({ isActive }) => `flex h-14 flex-col items-center justify-center gap-0.5 text-[11px] font-medium ${isActive ? "text-brand" : "text-ink"}`}>
          <span className="relative"><Icon size={21} /><Count n={n} /></span>{label}
        </NavLink>
      ))}
    </nav>
  );
}
