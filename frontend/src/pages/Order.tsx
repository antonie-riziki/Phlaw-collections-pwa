import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Check } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { ErrorState, Field, Loading } from "../components/ui";
import { api, ApiError, dateTime, ksh } from "../lib/api";
import { useStore } from "../lib/store";
import type { Order as OrderType } from "../lib/types";

const STEPS = [["pending", "Pending"], ["confirmed", "Confirmed"], ["processing", "Processing"], ["packed", "Packed"], ["dispatched", "Dispatched"], ["delivered", "Delivered"]];

function Timeline({ order }: { order: OrderType }) {
  const stopped = ["cancelled", "payment_failed", "refunded"].includes(order.status);
  const reached = Math.max(...order.events.map((e) => STEPS.findIndex(([s]) => s === e.status)));
  const steps = stopped ? [...STEPS.slice(0, reached + 1), [order.status, order.status_label]] : STEPS;
  return (
    <ol>
      {steps.map(([status, label], i) => {
        const event = [...order.events].reverse().find((e) => e.status === status);
        const done = stopped || i <= reached;
        const bad = stopped && status === order.status;
        return (
          <li key={status} className="flex gap-3" aria-current={status === order.status ? "step" : undefined}>
            <div className="flex flex-col items-center">
              <span className={`grid size-7 place-items-center rounded-full border-2 ${bad ? "border-brand bg-brand text-white" : done ? "border-good bg-good text-white" : "border-line bg-white"}`}>{done && !bad && <Check size={15} />}</span>
              {i < steps.length - 1 && <span className={`w-0.5 flex-1 ${i < reached ? "bg-good" : "bg-line"}`} />}
            </div>
            <div className="pb-5">
              <p className={`font-semibold ${done ? "text-ink" : "text-muted"}`}>{label}</p>
              {event && <p className="text-sm text-muted">{event.note} {dateTime(event.at)}</p>}
            </div>
          </li>
        );
      })}
    </ol>
  );
}

function Payment({ order, refresh }: { order: OrderType; refresh: (o?: OrderType) => void }) {
  const { notify } = useStore();
  const [session, setSession] = useState<{ message: string; provider_ref: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const run = async (fn: () => Promise<void>) => {
    setBusy(true);
    try { await fn(); } catch (e) { notify((e as Error).message, true); refresh(); } finally { setBusy(false); }
  };
  const start = (method: string) => run(async () => { setSession(await api(`orders/${order.reference}/pay/`, "POST", { method })); });
  const finish = (outcome: string) => run(async () => {
    const next = await api<OrderType>(`orders/${order.reference}/simulate/`, "POST", { outcome });
    setSession(null); refresh(next);
    notify(outcome === "success" ? "Simulated payment approved" : "Simulated payment declined", outcome !== "success");
  });
  return (
    <section className="rounded-xl border-2 border-dashed border-ink bg-tag/25 p-4">
      <h2>Simulated payment</h2>
      <p className="mb-3 text-sm">This is a prototype. Nothing is charged, no M-Pesa prompt is sent and no card details are taken.</p>
      {!session || order.status !== "pending" ? (
        <div className="flex flex-wrap gap-2">
          <button className="btn-red" disabled={busy} onClick={() => start(order.payment_method)}>
            {order.status === "payment_failed" ? "Try again" : "Pay"} {ksh(order.total)} with {order.payment_method === "mpesa" ? "M-Pesa" : "card"}
          </button>
          <button className="btn-line" disabled={busy} onClick={() => start(order.payment_method === "mpesa" ? "card" : "mpesa")}>Use {order.payment_method === "mpesa" ? "card" : "M-Pesa"} instead</button>
        </div>
      ) : (
        <div>
          <p className="mb-2 font-medium">{session.message} Reference {session.provider_ref}. Choose what the customer does:</p>
          <div className="flex flex-wrap gap-2">
            <button className="btn bg-good text-white" disabled={busy} onClick={() => finish("success")}>Simulate approval</button>
            <button className="btn-line" disabled={busy} onClick={() => finish("fail")}>Simulate decline</button>
          </div>
        </div>
      )}
    </section>
  );
}

export default function OrderPage() {
  const { reference = "" } = useParams();
  const placed = useLocation().state?.placed;
  const client = useQueryClient();
  const navigate = useNavigate();
  const { notify } = useStore();
  const order = useQuery({ queryKey: ["orders", reference], queryFn: () => api<OrderType>(`orders/${reference}/`), refetchInterval: 30_000 });
  useEffect(() => { document.title = `Order ${reference} | Phlaw Collections`; }, [reference]);
  useEffect(() => { if ((order.error as ApiError | null)?.code === "verify") navigate(`/track?ref=${reference}`, { replace: true }); }, [order.error]);
  if (order.error) return <ErrorState error={order.error} retry={() => order.refetch()} />;
  const o = order.data;
  if (!o) return <Loading />;
  const refresh = (next?: OrderType) => next ? client.setQueryData(["orders", reference], next) : order.refetch();
  const needsPayment = o.payment_method !== "cod" && ["pending", "payment_failed"].includes(o.status);
  const cancel = async () => {
    if (!confirm("Cancel this order?")) return;
    try { refresh(await api(`orders/${reference}/cancel/`, "POST")); notify("Order cancelled"); }
    catch (e) { notify((e as Error).message, true); }
  };
  const paid = o.paid ? "Paid (simulated)" : o.payment_method === "cod" ? "Pay on delivery" : o.payment_status === "refunded" ? "Refunded (simulated)" : "Not paid";

  return (
    <div className="mx-auto max-w-4xl space-y-4">
      <div>
        <h1>{placed ? (needsPayment ? "Order placed, one step left" : "Thank you, your order is in") : `Order ${o.reference}`}</h1>
        <p className="text-muted">Order number <strong className="text-ink">{o.reference}</strong>, placed {dateTime(o.created_at)}. Keep the number to track it.{o.is_mock && " This is demo data."}</p>
      </div>
      {needsPayment && <Payment order={o} refresh={refresh} />}
      <div className="grid gap-4 md:grid-cols-2">
        <section className="panel p-4">
          <h2 className="mb-3">Progress</h2>
          {!["delivered", "cancelled", "refunded", "payment_failed"].includes(o.status) && o.eta && <p className="mb-3 text-sm">Estimated delivery: {o.eta} after confirmation.</p>}
          <Timeline order={o} />
        </section>
        <section className="panel space-y-3 p-4">
          <h2>Receipt</h2>
          <ul className="space-y-2">
            {o.items.map((i) => (
              <li key={i.sku} className="flex gap-2 text-sm">
                <img src={i.image} alt="" className="size-12 rounded" />
                <span className="flex-1">{i.quantity} × {i.slug ? <Link to={`/product/${i.slug}`}>{i.name}</Link> : i.name}<span className="block text-muted">{i.option}</span></span>
                <span className="whitespace-nowrap">{ksh(i.total)}</span>
              </li>
            ))}
          </ul>
          <dl className="border-t border-line pt-2 text-sm">
            {[["Subtotal", ksh(o.subtotal)], ["Discount", `−${ksh(o.discount)}`], ["Delivery", ksh(o.delivery_fee)], ["Total", ksh(o.total)], ["Payment", paid]].map(([k, v]) => (
              <div key={k} className={`flex justify-between py-0.5 ${k === "Total" ? "font-bold text-ink" : ""}`}><dt>{k}</dt><dd>{v}</dd></div>
            ))}
          </dl>
          <p className="text-sm text-muted">{o.name}, {o.phone}<br />{[o.address, o.estate, o.town, o.county].filter(Boolean).join(", ")}{o.instructions && <><br />{o.instructions}</>}</p>
          <div className="no-print flex flex-wrap gap-2">
            <button className="btn-line" onClick={() => print()}>Print receipt</button>
            {["pending", "payment_failed", "confirmed"].includes(o.status) && <button className="btn-line" onClick={cancel}>Cancel order</button>}
            <Link to="/shop" className="btn-black">Keep shopping</Link>
          </div>
        </section>
      </div>
    </div>
  );
}

export function Track() {
  const [params] = useSearchParams();
  const [reference, setReference] = useState(params.get("ref") ?? "");
  const [phone, setPhone] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();
  const client = useQueryClient();
  useEffect(() => { document.title = "Track an order | Phlaw Collections"; }, []);
  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      const order = await api<OrderType>("orders/lookup/", "POST", { reference, phone });
      client.setQueryData(["orders", order.reference], order);
      navigate(`/orders/${order.reference}`);
    } catch (err) { setError((err as Error).message); }
  };
  return (
    <form onSubmit={submit} className="panel mx-auto max-w-md space-y-3 p-5">
      <h1>Track an order</h1>
      <p className="text-muted">Enter the order number and the phone number used at checkout.</p>
      <Field label="Order number"><input className="field uppercase" required value={reference} onChange={(e) => setReference(e.target.value)} placeholder="PHL-XXXXXXXX" /></Field>
      <Field label="Phone number"><input className="field" type="tel" required value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="0712 345 678" /></Field>
      {error && <p role="alert" className="text-sm font-semibold text-brand">{error}</p>}
      <button className="btn-red w-full">Track order</button>
    </form>
  );
}
