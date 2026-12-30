import * as Dialog from "@radix-ui/react-dialog";
import { Star, X } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { Link } from "react-router-dom";

export function Modal({ open, onClose, title, children, side }: {
  open: boolean; onClose: () => void; title: string; children: ReactNode; side?: boolean;
}) {
  return (
    <Dialog.Root open={open} onOpenChange={(o) => !o && onClose()}>
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 z-50 bg-black/45" />
        <Dialog.Content aria-describedby={undefined}
          className={side
            ? "fixed inset-y-0 right-0 z-50 flex w-[min(92vw,24rem)] flex-col bg-white"
            : "fixed inset-x-0 bottom-0 z-50 flex max-h-[92vh] flex-col rounded-t-2xl bg-white sm:inset-auto sm:top-1/2 sm:left-1/2 sm:w-[min(92vw,34rem)] sm:-translate-x-1/2 sm:-translate-y-1/2 sm:rounded-2xl"}>
          <div className="flex items-center justify-between border-b border-line px-4 py-2">
            <Dialog.Title className="font-display font-bold text-ink">{title}</Dialog.Title>
            <Dialog.Close className="grid size-11 place-items-center" aria-label="Close"><X size={20} /></Dialog.Close>
          </div>
          <div className="overflow-y-auto p-4">{children}</div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

export function Field({ label, children, hint, wide }: { label: string; children: ReactNode; hint?: string; wide?: boolean }) {
  return (
    <label className={`block cursor-auto text-sm font-medium text-ink ${wide ? "sm:col-span-2" : ""}`}>
      <span className="mb-1 block">{label}</span>
      {children}
      {hint && <span className="mt-1 block text-xs font-normal text-muted">{hint}</span>}
    </label>
  );
}

export function Stars({ value, count }: { value: number; count?: number }) {
  return (
    <span className="inline-flex items-center gap-1 text-[13px] text-muted">
      <Star size={14} className={value ? "fill-tag text-tag" : "text-line"} aria-hidden />
      {count === 0 ? "No reviews yet" : <><span className="font-semibold text-ink">{value.toFixed(1)}</span>{count != null && `(${count})`}<span className="sr-only">out of 5</span></>}
    </span>
  );
}

export const Loading = ({ label = "Loading" }: { label?: string }) => (
  <div role="status" className="grid place-items-center py-16">
    <span className="size-8 animate-spin rounded-full border-3 border-line border-t-brand" />
    <span className="sr-only">{label}</span>
  </div>
);

export const CardSkeletons = ({ n = 8 }: { n?: number }) => (
  <div className="grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-4" aria-hidden>
    {Array.from({ length: n }, (_, i) => <div key={i} className="panel aspect-[3/4] animate-pulse bg-white" />)}
  </div>
);

export function Empty({ title, children, to, action }: { title: string; children?: ReactNode; to?: string; action?: string }) {
  return (
    <div className="panel mx-auto my-6 max-w-lg p-8 text-center">
      <h2 className="mb-2">{title}</h2>
      <div className="text-muted">{children}</div>
      {to && <Link to={to} className="btn-red mt-5">{action}</Link>}
    </div>
  );
}

export function ErrorState({ error, retry }: { error: Error; retry?: () => void }) {
  return (
    <div role="alert" className="panel mx-auto my-6 max-w-lg p-8 text-center">
      <h2 className="mb-2">This did not load</h2>
      <p className="text-muted">{error.message}</p>
      {retry && <button className="btn-black mt-5" onClick={retry}>Try again</button>}
    </div>
  );
}

export function Countdown({ to }: { to: string }) {
  const [now, setNow] = useState(Date.now());
  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(t); }, []);
  const left = Math.max(0, new Date(to).getTime() - now) / 1000;
  if (!left) return <span className="font-semibold">Ended</span>;
  const d = Math.floor(left / 86400);
  const parts = [Math.floor(left / 3600) % 24, Math.floor(left / 60) % 60, Math.floor(left % 60)].map((n) => String(n).padStart(2, "0"));
  return <span className="font-semibold tabular-nums">Ends in {d > 0 && `${d}d `}{parts.join(":")}</span>;
}
