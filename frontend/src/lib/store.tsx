import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { api, local } from "./api";
import type { Bootstrap, Cart, User } from "./types";

interface Toast { id: number; text: string; bad?: boolean }
interface Store {
  user: User | null; userReady: boolean; setUser: (u: User | null) => void;
  wishlist: number[]; toggleWish: (id: number) => void;
  notify: (text: string, bad?: boolean) => void; toasts: Toast[];
}
const Context = createContext<Store>(null!);
export const useStore = () => useContext(Context);

export const useShop = () => useQuery({ queryKey: ["bootstrap"], queryFn: () => api<Bootstrap>("bootstrap/"), staleTime: 60_000 });
export const useCart = (county = "") =>
  useQuery({ queryKey: ["cart", county], queryFn: () => api<Cart>(`cart/?county=${encodeURIComponent(county)}`) });

/** Runs a cart change, refreshes every cart view and reports failures. */
export function useCartAction() {
  const client = useQueryClient();
  const { notify } = useStore();
  return useMutation({
    mutationFn: (v: { path: string; method: string; body?: unknown; done?: string }) => api<Cart>(v.path, v.method, v.body),
    onSuccess: (cart, v) => {
      client.setQueryData(["cart", ""], cart);
      client.invalidateQueries({ queryKey: ["cart"], predicate: (q) => q.queryKey[1] !== "" });
      if (v.done) notify(v.done);
    },
    onError: (e: Error) => notify(e.message, true),
  });
}

export function useAdd() {
  const action = useCartAction();
  return {
    pending: action.isPending,
    add: (variant_id: number, quantity = 1) =>
      action.mutateAsync({ path: "cart/items/", method: "POST", body: { variant_id, quantity }, done: "Added to your cart" }),
  };
}

export function StoreProvider({ children }: { children: ReactNode }) {
  const client = useQueryClient();
  const me = useQuery({ queryKey: ["me"], queryFn: () => api<{ user: User | null }>("auth/me/") });
  const user = me.data?.user ?? null;
  const [wishlist, setWishlist] = useState<number[]>(() => local.get("phlaw.wishlist", []));
  const [toasts, setToasts] = useState<Toast[]>([]);
  const counter = useRef(0);

  const notify = useCallback((text: string, bad?: boolean) => {
    const id = ++counter.current;
    setToasts((t) => [...t.slice(-2), { id, text, bad }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), 4000);
  }, []);

  const setUser = useCallback((u: User | null) => {
    client.setQueryData(["me"], { user: u });
    client.invalidateQueries({ queryKey: ["cart"] });
    client.removeQueries({ queryKey: ["orders"] });
    client.removeQueries({ queryKey: ["addresses"] });
    if (!u) { setWishlist([]); local.set("phlaw.wishlist", []); }
  }, [client]);

  useEffect(() => {
    if (!user) return;
    // Merge anything saved while signed out into the account.
    api<{ ids: number[] }>("account/wishlist/", "POST", { ids: local.get("phlaw.wishlist", []) })
      .then((r) => { setWishlist(r.ids); local.set("phlaw.wishlist", r.ids); })
      .catch(() => {});
  }, [user?.email]);

  const toggleWish = useCallback((id: number) => {
    const has = wishlist.includes(id);
    const next = has ? wishlist.filter((x) => x !== id) : [id, ...wishlist];
    setWishlist(next);
    local.set("phlaw.wishlist", next);
    if (user) {
      (has ? api(`account/wishlist/?id=${id}`, "DELETE") : api("account/wishlist/", "POST", { ids: [id] }))
        .catch((e) => notify(e.message, true));
    }
    notify(has ? "Removed from your wishlist" : "Saved to your wishlist");
  }, [wishlist, user, notify]);

  return (
    <Context.Provider value={{ user, userReady: !me.isLoading, setUser, wishlist, toggleWish, notify, toasts }}>
      {children}
    </Context.Provider>
  );
}
