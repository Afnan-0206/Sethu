import { Lab } from "./Lab";
import { useState } from "react";
import {
  Activity,
  ArrowDownToLine,
  HardDrive,
  ShieldCheck,
  SlidersHorizontal,
} from "lucide-react";
import { bytes, pct, State, Config } from "./data";

export function Insights({
  page,
  state,
  token,
  unlock,
  mutate,
}: {
  page: string;
  state: State;
  token: string;
  unlock: () => void;
  mutate: (path: string, data?: unknown, method?: string) => Promise<void>;
}) {
  const { settings: cfg, network, analytics: a, health: h, cache: c } = state;
  const [draft, set] = useState<Config>(cfg);
  const dates = network.samples;
  const bars = dates.map((d) => d.bytes / d.seconds);
  const peak = Math.max(...bars, 1);
  const save = () =>
    mutate(
      "/settings",
      {
        scheduler: draft.scheduler,
        eviction: draft.eviction,
        budget: draft.budget,
        workers: draft.workers,
        chunk: draft.chunk,
        rate: draft.rate,
        retention: draft.retention,
      },
      "PATCH",
    );
  if (page === "Settings" && !h.local)
    return <p>Settings are available only on the local host.</p>;
  if (page === "Settings")
    return (
      <div className="panel">
        <h2>
          <SlidersHorizontal /> Library controls
        </h2>
        <p>
          Changes require the local operator token. Pause transfers before
          changing worker limits.
        </p>
        <div className="formgrid">
          {(["scheduler", "eviction"] as const).map((k) => (
            <label key={k}>
              {k} policy
              <select
                value={draft[k]}
                onChange={(e) => set({ ...draft, [k]: e.target.value })}
              >
                {(k === "scheduler" ? cfg.schedulers : cfg.evictions).map(
                  (o) => (
                    <option key={o}>{o}</option>
                  ),
                )}
              </select>
            </label>
          ))}
          {(
            [
              ["budget", "Storage limit · bytes"],
              ["rate", "Bandwidth limit · B/s (0 for unlimited)"],
              ["workers", "Concurrent workers · 1 to 4"],
              ["chunk", "Buffer · bytes"],
              ["retention", "History · days"],
            ] as const
          ).map(([k, label]) => (
            <label key={k}>
              {label}
              <input
                type="number"
                value={draft[k]}
                onChange={(e) => set({ ...draft, [k]: Number(e.target.value) })}
              />
            </label>
          ))}
        </div>
        <button className="primary" onClick={token ? save : unlock}>
          {token ? "Save settings" : "Unlock controls"}
        </button>
        {h.demo && (
          <>
            <hr />
            <h2>Demo origin</h2>
            <p>
              Switch off new fixture requests to test local access. Existing
              streams can finish.
            </p>
            <button
              className="secondary"
              onClick={() =>
                token
                  ? mutate(
                      "/demo/" + (state.origin === "down" ? "normal" : "down"),
                    )
                  : unlock()
              }
            >
              {state.origin === "down"
                ? "Restore test origin"
                : "Simulate an outage"}
            </button>
          </>
        )}
      </div>
    );
  if (page === "Experiments") return <Lab settings={cfg} local={h.local} />;
  if (page === "System health")
    return (
      <div className="panel">
        <h2>
          <ShieldCheck /> Edge host
        </h2>
        {[
          ["Server", "Running · " + h.version],
          ["Access", h.local ? "Host only" : "Private network · Reader"],
          ["Database", h.database ? "Responding" : "Unavailable"],
          ["Worker executable", h.engine ? "Installed" : "Missing"],
          ["Uptime", Math.floor(h.uptime) + " seconds"],
          ["API memory", bytes(h.rss)],
          ["API CPU", h.cpu + "%"],
          ["Active transfers", h.active],
          ["Local streams", h.readers],
          ["Storage reserved", bytes(c.reserved)],
          ["Cache budget", bytes(c.budget)],
          ["Cache usage", bytes(c.used)],
        ].map(([a, b]) => (
          <div className="row" key={a}>
            <span>{a}</span>
            <b>{b}</b>
          </div>
        ))}
        <h2>Connecting another device</h2>
        <p>
          {h.local
            ? "This server only accepts local connections. A phone needs an authorized private LAN session. The demo stays on this computer."
            : "Open the address below on a second device on the same authorized private network. Confirm a saved file opens while the upstream is offline. Browser access here does not verify a second device."}
        </p>
        {!h.local && <code>{location.origin}</code>}
      </div>
    );
  if (page === "Analytics")
    return (
      <>
        <div className="stats">
          {[
            ["Local bytes served", bytes(a.local || 0)],
            ["Upstream payload", bytes(a.upstream || 0)],
            ["Estimated savings", pct(a.savings)],
            [
              "On-time availability",
              pct(a.eligible ? (a.timely || 0) / a.eligible : null),
            ],
            ["Requests fulfilled", a.fulfilled],
            ["Pending requests", a.pending || 0],
            ["Cache hit rate", pct(a.hit_rate)],
            ["Merged requests", a.merged || 0],
            ["Evictions", a.evictions || 0],
          ].map(([label, v]) => (
            <div key={label}>
              <HardDrive />
              <span>{label}</span>
              <b>{v}</b>
            </div>
          ))}
        </div>
        <div className="panel">
          <h2>How to read these numbers</h2>
          <p>
            Savings compare worker payload to bytes served locally, including
            imports. Retries count against savings. Deadline fulfillment tracks
            file availability on the host. A dash means insufficient data.
          </p>
          <a
            className="secondary"
            href={
              "data:application/json;charset=utf-8," +
              encodeURIComponent(JSON.stringify(a, null, 2))
            }
            download="sethu-analytics.json"
          >
            <ArrowDownToLine />
            Export JSON
          </a>
        </div>
      </>
    );
  return (
    <div className="panel">
      <h2>
        <Activity /> Transfer throughput
      </h2>
      <p>
        Observed payload rate per attempt · EWMA{" "}
        {network.ewma == null ? "not available" : bytes(network.ewma) + "/s"}
      </p>
      {!bars.length ? (
        <div className="empty">
          No transfer samples yet. Request an uncached resource to collect data.
        </div>
      ) : (
        <>
          <div className="bars">
            {bars.map((v, i) => (
              <div
                title={bytes(v) + "/s"}
                key={i}
                style={{ height: Math.max(1, (100 * v) / peak) + "%" }}
              />
            ))}
          </div>
          {dates
            .slice()
            .reverse()
            .map((d) => (
              <div className="row" key={d.at}>
                <span>{new Date(d.at * 1000).toLocaleTimeString()}</span>
                <span>{d.result}</span>
                <b>{bytes(d.bytes / d.seconds)}/s</b>
              </div>
            ))}
        </>
      )}
    </div>
  );
}
