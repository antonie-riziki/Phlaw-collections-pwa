import { lazy, Suspense, useEffect } from "react";
import { Route, Routes, useLocation } from "react-router-dom";
import Floating from "./components/Floating";
import Footer from "./components/Footer";
import Header, { BottomNav } from "./components/Header";
import Pwa from "./components/Pwa";
import { Empty, Loading } from "./components/ui";
import { useStore } from "./lib/store";
import Cart from "./pages/Cart";
import Home from "./pages/Home";
import Product from "./pages/Product";
import Shop from "./pages/Shop";
import Account, { ResetPassword } from "./pages/Account";
import Checkout from "./pages/Checkout";
import OrderPage, { Track } from "./pages/Order";
import { Bundles, Categories, Help, Wishlist } from "./pages/More";

// Staff tools are a separate download that shoppers never pay for.
const Admin = lazy(() => import("./admin/Admin"));

function Toasts() {
  const { toasts } = useStore();
  return (
    <div aria-live="polite" className="pointer-events-none fixed inset-x-0 top-3 z-[60] flex flex-col items-center gap-2 px-4">
      {toasts.map((t) => <p key={t.id} className={`rounded-md px-4 py-2.5 text-sm font-medium text-white shadow-lg ${t.bad ? "bg-brand" : "bg-ink"}`}>{t.text}</p>)}
    </div>
  );
}

export default function App() {
  const { pathname } = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [pathname]);

  if (pathname.startsWith("/admin")) {
    return <Suspense fallback={<Loading />}><Routes><Route path="/admin/*" element={<Admin />} /></Routes><Toasts /><Pwa /></Suspense>;
  }
  return (
    <>
      <a href="#main" className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-white focus:p-3">Skip to content</a>
      <Pwa />
      <Header />
      <main id="main" className="wrap min-h-[60vh] py-4 sm:py-6">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/shop" element={<Shop />} />
          <Route path="/rooms/:room" element={<Shop />} />
          <Route path="/categories" element={<Categories />} />
          <Route path="/bundles/:slug?" element={<Bundles />} />
          <Route path="/product/:slug" element={<Product />} />
          <Route path="/cart" element={<Cart />} />
          <Route path="/checkout" element={<Checkout />} />
          <Route path="/orders/:reference" element={<OrderPage />} />
          <Route path="/track" element={<Track />} />
          <Route path="/wishlist" element={<Wishlist />} />
          <Route path="/account" element={<Account />} />
          <Route path="/reset-password" element={<ResetPassword />} />
          <Route path="/help" element={<Help />} />
          <Route path="*" element={<Empty title="Page not found" to="/" action="Go to the homepage">That link does not lead anywhere.</Empty>} />
        </Routes>
      </main>
      <Footer />
      <BottomNav />
      <Floating />
      <Toasts />
    </>
  );
}
