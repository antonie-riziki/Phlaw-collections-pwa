import { Delete, MessageCircle, Phone, Send, X } from "lucide-react";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { Link, useLocation } from "react-router-dom";
import { api, ksh } from "../lib/api";
import { useShop } from "../lib/store";
import type { Card } from "../lib/types";
import { Modal } from "./ui";

function DialPad({ open, onClose }: { open: boolean; onClose: () => void }) {
  const support = useShop().data?.support;
  const [number, setNumber] = useState("");
  useEffect(() => { if (open && support) setNumber(support.phone); }, [open, support]);
  const tel = number.replace(/[^\d+*#]/g, "");
  return (
    <Modal open={open} onClose={onClose} title="Call customer support">
      <div className="mx-auto max-w-64">
        <div className="flex items-center gap-1 border-b-2 border-ink">
          <input value={number} onChange={(e) => setNumber(e.target.value.replace(/[^\d+*# ]/g, ""))} inputMode="tel" aria-label="Phone number"
            className="min-w-0 flex-1 py-2 text-center font-display text-2xl outline-none" />
          <button onClick={() => setNumber(number.slice(0, -1))} aria-label="Backspace" className="grid size-11 place-items-center"><Delete size={20} /></button>
        </div>
        <div className="my-3 grid grid-cols-3 gap-2">
          {["1", "2", "3", "4", "5", "6", "7", "8", "9", "*", "0", "#"].map((k) => (
            <button key={k} onClick={() => setNumber((n) => n + k)} className="h-14 rounded-full bg-paper font-display text-xl font-semibold hover:bg-line">{k}</button>
          ))}
        </div>
        <div className="flex gap-2">
          <button className="btn-line" onClick={() => setNumber("")}>Clear</button>
          <a href={tel ? `tel:${tel}` : undefined} aria-disabled={!tel} className="btn flex-1 bg-good text-white"><Phone size={17} /> Call</a>
        </div>
        {number !== support?.phone && <button className="link mt-3 text-sm" onClick={() => setNumber(support?.phone ?? "")}>Use the support number</button>}
        {support && (
          <a className="btn-line mt-3 w-full" target="_blank" rel="noreferrer" href={`https://wa.me/${support.whatsapp}?text=${encodeURIComponent("Hello Phlaw Collections, I need help with ")}`}>
            <MessageCircle size={17} /> Chat on WhatsApp
          </a>
        )}
      </div>
    </Modal>
  );
}

interface Turn { me?: boolean; text: string; products?: Card[]; links?: { label: string; to: string }[]; chips?: string[] }

function Assistant({ onClose }: { onClose: () => void }) {
  const [turns, setTurns] = useState<Turn[]>([{
    text: "Hi, I am the Phlaw shopping assistant (an automated demo). What are you shopping for?",
    chips: ["Kitchen essentials under KSh 5,000", "School shoes", "Delivery to Kisumu", "Return policy", "Track my order"],
  }]);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const end = useRef<HTMLDivElement>(null);
  const location = useLocation();
  useEffect(() => { end.current?.scrollIntoView({ block: "end" }); }, [turns, busy]);

  const send = async (message: string) => {
    if (!message.trim() || busy) return;
    setTurns((t) => [...t, { me: true, text: message }]);
    setText("");
    setBusy(true);
    try {
      const product = location.pathname.match(/^\/product\/([^/]+)/)?.[1];
      const r = await api("assistant/", "POST", { message, context: { product } });
      setTurns((t) => [...t, { text: r.reply, products: r.products, links: r.links, chips: r.chips }]);
    } catch (e) {
      setTurns((t) => [...t, { text: (e as Error).message }]);
    } finally { setBusy(false); }
  };

  return (
    <section aria-label="Shopping assistant" onKeyDown={(e) => e.key === "Escape" && onClose()}
      className="fixed inset-x-2 bottom-16 z-40 flex h-[min(34rem,75dvh)] flex-col overflow-hidden rounded-2xl border border-line bg-white shadow-2xl sm:left-auto sm:w-96 lg:right-5 lg:bottom-5">
      <div className="flex items-center justify-between bg-ink px-4 py-1 text-white">
        <h2 className="text-base text-white">Shopping assistant</h2>
        <button onClick={onClose} aria-label="Close assistant" className="grid size-10 place-items-center"><X size={20} /></button>
      </div>
      <div className="flex-1 space-y-3 overflow-y-auto p-3" aria-live="polite">
        {turns.map((t, i) => (
          <div key={i} className={t.me ? "flex justify-end" : ""}>
            <div className={t.me ? "max-w-[85%] rounded-2xl rounded-br-sm bg-brand px-3 py-2 text-sm text-white" : "text-sm"}>
              <p className={t.me ? "" : "max-w-[92%] rounded-2xl rounded-bl-sm bg-paper px-3 py-2"}>{t.text}</p>
              {!!t.products?.length && (
                <div className="rail mt-2">
                  {t.products.map((p) => (
                    <Link key={p.id} to={`/product/${p.slug}`} className="w-32 rounded-lg border border-line p-1.5">
                      <img src={p.image} alt="" className="aspect-square w-full rounded" />
                      <p className="line-clamp-2 text-xs leading-tight">{p.name}</p>
                      <p className="font-semibold text-ink">{ksh(p.price)}</p>
                    </Link>
                  ))}
                </div>
              )}
              <div className="mt-1 flex flex-wrap gap-2">
                {t.links?.map((l) => <Link key={l.to} to={l.to} className="link text-sm">{l.label}</Link>)}
                {t.chips?.map((c) => <button key={c} className="chip text-xs" onClick={() => send(c)}>{c}</button>)}
              </div>
            </div>
          </div>
        ))}
        {busy && <p className="text-sm text-muted">Checking the catalogue…</p>}
        <div ref={end} />
      </div>
      <form className="flex gap-2 border-t border-line p-2" onSubmit={(e: FormEvent) => { e.preventDefault(); send(text); }}>
        <input value={text} onChange={(e) => setText(e.target.value)} maxLength={300} placeholder="Ask about products or delivery" aria-label="Message" className="field" autoFocus />
        <button className="btn-red" aria-label="Send" disabled={busy}><Send size={17} /></button>
      </form>
    </section>
  );
}

export default function Floating() {
  const [chat, setChat] = useState(false);
  const [dial, setDial] = useState(false);
  const { pathname } = useLocation();
  // Product pages have a fixed buy bar on phones, so the buttons sit above it.
  const lift = pathname.startsWith("/product/") ? "bottom-36" : "bottom-18";
  return (
    <>
      {!chat && (
        <div className={`no-print fixed right-3 ${lift} z-30 flex flex-col gap-2 lg:right-5 lg:bottom-5`}>
          <button onClick={() => setDial(true)} aria-label="Call customer support" className="grid size-12 place-items-center rounded-full border border-line bg-white text-ink shadow-lg"><Phone size={20} /></button>
          <button onClick={() => setChat(true)} aria-label="Open shopping assistant" className="grid size-12 place-items-center rounded-full bg-brand text-white shadow-lg"><MessageCircle size={21} /></button>
        </div>
      )}
      {chat && <Assistant onClose={() => setChat(false)} />}
      <DialPad open={dial} onClose={() => setDial(false)} />
    </>
  );
}
