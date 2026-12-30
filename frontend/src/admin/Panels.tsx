import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { ErrorState, Field, Loading, Modal } from "../components/ui";
import { api, dateTime, day, ksh } from "../lib/api";
import { useStore } from "../lib/store";
import { Pager, Table } from "./Resource";

export function Overview() {
  const q = useQuery({ queryKey: ["admin", "overview"], queryFn: () => api("admin/overview/"), refetchInterval: 60_000 });
  if (q.error) return <ErrorState error={q.error} />;
  if (!q.data) return <Loading />;
  const d = q.data;
  const money = "revenue" in d.stats;
  const labels: [string, string, boolean?][] = [["revenue", "Total revenue", true], ["revenue_today", "Today's revenue", true], ["average_order", "Average order value", true],
    ["total_orders", "Total orders"], ["pending_orders", "Open orders"], ["completed_orders", "Delivered"], ["cancelled_orders", "Cancelled"], ["customers", "Customers"]];
  const key = money ? "total" : "orders";
  const max = Math.max(1, ...d.daily.map((x: any) => x[key]));
  return (
    <div className="space-y-4">
      <h1>Overview</h1>
      <p className="text-sm text-muted">Figures include the seeded demo orders. Payments are simulated.</p>
      <dl className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {labels.filter(([k]) => k in d.stats).map(([k, label, cash]) => (
          <div key={k} className="panel p-3"><dt className="text-sm text-muted">{label}</dt><dd className="font-display text-xl font-bold">{cash ? ksh(d.stats[k]) : d.stats[k]}</dd></div>
        ))}
      </dl>
      {d.needs_review > 0 && <Link to="/admin/payments" className="block rounded-lg bg-tag p-3 font-semibold">{d.needs_review} payment(s) need reconciliation.</Link>}
      <section className="panel p-4">
        <h2 className="mb-3">{money ? "Sales" : "Orders"}, last 14 days</h2>
        <div className="flex h-44 items-end gap-1" role="img" aria-label={`Daily ${money ? "sales" : "orders"} for the last 14 days`}>
          {d.daily.map((x: any) => (
            <div key={x.date} className="flex h-full flex-1 flex-col justify-end" title={`${day(x.date)}: ${money ? ksh(x.total) : x.orders} (${x.orders} orders)`}>
              <div className="rounded-t bg-brand" style={{ height: `${(x[key] / max) * 100}%`, minHeight: x[key] ? 3 : 0 }} />
              <span className="mt-1 text-center text-[10px] text-muted">{new Date(x.date).getDate()}</span>
            </div>
          ))}
        </div>
      </section>
      <div className="grid gap-4 lg:grid-cols-2">
        <section className="panel"><h2 className="p-3">Best-selling products</h2>
          <Table rows={d.best.map((b: any, i: number) => ({ id: i, ...b }))} columns={[{ key: "name", label: "Product" }, { key: "units", label: "Units" }, ...(money ? [{ key: "sales", label: "Sales", format: "money" as const }] : [])]} /></section>
        <section className="panel"><h2 className="p-3">Low stock ({d.low_stock_count})</h2>
          <Table rows={d.low_stock.map((b: any) => ({ id: b.sku, ...b }))} columns={[{ key: "name", label: "Item" }, { key: "available", label: "Left" }]} />
          <Link to="/admin/inventory" className="link m-3 inline-block text-sm">Manage inventory</Link></section>
      </div>
    </div>
  );
}

export function Orders({ canChange }: { canChange: boolean }) {
  const [page, setPage] = useState(1);
  const [q, setQ] = useState("");
  const [status, setStatus] = useState("");
  const [open, setOpen] = useState("");
  const [note, setNote] = useState("");
  const client = useQueryClient();
  const { notify } = useStore();
  const list = useQuery({ queryKey: ["admin", "orders", page, q, status], placeholderData: keepPreviousData, queryFn: () => api(`admin/orders/?page=${page}&q=${encodeURIComponent(q)}&status=${status}`) });
  const detail = useQuery({ queryKey: ["admin", "order", open], enabled: !!open, queryFn: () => api(`admin/orders/${open}/`) });
  const update = async (body: object, message: string) => {
    try { await api(`admin/orders/${open}/`, "PATCH", body); await client.invalidateQueries({ queryKey: ["admin"] }); notify(message); setNote(""); }
    catch (e) { notify((e as Error).message, true); }
  };
  const o = detail.data;
  const statuses = ["pending", "confirmed", "processing", "packed", "dispatched", "delivered", "cancelled", "payment_failed", "refunded"];
  const nice = (s: string) => s.replace("_", " ");
  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        <h1 className="mr-auto">Orders</h1>
        <input type="search" className="field !w-52" placeholder="Number, name or phone" aria-label="Search orders" value={q} onChange={(e) => { setQ(e.target.value); setPage(1); }} />
        <select className="field !w-auto capitalize" aria-label="Status" value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }}>
          <option value="">All statuses</option>{statuses.map((s) => <option key={s} value={s}>{nice(s)}</option>)}
        </select>
      </div>
      {list.error ? <ErrorState error={list.error} /> : !list.data ? <Loading /> : (
        <div className="panel">
          <Table rows={list.data.results} columns={[{ key: "reference", label: "Order", render: (r) => <button className="link" onClick={() => setOpen(r.reference)}>{r.reference}</button> },
            { key: "created_at", label: "Placed", format: "date" }, { key: "name", label: "Customer" }, { key: "county", label: "County" },
            { key: "payment_method", label: "Payment" }, { key: "total", label: "Total", format: "money" }, { key: "status_label", label: "Status" }, { key: "rider", label: "Rider" }]} />
          <Pager page={page} count={list.data.count} set={setPage} />
        </div>
      )}
      <Modal open={!!open} onClose={() => setOpen("")} title={`Order ${open}`}>
        {!o ? <Loading /> : (
          <div className="space-y-3 text-sm">
            <p><strong>{o.status_label}</strong>, {o.paid ? "paid (simulated or demo)" : "not paid"}. Placed {dateTime(o.created_at)}.</p>
            <p>{o.name}, <a className="link" href={`tel:+${o.phone}`}>{o.phone}</a><br />{[o.address, o.estate, o.town, o.county].filter(Boolean).join(", ")}<br />{o.instructions}</p>
            <ul className="divide-y divide-line">{o.items.map((i: any) => <li key={i.sku} className="flex justify-between gap-2 py-1"><span>{i.quantity} × {i.name} <span className="text-muted">{i.option} ({i.sku})</span></span><span>{ksh(i.total)}</span></li>)}</ul>
            <p className="font-bold">Total {ksh(o.total)} (delivery {ksh(o.delivery_fee)})</p>
            {canChange && (
              <>
                <form className="flex gap-2" key={o.rider} onSubmit={(e) => { e.preventDefault(); update({ rider: new FormData(e.currentTarget).get("rider") }, "Delivery assigned"); }}>
                  <input name="rider" className="field" placeholder="Rider or courier" aria-label="Rider" defaultValue={o.rider} /><button className="btn-line">Assign</button>
                </form>
                {o.next_statuses.length > 0 && <>
                  <input className="field" placeholder="Note to show the customer (optional)" aria-label="Note" value={note} onChange={(e) => setNote(e.target.value)} />
                  <div className="flex flex-wrap gap-2">{o.next_statuses.map((s: string) => (
                    <button key={s} className={["cancelled", "refunded"].includes(s) ? "btn-line" : "btn-black"} onClick={() => {
                      if (["cancelled", "refunded"].includes(s) && !confirm(`Mark this order ${nice(s)}?`)) return;
                      update({ status: s, note }, `Order marked ${nice(s)}`);
                    }}>Mark {nice(s)}</button>))}</div>
                </>}
              </>
            )}
            <ol className="border-t border-line pt-2 text-muted">{o.events.map((e: any, i: number) => <li key={i}>{dateTime(e.at)}: {e.note}</li>)}</ol>
            <button className="btn-line no-print" onClick={() => {
              // A clean printable receipt, built with DOM methods so customer text is never parsed as HTML.
              const w = window.open("", "_blank");
              if (!w) return notify("Allow pop-ups to print the receipt", true);
              const pre = w.document.createElement("pre");
              pre.textContent = ["PHLAW COLLECTIONS", "Quality Guaranteed", "", `Receipt for order ${o.reference}`, dateTime(o.created_at), `${o.name}, ${o.phone}`, "",
                ...o.items.map((i: any) => `${i.quantity} x ${i.name} ${i.option}  ${ksh(i.total)}`), "", `Discount ${ksh(o.discount)}`, `Delivery ${ksh(o.delivery_fee)}`, `TOTAL ${ksh(o.total)}`, o.paid ? "PAID (prototype: simulated payment)" : "NOT PAID"].join("\n");
              w.document.body.appendChild(pre); w.print();
            }}>Print receipt</button>
          </div>
        )}
      </Modal>
    </div>
  );
}

export function Inventory({ canChange }: { canChange: boolean }) {
  const [page, setPage] = useState(1);
  const [q, setQ] = useState("");
  const [low, setLow] = useState(false);
  const [history, setHistory] = useState(false);
  const [editing, setEditing] = useState<any>(null);
  const client = useQueryClient();
  const { notify } = useStore();
  const list = useQuery({ queryKey: ["admin", "inventory", history, page, q, low], placeholderData: keepPreviousData,
    queryFn: () => api(history ? `admin/movements/?page=${page}` : `admin/inventory/?page=${page}&q=${encodeURIComponent(q)}${low ? "&low=1" : ""}`) });
  const save = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    try {
      await api("admin/inventory/", "POST", { variant_id: editing.id, change: Number(f.get("change")), reason: f.get("reason") });
      await client.invalidateQueries({ queryKey: ["admin"] }); setEditing(null); notify("Stock updated");
    } catch (err) { notify((err as Error).message, true); }
  };
  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        <h1 className="mr-auto">Inventory</h1>
        {!history && <>
          <input type="search" className="field !w-48" placeholder="SKU or name" aria-label="Search stock" value={q} onChange={(e) => { setQ(e.target.value); setPage(1); }} />
          <label className="flex gap-2 text-sm"><input type="checkbox" className="accent-brand" checked={low} onChange={(e) => { setLow(e.target.checked); setPage(1); }} /> Low stock only</label>
        </>}
        <button className="btn-line" onClick={() => { setHistory(!history); setPage(1); }}>{history ? "Stock levels" : "Movement history"}</button>
      </div>
      {list.error ? <ErrorState error={list.error} /> : !list.data ? <Loading /> : (
        <div className="panel">
          {history
            ? <Table rows={list.data.results} columns={[{ key: "created_at", label: "When", format: "date" }, { key: "item", label: "Item" }, { key: "sku", label: "SKU" }, { key: "change", label: "Change" }, { key: "stock_after", label: "Stock after" }, { key: "reason", label: "Reason" }, { key: "reference", label: "Reference" }, { key: "by", label: "By" }]} />
            : <Table rows={list.data.results} columns={[{ key: "sku", label: "SKU" }, { key: "name", label: "Product" }, { key: "option", label: "Option" }, { key: "stock", label: "On hand" }, { key: "reserved", label: "Reserved" },
              { key: "available", label: "Available", render: (r) => <span className={r.available <= r.low_stock_at ? "font-bold text-brand" : ""}>{r.available}</span> }]}
              actions={canChange ? (row) => <button className="link" onClick={() => setEditing(row)}>Adjust</button> : undefined} />}
          <Pager page={page} count={list.data.count} set={setPage} />
        </div>
      )}
      <Modal open={!!editing} onClose={() => setEditing(null)} title="Adjust stock">
        {editing && <form onSubmit={save} className="space-y-3">
          <p>{editing.name} {editing.option}. On hand: <strong>{editing.stock}</strong></p>
          <Field label="Change (use a minus to remove)"><input name="change" type="number" required className="field" /></Field>
          <Field label="Reason"><input name="reason" required maxLength={30} className="field" placeholder="restock, damaged, count" /></Field>
          <button className="btn-red w-full">Update stock</button>
        </form>}
      </Modal>
    </div>
  );
}

export function Staff() {
  const q = useQuery({ queryKey: ["admin", "staff"], queryFn: () => api("admin/staff/") });
  const { notify } = useStore();
  const save = async (body: object) => {
    try { await api("admin/staff/", "POST", body); await q.refetch(); notify("Staff saved"); return true; }
    catch (e) { notify((e as Error).message, true); return false; }
  };
  if (q.error) return <ErrorState error={q.error} />;
  if (!q.data) return <Loading />;
  return (
    <div className="space-y-3">
      <h1>Staff roles</h1>
      <p className="text-sm text-muted">Manager: everything except staff. Catalog: products and banners. Fulfilment: orders and stock. Support: customers, reviews, messages.</p>
      <div className="panel"><Table rows={q.data.results} columns={[{ key: "name", label: "Name" }, { key: "email", label: "Email" }, { key: "role", label: "Role" }, { key: "active", label: "Active", format: "bool" }]}
        actions={(s) => s.role !== "owner" && <button className="link" onClick={() => save({ email: s.email, role: s.role, active: !s.active })}>{s.active ? "Deactivate" : "Reactivate"}</button>} /></div>
      <form className="panel grid gap-3 p-4 sm:grid-cols-2" onSubmit={async (e) => {
        e.preventDefault(); const form = e.currentTarget;
        if (await save(Object.fromEntries(new FormData(form)))) form.reset();
      }}>
        <h2 className="sm:col-span-2">Add staff or change a role</h2>
        <Field label="Work email"><input name="email" type="email" required className="field" /></Field>
        <Field label="Role"><select name="role" required className="field">{q.data.roles.map((r: string) => <option key={r}>{r}</option>)}</select></Field>
        <Field label="Name (new staff)"><input name="name" className="field" /></Field>
        <Field label="Temporary password (new staff)"><input name="password" type="password" className="field" autoComplete="new-password" /></Field>
        <button className="btn-red">Save</button>
      </form>
    </div>
  );
}

export function Reports() {
  return (
    <div className="space-y-3">
      <h1>Reports and exports</h1>
      <div className="grid gap-3 sm:grid-cols-3">
        {[["orders", "Orders", "Every order with totals and status."], ["products", "Products", "Catalogue with prices and stock."], ["customers", "Customers", "Accounts, order count and spend."]].map(([kind, title, text]) => (
          <a key={kind} href={`/api/admin/reports/${kind}/`} download className="panel p-4 hover:border-ink"><h2>{title}</h2><p className="text-sm text-muted">{text}</p><p className="link mt-2">Download CSV</p></a>
        ))}
      </div>
    </div>
  );
}
