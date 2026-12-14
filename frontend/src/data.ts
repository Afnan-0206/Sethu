export type Item = {
  id: string;
  title: string;
  category: string;
  status: string;
  size: number;
  mime: string;
  priority: number;
  pinned: number;
  demand: number;
  deadline: number | null;
  progress: number;
  error: string | null;
  attribution: string;
  reason: string;
  attempts: number;
  rank?: number | null;
  hits: number;
};
export type Config = {
  scheduler: string;
  eviction: string;
  schedulers: string[];
  evictions: string[];
  workers: number;
  budget: number;
  chunk: number;
  rate: number;
  retention: number;
};
export type State = {
  health: {
    local: boolean;
    database: boolean;
    demo: boolean;
    version: string;
    engine: boolean;
    cpu: number;
    rss: number;
    uptime: number;
    active: number;
    readers: number;
  };
  cache: { used: number; budget: number; reserved: number };
  network: {
    ewma: number | null;
    samples: { at: number; result: string; bytes: number; seconds: number }[];
  };
  analytics: Record<string, number | null>;
  settings: Config;
  origin: string | null;
};
export type Study = {
  runs: number;
  traces: number;
  scores: Record<string, Record<string, { mean: number }>>;
  f1: Record<string, number>;
  mae: Record<string, number>;
};
export type Match = {
  resource: string;
  page: number;
  excerpt: string;
  title: string;
};
export const base = "/api/v1";
export async function api<T>(
  path: string,
  method = "GET",
  data?: unknown,
  key = "",
): Promise<T> {
  const res = await fetch(base + path, {
    method,
    signal: AbortSignal.timeout(
      path.startsWith("/search?semantic=true") ||
        path === "/experiments/compare"
        ? 60000
        : 8000,
    ),
    headers: {
      ...(data ? { "Content-Type": "application/json" } : {}),
      ...(key ? { Authorization: "Bearer " + key } : {}),
    },
    body: data ? JSON.stringify(data) : undefined,
  });
  if (!res.ok) {
    const d = await res.json().catch(() => null);
    throw Error(
      typeof d?.detail === "string"
        ? d.detail
        : "Check your input and try again.",
    );
  }
  return res.json();
}
export function bytes(value = 0) {
  const i =
    value > 0 ? Math.min(4, Math.floor(Math.log(value) / Math.log(1024))) : 0;
  return (
    Number((value / 1024 ** i).toFixed(1)) +
    " " +
    ["B", "KiB", "MiB", "GiB", "TiB"][i]
  );
}
export const pct = (value?: number | null) =>
  value == null ? "—" : (value * 100).toFixed(1) + "%";
export const ready = (r: Item) => r.status === "ready";
export const waiting = (r: Item) => r.demand > 0;
export const url = (r: Item) => base + "/resources/" + r.id + "/content";
export async function library() {
  let all: Item[] = [];
  do {
    const page = await api<{ items: Item[]; total: number }>(
      "/resources?limit=200&offset=" + all.length,
    );
    all = all.concat(page.items);
    if (!page.items.length || page.total <= all.length) return all;
  } while (true);
}
