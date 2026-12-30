export interface Card {
  id: number; name: string; slug: string; price: number; previous_price: number | null; discount_percent: number;
  rating: number; review_count: number; image: string; stock: number; status: "in" | "low" | "out";
  quick_variant_id: number | null; brand: string; flash_ends_at: string | null;
}
export interface Variant { id: number; size: string; colour: string; available: number; price_override: number | null }
export interface Review { id: number; name: string; rating: number; comment: string; created_at: string; is_mock: boolean }
export interface Detail extends Card {
  sku: string; description: string; material: string; gender: string; size_chart: string; is_mock: boolean;
  specifications: Record<string, string>;
  category: { name: string; slug: string }; parent: { name: string; slug: string } | null;
  images: { url: string; alt: string; colour: string }[]; variants: Variant[]; reviews: Review[];
  related: Card[]; together: Card[]; delivery: { zone: string; eta: string; fee: number }[];
}
export interface Category { id: number; name: string; slug: string; description: string; image: string; children: Category[] }
export interface Collection { name: string; slug: string; kind: string; description: string; image: string; bundle_percent: number; products?: Card[] }
export interface Banner { title: string; subtitle: string; cta: string; link: string; image: string }
export interface Zone { name: string; counties: string[]; fee: number; free_over: number | null; eta: string; cod: boolean }
export interface Bootstrap {
  categories: Category[]; rooms: Collection[];
  banners: Record<"announcement" | "hero" | "campaign", Banner[]>;
  zones: Zone[]; support: { phone: string; whatsapp: string };
  payments: { mode: string; cod_max: number }; popular_searches: string[];
}
export interface User { name: string; email: string; phone: string; preferences: Record<string, any>; is_staff: boolean }
export interface CartLine {
  id: number; variant_id: number; product_id: number; slug: string; name: string; size: string; colour: string;
  image: string; quantity: number; unit_price: number; total: number; available: number;
  options: { id: number; size: string; colour: string; available: number }[];
}
export interface Cart {
  items: CartLine[]; saved: CartLine[]; count: number; subtotal: number; bundle_discount: number;
  bundles: { name: string; amount: number }[]; coupon_code: string; entered_code: string; coupon_discount: number;
  coupon_message: string | null; delivery_fee: number; delivery_known: boolean; delivery_eta: string;
  cod_allowed: boolean; total: number;
}
export interface Order {
  reference: string; status: string; status_label: string; created_at: string; name: string; phone: string;
  email: string; address: string; county: string; town: string; estate: string; instructions: string;
  payment_method: "mpesa" | "card" | "cod"; payment_status: string; paid: boolean; subtotal: number;
  discount: number; delivery_fee: number; total: number; eta: string; zone: string; is_mock: boolean;
  items: { name: string; sku: string; option: string; image: string; unit_price: number; quantity: number; total: number; slug: string | null }[];
  events: { status: string; note: string; at: string }[];
}
