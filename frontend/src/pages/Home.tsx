import { useQuery } from "@tanstack/react-query";
import { Banknote, PhoneCall, RotateCcw, Truck } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { Newsletter } from "../components/Footer";
import { Grid, Rail } from "../components/ProductCard";
import { Countdown, ErrorState, Loading } from "../components/ui";
import { api } from "../lib/api";
import { useShop, useStore } from "../lib/store";
import type { Banner, Card, Collection } from "../lib/types";

function Section({ title, to, aside, children }: { title: string; to: string; aside?: ReactNode; children: ReactNode }) {
  return (
    <section>
      <div className="mb-3 flex flex-wrap items-baseline justify-between gap-2">
        <div className="flex flex-wrap items-baseline gap-3"><h2>{title}</h2>{aside}</div>
        <Link to={to} className="link text-sm">See all</Link>
      </div>
      {children}
    </section>
  );
}

function Hero({ slides }: { slides: Banner[] }) {
  const [at, setAt] = useState(0);
  const slide = slides[at % slides.length];
  if (!slide) return null;
  return (
    <section aria-roledescription="carousel" className="relative overflow-hidden rounded-2xl bg-ink">
      <div className="grid md:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
        <div className="order-last flex flex-col items-start justify-center gap-4 p-6 md:order-first md:p-10">
          <h1 className="text-3xl text-white sm:text-4xl lg:text-5xl">{slide.title}</h1>
          <p className="max-w-md text-white/80">{slide.subtitle}</p>
          <Link to={slide.link} className="btn-red">{slide.cta}</Link>
          {slides.length > 1 && (
            <div className="flex gap-1">
              {slides.map((s, i) => (
                <button key={s.title} onClick={() => setAt(i)} aria-label={`Show: ${s.title}`} aria-current={i === at} className="py-3">
                  <span className={`slant block h-1.5 w-8 ${i === at ? "bg-brand" : "bg-white/35"}`} />
                </button>
              ))}
            </div>
          )}
        </div>
        <img src={slide.image} alt="" fetchPriority="high" className="h-52 w-full object-cover object-right md:slant-edge md:h-96" />
      </div>
    </section>
  );
}

function BundleCard({ b }: { b: Collection }) {
  return (
    <Link to={`/bundles/${b.slug}`} className="panel block w-72 p-3 hover:border-ink">
      <div className="grid grid-cols-4 gap-1">{b.products?.slice(0, 4).map((p) => <img key={p.id} src={p.image} alt="" loading="lazy" className="aspect-square rounded" />)}</div>
      <h3 className="mt-3">{b.name}</h3>
      <p className="text-sm text-muted">{b.description}</p>
      <p className="mt-1 text-sm font-semibold text-good">Save {b.bundle_percent}% when you buy the set</p>
    </Link>
  );
}

export default function Home() {
  const shop = useShop();
  const home = useQuery({ queryKey: ["home"], queryFn: () => api("home/") });
  const { notify } = useStore();
  useEffect(() => { document.title = "Phlaw Collections: home, family and everyday essentials"; }, []);
  if (home.error || shop.error) return <ErrorState error={(home.error ?? shop.error)!} retry={() => { home.refetch(); shop.refetch(); }} />;
  if (!home.data || !shop.data) return <Loading />;
  const d = home.data;
  const copy = async () => {
    try { await navigator.clipboard.writeText(d.coupon.code); notify(`Code ${d.coupon.code} copied`); }
    catch { notify(`Your code is ${d.coupon.code}`); }
  };

  return (
    <div className="space-y-10">
      <Hero slides={shop.data.banners.hero} />

      <Section title="Shop by category" to="/categories">
        <div className="grid grid-cols-3 gap-2 sm:grid-cols-5 lg:grid-cols-10">
          {shop.data.categories.map((c) => (
            <Link key={c.slug} to={`/shop?category=${c.slug}`} className="group text-center">
              <img src={c.image} alt="" className="aspect-square w-full rounded-full border border-line transition-colors group-hover:border-brand" />
              <span className="mt-1.5 block text-xs leading-tight font-medium text-ink">{c.name}</span>
            </Link>
          ))}
        </div>
      </Section>

      <Section title="Shop by room" to="/categories#rooms">
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-3">
          {shop.data.rooms.map((r) => (
            <Link key={r.slug} to={`/rooms/${r.slug}`} className="panel overflow-hidden hover:border-ink">
              <img src={r.image} alt="" loading="lazy" className="aspect-[3/2] w-full object-cover" />
              <div className="p-3"><h3>{r.name}</h3><p className="text-sm text-muted">{r.description}</p></div>
            </Link>
          ))}
        </div>
      </Section>

      {d.flash.products.length > 0 && (
        <div className="rounded-2xl border-2 border-brand bg-white p-3 sm:p-4">
          <Section title="Flash deals" to="/shop?flag=flash" aside={d.flash.ends_at && <span className="rounded bg-brand px-2 py-1 text-sm text-white"><Countdown to={d.flash.ends_at} /></span>}>
            <Rail products={d.flash.products} />
          </Section>
        </div>
      )}

      <Section title="Trending now" to="/shop?flag=featured"><Grid products={d.trending} /></Section>
      <Section title="New arrivals" to="/shop?sort=newest"><Rail products={d.new} /></Section>

      {d.coupon && (
        <div className="flex flex-col items-start justify-between gap-3 rounded-2xl bg-tag p-5 sm:flex-row sm:items-center">
          <p className="font-display text-lg font-bold text-ink">{d.coupon.description}</p>
          <button className="btn-black" onClick={copy}>Copy code {d.coupon.code}</button>
        </div>
      )}

      <Section title="Best sellers" to="/shop?sort=popular"><Rail products={d.best} /></Section>
      <Section title="Everyday essentials under KSh 500" to="/shop?flag=essentials"><Grid products={d.essentials as Card[]} /></Section>
      <Section title="Clothing and footwear" to="/shop?category=clothing-fashion"><Rail products={d.clothing} /></Section>

      <Section title="Save with bundles" to="/bundles">
        <div className="rail">{d.bundles.map((b: Collection) => <BundleCard key={b.slug} b={b} />)}</div>
      </Section>

      <Section title="Recommended for your home" to="/shop?sort=rating"><Rail products={d.recommended} /></Section>

      <div className="grid gap-3 md:grid-cols-2">
        {shop.data.banners.campaign.map((b) => (
          <Link key={b.title} to={b.link} className="panel group relative block overflow-hidden">
            <img src={b.image} alt="" loading="lazy" className="aspect-[1000/460] w-full object-cover" />
            <div className="absolute inset-y-0 left-0 flex w-3/5 flex-col justify-center gap-1 p-4">
              <h2>{b.title}</h2>
              <p className="text-sm max-sm:hidden">{b.subtitle}</p>
              <span className="link text-sm">{b.cta}</span>
            </div>
          </Link>
        ))}
      </div>

      <section className="grid gap-px overflow-hidden rounded-xl border border-line bg-line sm:grid-cols-2 lg:grid-cols-4">
        {[
          [Truck, "Delivery across Kenya", "From KSh 200 in Nairobi. Upcountry in 2 to 4 business days."],
          [Banknote, "Pay your way", "M-Pesa, card or cash on delivery in most counties."],
          [RotateCcw, "7-day returns", "Unused items in original packaging can come back."],
          [PhoneCall, "Real support", "Call or WhatsApp us from any page."],
        ].map(([Icon, title, text]: any) => (
          <Link to="/help" key={title} className="flex gap-3 bg-white p-4 hover:bg-paper">
            <Icon size={24} className="shrink-0 text-brand" />
            <div><h3>{title}</h3><p className="text-sm text-muted">{text}</p></div>
          </Link>
        ))}
      </section>

      <Newsletter />
    </div>
  );
}
