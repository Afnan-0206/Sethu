import { useState, useEffect } from "react";
import { api } from "./data";

export type Receipt = {
  id: string;
  resource: string;
  created: number;
  deadline: number | null;
  done: number | null;
  cancelled: number | null;
};
const date = (seconds: number) => new Date(seconds * 1000).toLocaleString();
export function useShelf(demo: boolean) {
  const prefix = demo ? "sethu-demo-" : "sethu-library-";
  const [saved, save] = useState<string[]>([]);
  const [mine, remember] = useState<Record<string, string>>({});
  useEffect(() => {
    try {
      const ids = JSON.parse(localStorage.getItem(prefix + "saved") ?? "[]");
      const log = JSON.parse(
        sessionStorage.getItem(prefix + "receipts") ?? "{}",
      );
      save(
        Array.isArray(ids)
          ? ids.filter((k) => typeof k === "string" && /^[a-f0-9]{64}$/.test(k))
          : [],
      );
      remember(
        Object.fromEntries(
          Object.entries(log ?? {}).filter(
            ([k, v]) =>
              /^[a-f0-9]{64}$/.test(k) &&
              typeof v === "string" &&
              /^[a-f0-9]{32}$/.test(v),
          ),
        ) as Record<string, string>,
      );
    } catch {
      save([]);
      remember({});
    }
  }, [prefix]);
  function record(receipt?: Receipt) {
    const next = { ...mine };
    if (receipt) {
      delete next[receipt.resource];
      next[receipt.resource] = receipt.id;
    }
    const recent = receipt
      ? Object.fromEntries(Object.entries(next).slice(-50))
      : {};
    remember(recent);
    try {
      sessionStorage.setItem(prefix + "receipts", JSON.stringify(recent));
    } catch {
      return false;
    }
    return true;
  }
  function toggle(id: string) {
    const next = saved.includes(id)
      ? saved.filter((k) => k !== id)
      : [...saved, id];
    try {
      localStorage.setItem(prefix + "saved", JSON.stringify(next));
    } catch {
      return false;
    }
    save(next);
    return true;
  }
  return { saved, mine, record, toggle };
}

export function MyReceipt({ id, status }: { id: string; status: string }) {
  const [receipt, set] = useState<Receipt>();
  const [missing, fail] = useState(false);
  useEffect(() => {
    let active = true;
    api<Receipt>("/requests/" + id)
      .then((data) => {
        if (active) {
          set(data);
          fail(false);
        }
      })
      .catch(() => {
        if (active) fail(true);
      });
    return () => {
      active = false;
    };
  }, [id, status]);
  if (missing) return <p>Your receipt is unavailable. It may have expired.</p>;
  if (!receipt) return <p>Checking your receipt…</p>;
  const { done, created, deadline, cancelled } = receipt;
  return (
    <section className="receipt">
      <strong>
        My request ·{" "}
        {cancelled
          ? "Cancelled"
          : done
            ? !deadline
              ? "Fulfilled"
              : done <= deadline
                ? "On time"
                : "Late"
            : "Pending"}
      </strong>
      <p>
        Requested {date(created)}
        <br />
        {deadline ? "Due " + date(deadline) : "No deadline"}
        {done && (
          <>
            <br />
            Available at host {date(done)}
          </>
        )}
      </p>
    </section>
  );
}
