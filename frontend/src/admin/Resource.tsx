import { keepPreviousData, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState, type FormEvent, type ReactNode } from "react";
import { Field, ErrorState, Loading, Modal } from "../components/ui";
import { api, dateTime, ksh } from "../lib/api";
import { useStore } from "../lib/store";

export type FieldType = "text" | "number" | "textarea" | "checkbox" | "select" | "datetime" | "list" | "password";
export interface FieldDef {
  name: string; label: string; type?: FieldType; required?: boolean; hint?: string;
  options?: [string | number, string][]; source?: "categories" | "parents" | "products";
}
export interface Column { key: string; label: string; format?: "money" | "bool" | "date" | "json"; render?: (row: any) => ReactNode }
export interface Config {
  path: string; title: string; columns: Column[]; fields?: FieldDef[]; search?: boolean; create?: boolean; remove?: boolean;
  filters?: { name: string; label: string; options: [string, string][] }[];
}

export function Pager({ page, count, size = 25, set }: { page: number; count: number; size?: number; set: (p: number) => void }) {
  const pages = Math.max(1, Math.ceil(count / size));
  return (
    <div className="flex items-center justify-end gap-3 p-3 text-sm">
      <span>{count} record{count === 1 ? "" : "s"}, page {page} of {pages}</span>
      <button className="btn-line btn-sm" disabled={page <= 1} onClick={() => set(page - 1)}>Previous</button>
      <button className="btn-line btn-sm" disabled={page >= pages} onClick={() => set(page + 1)}>Next</button>
    </div>
  );
}

export function Table({ columns, rows, actions }: { columns: Column[]; rows: any[]; actions?: (row: any) => ReactNode }) {
  const cell = (c: Column, row: any) => {
    if (c.render) return c.render(row);
    const v = row[c.key];
    if (c.format === "money") return ksh(v ?? 0);
    if (c.format === "bool") return v ? "Yes" : "No";
    if (c.format === "date") return v ? dateTime(v) : "—";
    if (c.format === "json") return <code className="text-xs">{JSON.stringify(v)}</code>;
    return String(v ?? "");
  };
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead><tr className="border-b-2 border-ink">{columns.map((c) => <th key={c.key} className="px-3 py-2 whitespace-nowrap">{c.label}</th>)}{actions && <th className="px-3 py-2"><span className="sr-only">Actions</span></th>}</tr></thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id} className="border-b border-line">
              {columns.map((c) => <td key={c.key} className="px-3 py-2 align-middle">{cell(c, row)}</td>)}
              {actions && <td className="px-3 py-2 text-right whitespace-nowrap">{actions(row)}</td>}
            </tr>
          ))}
          {!rows.length && <tr><td className="px-3 py-8 text-center text-muted" colSpan={columns.length + 1}>Nothing here yet.</td></tr>}
        </tbody>
      </table>
    </div>
  );
}

export function useOptions(source?: FieldDef["source"]) {
  return useQuery({
    queryKey: ["admin", "options", source], enabled: !!source,
    queryFn: async (): Promise<[number, string][]> => {
      if (source === "products") return (await api("admin/products/?page_size=500&is_archived=false")).results.map((p: any) => [p.id, p.name]);
      const rows = (await api("admin/categories/?page_size=500")).results;
      return rows.filter((c: any) => (source === "parents" ? !c.parent : c.parent))
        .map((c: any) => [c.id, source === "parents" ? c.name : `${c.parent_name} / ${c.name}`]);
    },
  }).data;
}

const toLocal = (iso?: string) => iso ? new Date(new Date(iso).getTime() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16) : "";

export function Input({ def, value }: { def: FieldDef; value: any }) {
  const options = useOptions(def.source) ?? def.options;
  const common = { name: def.name, required: def.required, className: "field" };
  if (def.type === "checkbox") return <label className="flex items-center gap-2 text-sm"><input type="checkbox" name={def.name} defaultChecked={value ?? true} className="size-4 accent-brand" /> {def.label}</label>;
  return (
    <Field label={def.label} hint={def.hint} wide={def.type === "textarea"}>
      {def.type === "textarea" ? <textarea {...common} rows={3} className="field py-2" defaultValue={value ?? ""} />
        : def.type === "select" || def.source ? (
          <select {...common} key={options?.length} defaultValue={value ?? ""}><option value="">Choose…</option>{options?.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select>
        ) : <input {...common} type={def.type === "datetime" ? "datetime-local" : def.type === "number" ? "number" : def.type === "password" ? "password" : "text"} min={def.type === "number" ? 0 : undefined}
          defaultValue={def.type === "datetime" ? toLocal(value) : def.type === "list" ? (value ?? []).join(", ") : value ?? ""} />}
    </Field>
  );
}

export function readForm(form: HTMLFormElement, fields: FieldDef[]) {
  const data = new FormData(form);
  return Object.fromEntries(fields.map((f) => {
    const raw = String(data.get(f.name) ?? "").trim();
    if (f.type === "checkbox") return [f.name, data.has(f.name)];
    if (f.type === "list") return [f.name, raw.split(",").map((x) => x.trim()).filter(Boolean)];
    if (f.type === "datetime") return [f.name, raw ? new Date(raw).toISOString() : f.name === "starts_at" ? new Date().toISOString() : null];
    if (f.type === "number" || f.source) return [f.name, raw === "" ? null : Number(raw)];
    return [f.name, raw];
  }));
}

export default function Resource({ config, canChange }: { config: Config; canChange: boolean }) {
  const [page, setPage] = useState(1);
  const [q, setQ] = useState("");
  const [filters, setFilters] = useState<Record<string, string>>({});
  const [editing, setEditing] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const client = useQueryClient();
  const { notify } = useStore();
  useEffect(() => { setPage(1); setQ(""); setFilters({}); setEditing(null); }, [config.path]);
  const params = new URLSearchParams({ page: String(page), ...(q ? { q } : {}), ...filters });
  const list = useQuery({ queryKey: ["admin", config.path, params.toString()], placeholderData: keepPreviousData, queryFn: () => api(`admin/${config.path}/?${params}`) });
  const refresh = () => client.invalidateQueries({ queryKey: ["admin"] });

  const save = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const body = readForm(e.currentTarget, config.fields!);
    setBusy(true);
    try {
      await api(`admin/${config.path}/${editing.id ? `${editing.id}/` : ""}`, editing.id ? "PATCH" : "POST", body);
      await refresh(); setEditing(null); notify("Saved");
    } catch (err) { notify((err as Error).message, true); }
    finally { setBusy(false); }
  };
  const remove = async (row: any) => {
    if (!confirm("Delete this record? This cannot be undone.")) return;
    try { await api(`admin/${config.path}/${row.id}/`, "DELETE"); await refresh(); notify("Deleted"); }
    catch (err) { notify((err as Error).message, true); }
  };

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        <h1 className="mr-auto">{config.title}</h1>
        {config.search && <input type="search" aria-label="Search" placeholder="Search" className="field !w-48" value={q} onChange={(e) => { setQ(e.target.value); setPage(1); }} />}
        {config.filters?.map((f) => (
          <select key={f.name} aria-label={f.label} className="field !w-auto" value={filters[f.name] ?? ""} onChange={(e) => { setFilters({ ...filters, [f.name]: e.target.value }); setPage(1); }}>
            <option value="">{f.label}</option>{f.options.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
          </select>
        ))}
        {canChange && config.create && <button className="btn-red" onClick={() => setEditing({})}>Add new</button>}
      </div>
      {list.error ? <ErrorState error={list.error} /> : !list.data ? <Loading /> : (
        <div className="panel">
          <Table columns={config.columns} rows={list.data.results} actions={canChange && config.fields ? (row) => (
            <>
              <button className="link" onClick={() => setEditing(row)}>Edit</button>
              {config.remove && <button className="ml-3 text-brand underline" onClick={() => remove(row)}>Delete</button>}
            </>
          ) : undefined} />
          <Pager page={page} count={list.data.count} set={setPage} />
        </div>
      )}
      <Modal open={!!editing} onClose={() => setEditing(null)} title={editing?.id ? "Edit" : "Add new"}>
        {editing && (
          <form onSubmit={save} className="grid gap-3 sm:grid-cols-2">
            {config.fields!.map((f) => <Input key={f.name} def={f} value={editing[f.name]} />)}
            <button className="btn-red sm:col-span-2" disabled={busy}>Save</button>
          </form>
        )}
      </Modal>
    </div>
  );
}
