import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { SlidersHorizontal } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import { Grid, Rail } from "../components/ProductCard";
import { CardSkeletons, ErrorState, Modal } from "../components/ui";
import { api } from "../lib/api";
import { useShop } from "../lib/store";
import type { Card, Category } from "../lib/types";

const SORTS = [["", "Recommended"], ["popular", "Popularity"], ["newest", "Newest"], ["price_asc", "Price: low to high"],
  ["price_desc", "Price: high to low"], ["rating", "Highest rated"], ["deals", "Best deals"]];
const FACETS = [["gender", "Gender"], ["age_group", "Age group"], ["size", "Size"], ["colour", "Colour"], ["brand", "Brand"], ["material", "Material"]];
const FLAGS: Record<string, string> = { flash: "Flash deals", deals: "Deals", featured: "Trending now", essentials: "Everyday essentials" };

function Filters({ facets, params, set }: { facets: Record<string, string[]> | undefined; params: URLSearchParams; set: (k: string, v: string) => void }) {
  const categories = useShop().data?.categories ?? [];
  const current = params.get("category") ?? "";
  const top = categories.find((c) => c.slug === current || c.children.some((s) => s.slug === current));
  const link = (c: Category) => (
    <button onClick={() => set("category", c.slug)} aria-current={current === c.slug}
      className={`block py-1 text-left text-sm hover:text-brand ${current === c.slug ? "font-semibold text-brand" : ""}`}>{c.name}</button>
  );
  const toggle = (key: string, value: string) => {
    const values = (params.get(key) ?? "").split(",").filter(Boolean);
    set(key, (values.includes(value) ? values.filter((v) => v !== value) : [...values, value]).join(","));
  };

  return (
    <div className="space-y-5">
      <div>
        <h3 className="mb-1">{top ? top.name : "Category"}</h3>
        {top ? <>
          <button className="link mb-1 text-sm" onClick={() => set("category", "")}>All categories</button>
          {link({ ...top, name: `All ${top.name}` })}
          <div className="pl-3">{top.children.map((s) => <div key={s.slug}>{link(s)}</div>)}</div>
        </> : categories.map((c) => <div key={c.slug}>{link(c)}</div>)}
      </div>
      <form key={`${params.get("min_price")}-${params.get("max_price")}`} onSubmit={(e) => {
        e.preventDefault();
        const f = new FormData(e.currentTarget);
        set("min_price|max_price", `${f.get("min")}|${f.get("max")}`);
      }}>
        <h3 className="mb-2">Price (KSh)</h3>
        <div className="flex items-center gap-2">
          <input name="min" type="number" min={0} placeholder="Min" aria-label="Minimum price" defaultValue={params.get("min_price") ?? ""} className="field min-w-0" />
          <input name="max" type="number" min={0} placeholder="Max" aria-label="Maximum price" defaultValue={params.get("max_price") ?? ""} className="field min-w-0" />
          <button className="btn-line">Go</button>
        </div>
      </form>
      <label className="flex items-center gap-2 text-sm">
        <input type="checkbox" className="size-4 accent-brand" checked={params.get("in_stock") === "1"} onChange={(e) => set("in_stock", e.target.checked ? "1" : "")} />
        In stock only
      </label>
      <label className="block text-sm">
        <span className="mb-1 block font-semibold text-ink">Customer rating</span>
        <select className="field" value={params.get("min_rating") ?? ""} onChange={(e) => set("min_rating", e.target.value)}>
          <option value="">Any rating</option><option value="4">4 stars and up</option><option value="3">3 stars and up</option>
        </select>
      </label>
      {FACETS.map(([key, label]) => !!facets?.[key]?.length && (
        <details key={key} open={params.has(key) || key === "size" || key === "colour"}>
          <summary className="font-semibold text-ink">{label}</summary>
          <div className="mt-2 flex max-h-44 flex-wrap gap-1.5 overflow-y-auto">
            {facets[key].map((v) => {
              const on = (params.get(key) ?? "").split(",").includes(v);
              return <button key={v} aria-pressed={on} onClick={() => toggle(key, v)} className={`chip capitalize ${on ? "border-ink bg-ink text-white" : ""}`}>{v}</button>;
            })}
          </div>
        </details>
      ))}
    </div>
  );
}

export default function Shop() {
  const { room } = useParams();
  const [params, setParams] = useSearchParams();
  const [sheet, setSheet] = useState(false);
  const shop = useShop().data;
  const query = new URLSearchParams(params);
  if (room) query.set("collection", room);
  query.set("facets", "1");

  const list = useQuery({
    queryKey: ["products", query.toString()], placeholderData: keepPreviousData,
    queryFn: () => api<{ count: number; total_pages: number; results: Card[]; facets: Record<string, string[]>; corrected: string | null; loose: boolean; suggestions?: Card[] }>(`products/?${query}`),
  });

  const set = (key: string, value: string) => {
    const next = new URLSearchParams(params);
    key.split("|").forEach((k, i) => { const v = key.includes("|") ? value.split("|")[i] : value; v ? next.set(k, v) : next.delete(k); });
    if (key !== "page") next.delete("page");
    setParams(next, { preventScrollReset: key !== "page" });
  };

  const roomInfo = shop?.rooms.find((r) => r.slug === room);
  const all = shop?.categories.flatMap((c) => [c, ...c.children]) ?? [];
  const q = params.get("q");
  const title = q ? `Results for “${q}”` : roomInfo?.name ?? all.find((c) => c.slug === params.get("category"))?.name
    ?? FLAGS[params.get("flag") ?? ""] ?? "All products";
  useEffect(() => { document.title = `${title} | Phlaw Collections`; }, [title]);
  const page = Number(params.get("page") ?? 1);
  const active = [...params.keys()].filter((k) => !["q", "sort", "page", "flag"].includes(k)).length;
  const data = list.data;
  const filters = <Filters facets={data?.facets} params={params} set={set} />;

  return (
    <>
      {roomInfo && (
        <div className="panel mb-4 flex items-center justify-between overflow-hidden">
          <div className="p-5"><h1>{roomInfo.name}</h1><p className="text-muted">{roomInfo.description}</p></div>
          <img src={roomInfo.image} alt="" className="h-28 sm:h-40" />
        </div>
      )}
      <div className="flex gap-6">
        <aside className="hidden w-60 shrink-0 lg:block" aria-label="Filters">{filters}</aside>
        <div className="min-w-0 flex-1">
          {!roomInfo && <h1>{title}</h1>}
          {data?.corrected && <p className="text-sm text-muted">Showing results for “{data.corrected}”.</p>}
          {data?.loose && <p className="text-sm text-muted">No item matches every word, so these are partial matches.</p>}
          <div className="my-3 flex flex-wrap items-center gap-2">
            <p className="mr-auto text-sm text-muted" aria-live="polite">{data ? `${data.count} product${data.count === 1 ? "" : "s"}` : "Searching"}</p>
            {active > 0 && <button className="link text-sm" onClick={() => setParams(q ? { q } : {})}>Clear filters</button>}
            <button className="btn-line btn-sm lg:hidden" onClick={() => setSheet(true)}><SlidersHorizontal size={15} /> Filters{active ? ` (${active})` : ""}</button>
            <select aria-label="Sort by" className="field !w-auto !min-h-9 text-sm" value={params.get("sort") ?? ""} onChange={(e) => set("sort", e.target.value)}>
              {SORTS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
            </select>
          </div>
          {list.error ? <ErrorState error={list.error} retry={() => list.refetch()} />
            : !data ? <CardSkeletons />
            : data.count ? <div className={list.isPlaceholderData ? "opacity-60" : ""}><Grid products={data.results} cols="lg:grid-cols-3 xl:grid-cols-4" /></div>
            : (
              <div className="space-y-5">
                <div className="panel p-6">
                  <h2>No products match</h2>
                  <p className="text-muted">Try fewer filters or a simpler word. Popular searches:</p>
                  <div className="mt-3 flex flex-wrap gap-2">{shop?.popular_searches.map((s) => <Link key={s} className="chip" to={`/shop?q=${encodeURIComponent(s)}`}>{s}</Link>)}</div>
                </div>
                {data.suggestions && <><h2>You might like</h2><Rail products={data.suggestions} /></>}
              </div>
            )}
          {data && data.total_pages > 1 && (
            <nav aria-label="Pages" className="mt-6 flex items-center justify-center gap-3">
              <button className="btn-line" disabled={page <= 1} onClick={() => set("page", String(page - 1))}>Previous</button>
              <span className="text-sm">Page {page} of {data.total_pages}</span>
              <button className="btn-line" disabled={page >= data.total_pages} onClick={() => set("page", String(page + 1))}>Next</button>
            </nav>
          )}
        </div>
      </div>
      <Modal open={sheet} onClose={() => setSheet(false)} title="Filters" side>
        {filters}
        <button className="btn-red sticky bottom-0 mt-5 w-full" onClick={() => setSheet(false)}>Show {data?.count ?? ""} products</button>
      </Modal>
    </>
  );
}
