import { useQuery } from "@tanstack/react-query";
import { useEffect } from "react";
import { Link, Navigate, NavLink, Route, Routes } from "react-router-dom";
import { Empty, ErrorState, Loading } from "../components/ui";
import { api, ksh } from "../lib/api";
import { useStore } from "../lib/store";
import { Inventory, Orders, Overview, Reports, Staff } from "./Panels";
import Products from "./Products";
import Resource, { type Config } from "./Resource";

const active = { name: "is_active", label: "Active", type: "checkbox" as const };
const windowFields = [{ name: "starts_at", label: "Starts", type: "datetime" as const }, { name: "ends_at", label: "Ends", type: "datetime" as const }, active];
const yesNo = (name: string, label: string) => ({ name, label, options: [["true", "Yes"], ["false", "No"]] as [string, string][] });

const RESOURCES: Record<string, Config> = {
  categories: { path: "categories", title: "Categories and subcategories", search: true, create: true, remove: true,
    columns: [{ key: "name", label: "Name" }, { key: "parent_name", label: "Parent" }, { key: "position", label: "Order" }, { key: "is_active", label: "Active", format: "bool" }],
    fields: [{ name: "name", label: "Name", required: true }, { name: "slug", label: "Web address name", required: true, hint: "Lowercase with hyphens" }, { name: "parent", label: "Parent (empty for top level)", source: "parents" }, { name: "description", label: "Description" }, { name: "image", label: "Image URL" }, { name: "position", label: "Order", type: "number", required: true }, active] },
  collections: { path: "collections", title: "Rooms and bundles", create: true, remove: true,
    columns: [{ key: "name", label: "Name" }, { key: "kind", label: "Kind" }, { key: "bundle_percent", label: "Discount %" }, { key: "products", label: "Products", render: (r) => r.products.length }],
    fields: [{ name: "name", label: "Name", required: true }, { name: "slug", label: "Web address name", required: true }, { name: "kind", label: "Kind", type: "select", required: true, options: [["room", "Room"], ["bundle", "Bundle"]] }, { name: "bundle_percent", label: "Bundle discount %", type: "number", required: true }, { name: "description", label: "Description" }, { name: "image", label: "Image URL" }, { name: "position", label: "Order", type: "number", required: true }] },
  coupons: { path: "coupons", title: "Discount codes", create: true, remove: true,
    columns: [{ key: "code", label: "Code" }, { key: "kind", label: "Type" }, { key: "value", label: "Value" }, { key: "min_subtotal", label: "Minimum", format: "money" }, { key: "used_count", label: "Used" }, { key: "is_active", label: "Active", format: "bool" }],
    fields: [{ name: "code", label: "Code", required: true }, { name: "kind", label: "Type", type: "select", required: true, options: [["percent", "Percentage"], ["fixed", "Fixed amount"], ["free_delivery", "Free delivery"]] }, { name: "value", label: "Percent or KSh", type: "number", required: true }, { name: "min_subtotal", label: "Minimum order (KSh)", type: "number", required: true }, { name: "description", label: "Description shown to shoppers" }, { name: "category", label: "Only this subcategory", source: "categories" }, { name: "product", label: "Only this product", source: "products" }, { name: "usage_limit", label: "Usage limit", type: "number" }, ...windowFields] },
  "flash-deals": { path: "flash-deals", title: "Flash sales", create: true, remove: true,
    columns: [{ key: "product_name", label: "Product" }, { key: "price", label: "Flash price", format: "money" }, { key: "ends_at", label: "Ends", format: "date" }, { key: "is_active", label: "Active", format: "bool" }],
    fields: [{ name: "product", label: "Product", source: "products", required: true }, { name: "price", label: "Flash price (KSh)", type: "number", required: true }, ...windowFields] },
  banners: { path: "banners", title: "Banners and campaigns", create: true, remove: true,
    columns: [{ key: "placement", label: "Placement" }, { key: "title", label: "Title" }, { key: "link", label: "Link" }, { key: "is_active", label: "Active", format: "bool" }],
    fields: [{ name: "placement", label: "Placement", type: "select", required: true, options: [["announcement", "Announcement bar"], ["hero", "Hero"], ["campaign", "Campaign"]] }, { name: "title", label: "Title", required: true }, { name: "subtitle", label: "Subtitle" }, { name: "cta_label", label: "Button label" }, { name: "link", label: "Link (e.g. /shop?flag=deals)" }, { name: "image", label: "Image URL" }, { name: "position", label: "Order", type: "number", required: true }, ...windowFields] },
  zones: { path: "zones", title: "Delivery zones", create: true, remove: true,
    columns: [{ key: "name", label: "Zone" }, { key: "fee", label: "Fee", format: "money" }, { key: "days_min", label: "Days from" }, { key: "days_max", label: "Days to" }, { key: "counties", label: "Counties", render: (z) => z.counties.length }, { key: "cod_allowed", label: "Cash on delivery", format: "bool" }],
    fields: [{ name: "name", label: "Zone name", required: true }, { name: "counties", label: "Counties, separated by commas", type: "list" }, { name: "fee", label: "Fee (KSh)", type: "number", required: true }, { name: "free_over", label: "Free over (KSh)", type: "number" }, { name: "days_min", label: "Fastest days", type: "number", required: true }, { name: "days_max", label: "Slowest days", type: "number", required: true }, { name: "cod_allowed", label: "Cash on delivery allowed", type: "checkbox" }, active] },
  payments: { path: "payments", title: "Payment records",
    columns: [{ key: "created_at", label: "When", format: "date" }, { key: "reference", label: "Order" }, { key: "provider", label: "Provider" }, { key: "amount", label: "Amount", format: "money" }, { key: "status", label: "Status" }, { key: "receipt", label: "Receipt" }, { key: "needs_review", label: "Needs review", format: "bool" }] },
  reviews: { path: "reviews", title: "Customer reviews", search: true, filters: [yesNo("is_approved", "Approved?")],
    columns: [{ key: "product_name", label: "Product" }, { key: "name", label: "By" }, { key: "rating", label: "Stars" }, { key: "comment", label: "Comment" }, { key: "is_approved", label: "Shown", format: "bool" }],
    fields: [{ name: "is_approved", label: "Show this review in the shop", type: "checkbox" }] },
  messages: { path: "messages", title: "Customer support", filters: [{ name: "status", label: "Status", options: [["open", "Open"], ["replied", "Replied"], ["closed", "Closed"]] }],
    columns: [{ key: "created_at", label: "Received", format: "date" }, { key: "name", label: "Name" }, { key: "contact", label: "Contact" }, { key: "body", label: "Message" }, { key: "status", label: "Status" }, { key: "note", label: "Note" }],
    fields: [{ name: "status", label: "Status", type: "select", required: true, options: [["open", "Open"], ["replied", "Replied"], ["closed", "Closed"]] }, { name: "note", label: "Internal note", type: "textarea" }] },
  knowledge: { path: "knowledge", title: "Assistant knowledge", create: true, remove: true,
    columns: [{ key: "topic", label: "Topic" }, { key: "keywords", label: "Trigger words" }, { key: "answer", label: "Answer" }, { key: "is_active", label: "Active", format: "bool" }],
    fields: [{ name: "topic", label: "Topic", required: true }, { name: "keywords", label: "Trigger words, comma separated", required: true }, { name: "answer", label: "Answer", type: "textarea", required: true }, active] },
  audit: { path: "audit", title: "Audit log",
    columns: [{ key: "created_at", label: "When", format: "date" }, { key: "by", label: "Who" }, { key: "action", label: "Action" }, { key: "target", label: "Target" }, { key: "detail", label: "Detail", format: "json" }, { key: "ip", label: "IP" }] },
};

const CUSTOMERS: Config = { path: "customers", title: "Customers", search: true,
  columns: [{ key: "name", label: "Name" }, { key: "email", label: "Email" }, { key: "phone", label: "Phone" }, { key: "orders", label: "Orders" }, { key: "spent", label: "Spent", render: (r) => ksh(r.spent) }, { key: "joined", label: "Joined", format: "date" }] };

const NAV: [string, string][] = [["overview", "Overview"], ["orders", "Orders"], ["products", "Products"], ["categories", "Categories"], ["collections", "Rooms and bundles"],
  ["inventory", "Inventory"], ["customers", "Customers"], ["coupons", "Discount codes"], ["flash-deals", "Flash sales"], ["banners", "Banners"], ["zones", "Delivery"],
  ["payments", "Payments"], ["reviews", "Reviews"], ["messages", "Support"], ["knowledge", "Assistant"], ["staff", "Staff"], ["audit", "Audit log"], ["reports", "Reports"]];

export default function Admin() {
  const { user, userReady } = useStore();
  const session = useQuery({ queryKey: ["admin", "session", user?.email], enabled: !!user?.is_staff, queryFn: () => api("admin/session/") });
  useEffect(() => { document.title = "Store dashboard | Phlaw Collections"; }, []);
  if (!userReady) return <Loading />;
  if (!user?.is_staff) return <div className="p-4"><Empty title="Staff sign-in required" to="/account" action="Sign in">The dashboard is only for Phlaw staff accounts.</Empty></div>;
  if (session.error) return <ErrorState error={session.error} />;
  if (!session.data) return <Loading />;
  const can = (s: string) => session.data.view.includes(s);
  const change = (s: string) => session.data.change.includes(s);
  const page = (id: string) =>
    id === "overview" ? <Overview /> : id === "orders" ? <Orders canChange={change(id)} /> : id === "products" ? <Products canChange={change(id)} />
      : id === "inventory" ? <Inventory canChange={change(id)} /> : id === "staff" ? <Staff /> : id === "reports" ? <Reports />
      : <Resource key={id} config={id === "customers" ? CUSTOMERS : RESOURCES[id]} canChange={change(id)} />;
  const items = NAV.filter(([id]) => can(id));

  return (
    <div className="min-h-screen lg:flex">
      <aside className="no-print bg-ink text-white lg:sticky lg:top-0 lg:h-screen lg:w-52 lg:shrink-0 lg:overflow-y-auto">
        <div className="flex items-center justify-between p-3 lg:block">
          <p className="font-display font-bold">Phlaw dashboard</p>
          <Link to="/" className="text-sm text-white/70 underline">View shop</Link>
        </div>
        <nav aria-label="Dashboard" className="no-bar flex overflow-x-auto lg:block">
          {items.map(([id, label]) => <NavLink key={id} to={`/admin/${id}`} className={({ isActive }) => `block px-3 py-2 text-sm whitespace-nowrap ${isActive ? "bg-brand font-semibold" : "text-white/80 hover:bg-white/10"}`}>{label}</NavLink>)}
        </nav>
      </aside>
      <main className="min-w-0 flex-1 p-4 lg:p-6">
        <Routes>
          <Route index element={<Navigate to="overview" replace />} />
          {items.map(([id]) => <Route key={id} path={id} element={page(id)} />)}
          <Route path="*" element={<Empty title="Not available" to="/admin/overview" action="Go to overview">Your role does not include this page.</Empty>} />
        </Routes>
      </main>
    </div>
  );
}
