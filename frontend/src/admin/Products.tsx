import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type ChangeEvent, type FormEvent } from "react";
import { ErrorState, Loading } from "../components/ui";
import { api, ksh } from "../lib/api";
import { useStore } from "../lib/store";
import { Input, Pager, readForm, Table, type FieldDef } from "./Resource";

const FIELDS: FieldDef[] = [
  { name: "name", label: "Product name", required: true }, { name: "sku", label: "SKU", required: true },
  { name: "category", label: "Subcategory", source: "categories", required: true },
  { name: "brand", label: "Brand" }, { name: "price", label: "Price (KSh)", type: "number", required: true },
  { name: "previous_price", label: "Previous price (shows a discount)", type: "number" },
  { name: "description", label: "Description", type: "textarea", required: true },
  { name: "material", label: "Material" }, { name: "alt_names", label: "Other names shoppers search" },
  { name: "gender", label: "Gender", type: "select", options: [["women", "Women"], ["men", "Men"], ["girls", "Girls"], ["boys", "Boys"], ["unisex", "Unisex"]] },
  { name: "age_group", label: "Age group", type: "select", options: [["adult", "Adult"], ["teen", "Teen"], ["kids", "Kids"], ["baby", "Baby"]] },
  { name: "size_chart", label: "Size chart", type: "select", options: [["women", "Women"], ["men", "Men"], ["kids", "Kids"], ["baby", "Baby"], ["shoes", "Shoes"]] },
  { name: "audiences", label: "Also for (e.g. mothers, fathers)", type: "list" },
  { name: "is_featured", label: "Featured on the homepage", type: "checkbox" },
  { name: "is_published", label: "Published in the shop", type: "checkbox" },
  { name: "is_archived", label: "Archived", type: "checkbox" },
];

function Editor({ product, done }: { product: any; done: () => void }) {
  const isNew = !product.id;
  const [variants, setVariants] = useState<any[]>(product.variants?.filter((v: any) => v.is_active) ?? [{ size: "", colour: "", stock: 0 }]);
  const [images, setImages] = useState<any[]>(product.images ?? []);
  const [specs, setSpecs] = useState(Object.entries(product.specifications ?? {}).map(([k, v]) => `${k}: ${v}`).join("\n"));
  const [rooms, setRooms] = useState<number[]>(product.collections ?? []);
  const [busy, setBusy] = useState(false);
  const { notify } = useStore();
  const collections = useQuery({ queryKey: ["admin", "collections", "all"], queryFn: () => api("admin/collections/?page_size=100") });

  const upload = async (e: ChangeEvent<HTMLInputElement>) => {
    const input = e.target;
    for (const file of Array.from(input.files ?? [])) {
      const body = new FormData();
      body.append("file", file);
      try { const { url } = await api("admin/upload/", "POST", body); setImages((list) => [...list, { url, alt: "", colour: "" }]); }
      catch (err) { notify(`${file.name}: ${(err as Error).message}`, true); }
    }
    input.value = "";
  };
  const change = (i: number, key: string, value: string | number) => setVariants(variants.map((v, n) => n === i ? { ...v, [key]: value } : v));

  const save = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const values: any = readForm(e.currentTarget, FIELDS);
    values.specifications = Object.fromEntries(specs.split("\n").map((l) => l.split(":")).filter((p) => p.length > 1 && p[0].trim()).map(([k, ...v]) => [k.trim(), v.join(":").trim()]));
    values.collections = rooms;
    values.images = images.map(({ url, alt, colour }) => ({ url, alt, colour }));
    values.variants = variants.map((v) => ({ id: v.id, sku: v.sku ?? "", size: v.size, colour: v.colour, stock: Number(v.stock) || 0, ...(v.price_override ? { price_override: Number(v.price_override) } : { price_override: null }) }));
    setBusy(true);
    try { await api(`admin/products/${isNew ? "" : `${product.id}/`}`, isNew ? "POST" : "PATCH", values); notify("Product saved"); done(); }
    catch (err) { notify((err as Error).message, true); }
    finally { setBusy(false); }
  };

  return (
    <form onSubmit={save} className="space-y-4">
      <div className="flex items-center justify-between gap-2"><h1>{isNew ? "New product" : product.name}</h1><button type="button" className="btn-line" onClick={done}>Back to products</button></div>
      <p className="text-sm text-muted">Alcohol, phones, electronics and electrical appliances are blocked from being saved.</p>
      <section className="panel grid gap-3 p-4 sm:grid-cols-2">{FIELDS.map((f) => <Input key={f.name} def={f} value={f.type === "checkbox" ? product[f.name] ?? (f.name === "is_published" && !isNew) : product[f.name]} />)}</section>
      <section className="panel space-y-2 p-4">
        <h2>Variations and stock</h2>
        {variants.map((v, i) => (
          <div key={v.id ?? `new-${i}`} className="grid grid-cols-2 gap-2 sm:grid-cols-[1fr_1fr_6rem_8rem_auto]">
            <input className="field" placeholder="Size" aria-label="Size" value={v.size} onChange={(e) => change(i, "size", e.target.value)} />
            <input className="field" placeholder="Colour" aria-label="Colour" value={v.colour} onChange={(e) => change(i, "colour", e.target.value)} />
            <input className="field" type="number" min={0} aria-label="Stock" title="Stock" value={v.stock} onChange={(e) => change(i, "stock", e.target.value)} />
            <input className="field" type="number" min={1} placeholder="Price override" aria-label="Price override" value={v.price_override ?? ""} onChange={(e) => change(i, "price_override", e.target.value)} />
            <button type="button" className="btn-line" disabled={variants.length === 1} onClick={() => setVariants(variants.filter((_, n) => n !== i))}>Remove</button>
          </div>
        ))}
        <button type="button" className="btn-line" onClick={() => setVariants([...variants, { size: "", colour: "", stock: 0 }])}>Add variation</button>
      </section>
      <section className="panel space-y-2 p-4">
        <h2>Images</h2>
        <div className="flex flex-wrap gap-3">
          {images.map((img, i) => (
            <div key={img.url} className="w-32">
              <img src={img.url} alt={img.alt} className="aspect-square w-full rounded-lg border border-line object-cover" />
              <input className="field mt-1 !min-h-9 text-xs" placeholder="Colour shown" aria-label="Colour shown" value={img.colour} onChange={(e) => setImages(images.map((x, n) => n === i ? { ...x, colour: e.target.value } : x))} />
              <div className="flex justify-between text-xs">
                <button type="button" className="link" disabled={i === 0} onClick={() => setImages([img, ...images.filter((_, n) => n !== i)])}>Make main</button>
                <button type="button" className="text-brand underline" onClick={() => setImages(images.filter((_, n) => n !== i))}>Remove</button>
              </div>
            </div>
          ))}
        </div>
        <input type="file" accept="image/jpeg,image/png,image/webp" multiple onChange={upload} aria-label="Upload images" />
      </section>
      <section className="panel grid gap-4 p-4 sm:grid-cols-2">
        <label className="block text-sm font-medium">Specifications, one "Name: value" per line<textarea className="field mt-1 py-2" rows={5} value={specs} onChange={(e) => setSpecs(e.target.value)} /></label>
        <div><p className="mb-1 text-sm font-medium">Rooms and bundles</p>
          {collections.data?.results.map((c: any) => (
            <label key={c.id} className="flex gap-2 py-0.5 text-sm"><input type="checkbox" className="accent-brand" checked={rooms.includes(c.id)} onChange={(e) => setRooms(e.target.checked ? [...rooms, c.id] : rooms.filter((x) => x !== c.id))} />{c.name}</label>
          ))}
        </div>
      </section>
      <button className="btn-red w-full sm:w-auto" disabled={busy}>{busy ? "Saving…" : "Save product"}</button>
    </form>
  );
}

export default function Products({ canChange }: { canChange: boolean }) {
  const [page, setPage] = useState(1);
  const [q, setQ] = useState("");
  const [state, setState] = useState("is_archived=false");
  const [editing, setEditing] = useState<any>(null);
  const client = useQueryClient();
  const { notify } = useStore();
  const list = useQuery({ queryKey: ["admin", "products", page, q, state], placeholderData: keepPreviousData, queryFn: () => api(`admin/products/?page=${page}&q=${encodeURIComponent(q)}&${state}`) });
  const done = () => { setEditing(null); client.invalidateQueries({ queryKey: ["admin"] }); client.invalidateQueries({ queryKey: ["home"] }); };
  const patch = async (p: any, body: object, message: string) => {
    try { await api(`admin/products/${p.id}/`, "PATCH", body); notify(message); done(); } catch (e) { notify((e as Error).message, true); }
  };
  if (editing) return <Editor product={editing} done={done} />;
  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        <h1 className="mr-auto">Products</h1>
        <input type="search" className="field !w-52" placeholder="Name, SKU or brand" aria-label="Search products" value={q} onChange={(e) => { setQ(e.target.value); setPage(1); }} />
        <select className="field !w-auto" aria-label="Status" value={state} onChange={(e) => { setState(e.target.value); setPage(1); }}>
          <option value="is_archived=false">Active</option><option value="is_published=false&is_archived=false">Unpublished</option><option value="is_archived=true">Archived</option>
        </select>
        {canChange && <button className="btn-red" onClick={() => setEditing({})}>Add product</button>}
      </div>
      {list.error ? <ErrorState error={list.error} /> : !list.data ? <Loading /> : (
        <div className="panel">
          <Table rows={list.data.results} columns={[
            { key: "name", label: "Product", render: (p) => <span className="flex min-w-56 items-center gap-2"><img src={p.images[0]?.url ?? "/icons/icon-192.png"} alt="" className="size-10 rounded" />{p.name}</span> },
            { key: "sku", label: "SKU" }, { key: "category_name", label: "Category" }, { key: "price", label: "Price", render: (p) => ksh(p.price) },
            { key: "stock_total", label: "Stock" }, { key: "is_published", label: "Published", format: "bool" },
          ]} actions={canChange ? (p) => (
            <>
              <button className="link" onClick={() => setEditing(p)}>Edit</button>
              {p.is_archived ? <button className="ml-3 underline" onClick={() => patch(p, { is_archived: false }, "Restored")}>Restore</button> : <>
                <button className="ml-3 underline" onClick={() => patch(p, { is_published: !p.is_published }, p.is_published ? "Unpublished" : "Published")}>{p.is_published ? "Unpublish" : "Publish"}</button>
                <button className="ml-3 text-brand underline" onClick={() => confirm(`Archive ${p.name}?`) && patch(p, { is_archived: true }, "Archived")}>Archive</button></>}
            </>
          ) : undefined} />
          <Pager page={page} count={list.data.count} set={setPage} />
        </div>
      )}
    </div>
  );
}
