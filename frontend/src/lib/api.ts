export class ApiError extends Error {
  constructor(message: string, public status: number, public code?: string, public details?: any) {
    super(message);
  }
}

const csrf = () => document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1] ?? "";

export async function api<T = any>(path: string, method = "GET", body?: unknown): Promise<T> {
  const form = body instanceof FormData;
  let response: Response;
  try {
    response = await fetch(`/api/${path}`, {
      method,
      credentials: "same-origin",
      headers: {
        ...(body && !form ? { "Content-Type": "application/json" } : {}),
        ...(method !== "GET" ? { "X-CSRFToken": csrf() } : {}),
      },
      body: body ? (form ? body : JSON.stringify(body)) : undefined,
    });
  } catch {
    throw new ApiError("You appear to be offline. Check your connection and try again.", 0, "offline");
  }
  if (response.status === 204) return undefined as T;
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(data?.error?.message ?? "Something went wrong. Please try again.", response.status,
      data?.error?.code, data?.error?.details);
  }
  return data as T;
}

export const ksh = (n: number) => `KSh ${Math.round(n).toLocaleString("en-KE")}`;
export const day = (s: string) => new Date(s).toLocaleDateString("en-KE", { day: "numeric", month: "short", year: "numeric" });
export const dateTime = (s: string) => new Date(s).toLocaleString("en-KE", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

/** Per-viewer conveniences only; storage can be unavailable in private windows. */
export const local = {
  get<T>(key: string, fallback: T): T {
    try { return JSON.parse(localStorage.getItem(key) ?? "") as T; } catch { return fallback; }
  },
  set(key: string, value: unknown) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch { /* storage full or blocked */ }
  },
};
