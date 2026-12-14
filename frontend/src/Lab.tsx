import { useEffect, useState } from "react";
import {
  Play,
  Pause,
  Download,
  SlidersHorizontal,
  Timer,
  RotateCcw,
  FlaskConical,
  ChartNoAxesCombined,
} from "lucide-react";
import { api, bytes, pct, Config, Study } from "./data";
import "./lab.css";

const titles: Record<string, string> = {
  benefit: "Benefit per byte",
  adaptive_v2: "Adaptive V2",
  adaptive: "Adaptive V1",
  fcfs: "First come, first served",
  edf: "Earliest deadline",
  sjf: "Shortest job",
  demand: "Highest demand",
  priority: "Static priority",
  round_robin: "Round robin",
};
const palette: Record<string, string> = {
  benefit: "#12937d",
  adaptive_v2: "#7953ed",
  adaptive: "#d98529",
  fcfs: "#9299b8",
  edf: "#4685d4",
  sjf: "#ce579b",
  priority: "#9a723f",
  demand: "#05a6b1",
  round_robin: "#df4b57",
};
type Scenario = {
  mbps: number;
  availability: number;
  users: number;
  storage: number;
  seed: number;
  requests: number;
  interval: number;
  deadline: number;
  file_mib: number;
  popularity: number;
  pattern: string;
  resume: boolean;
  policies: string[];
  cache: string;
};
type Frame = {
  second: number;
  served: number;
  timely: number;
  queued: number;
  bytes: number;
};
type Result = {
  scheduler: string;
  arrival_rate: number | null;
  arrival_timely: number;
  arrival_eligible: number;
  delivered: number;
  upstream: number;
  starved: number;
  p95: number | null;
  unfinished: number;
  timeline: Frame[];
  duplicates: number;
  fairness: number | null;
  hit: number | null;
  evictions: number;
};
type Comparison = {
  config: Scenario;
  trace: string;
  online: number;
  arrivals: number;
  capacity: number[];
  oversize: number;
  results: Result[];
};
type Validation = {
  pairs: number;
  runs: number;
  metrics: Record<string, { arrival_rate: number; starved: number }>;
  wins: number;
  ties: number;
  losses: number;
};
const initial: Scenario = {
  seed: 42,
  mbps: 2,
  availability: 65,
  users: 50,
  storage: 12,
  requests: 18,
  interval: 60,
  deadline: 90,
  file_mib: 4,
  popularity: 3,
  pattern: "periodic",
  resume: true,
  policies: ["benefit", "adaptive_v2", "adaptive", "edf", "fcfs"],
  cache: "lru",
};
const presets: Record<string, Partial<Scenario>> = {
  "School Wi-Fi": {},
  "Exam rush": { users: 200, requests: 48, pattern: "bursty", deadline: 20 },
  "Small cache": { storage: 4, mbps: 4, availability: 90 },
  "Remote library": { users: 25, availability: 25, mbps: 0.5, interval: 120 },
};
const clock = (i: number) =>
  Math.floor(i / 6) + ":" + String((i % 6) * 10).padStart(2, "0");
const duration = (s: number | null) => (s == null ? "—" : s + "s");
const save = (name: string, text: string, type: string) => {
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([text], { type }));
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 2000);
};
function download(result: Comparison, csv: boolean) {
  const name = "sethu-" + result.trace.slice(0, 10);
  if (!csv)
    return save(
      name + ".json",
      JSON.stringify(result, null, 2),
      "application/json",
    );
  const inputs = Object.entries(result.config).filter(
    ([key]) => key !== "policies",
  );
  const fields = [
    "scheduler",
    "arrival_rate",
    "arrival_timely",
    "arrival_eligible",
    "delivered",
    "duplicates",
    "unfinished",
    "starved",
    "p95",
    "upstream",
    "hit",
    "evictions",
    "fairness",
  ] as const;
  save(
    name + ".csv",
    [
      ["trace", ...inputs.map(([key]) => key), ...fields].join(","),
      ...result.results.map((r) =>
        [
          result.trace,
          ...inputs.map(([, v]) => v),
          ...fields.map((k) => r[k]),
        ].join(","),
      ),
    ].join("\n"),
    "text/csv",
  );
}

function Plot({ data }: { data: Comparison }) {
  const [at, setAt] = useState(60),
    [playing, play] = useState(false);
  const [metric, measure] = useState<"timely" | "queued" | "bytes">("timely");
  useEffect(() => {
    if (!playing) return;
    if (at >= 60) {
      play(false);
      return;
    }
    const id = setTimeout(() => setAt(at + 1), 160);
    return () => clearTimeout(id);
  }, [at, playing]);
  const max = Math.max(
    1,
    ...data.results.flatMap((r) => r.timeline.map((f) => f[metric])),
  );
  const ceiling = Math.ceil(max / 4) * 4;
  const peak = Math.max(1, ...data.capacity);
  const value = (n: number) =>
    metric === "bytes" ? bytes(n) : n.toLocaleString();
  return (
    <div className="panel race">
      <div className="labhead">
        <h2>
          <Timer />
          Policy replay
        </h2>
        <select
          value={metric}
          aria-label="Replay metric"
          onChange={(e) => measure(e.target.value as typeof metric)}
        >
          <option value="timely">On-time arrivals</option>
          <option value="queued">Queued resources</option>
          <option value="bytes">Upstream bytes</option>
        </select>
      </div>
      <div className="racelegend">
        {data.results.map((r) => (
          <span key={r.scheduler}>
            <i style={{ background: palette[r.scheduler] }} />
            {titles[r.scheduler]} <b>{value(r.timeline[at][metric])}</b>
          </span>
        ))}
      </div>
      <div className="plot">
        <div className="axis">
          {[4, 3, 2, 1, 0].map((n) => (
            <span key={n}>{value((ceiling * n) / 4)}</span>
          ))}
        </div>
        <svg
          viewBox="0 0 600 200"
          preserveAspectRatio="none"
          role="img"
          aria-label="Policy comparison across ten minutes of virtual time"
        >
          {[0, 50, 100, 150, 200].map((y) => (
            <path
              key={y}
              d={"M0 " + y + "H600"}
              stroke="var(--line)"
              strokeDasharray="4 4"
              strokeWidth="1"
            />
          ))}
          {data.results.map((r) => (
            <polyline
              key={r.scheduler}
              points={r.timeline
                .slice(0, at + 1)
                .map(
                  (f, i) => i * 10 + "," + (200 - (200 * f[metric]) / ceiling),
                )
                .join(" ")}
              fill="none"
              stroke={palette[r.scheduler]}
              strokeWidth="2.7"
              vectorEffect="non-scaling-stroke"
              strokeLinejoin="round"
            />
          ))}
          <path
            d={"M" + at * 10 + " 0v200"}
            stroke="var(--muted)"
            strokeWidth="1.5"
          />
        </svg>
        <div className="cap">
          <span>Link</span>
          {data.capacity.map((v, i) => (
            <i
              key={i}
              title={clock(i) + " · " + bytes(v) + "/s"}
              style={{
                height: v ? Math.max(10, (v / peak) * 100) + "%" : "3px",
                background: v ? "#8983c3" : "var(--line)",
              }}
            />
          ))}
        </div>
        <div className="times">
          {[0, 12, 24, 36, 48, 60].map((i) => (
            <span key={i}>{clock(i)}</span>
          ))}
        </div>
      </div>
      <div className="scrub">
        <button
          className="icon"
          aria-label={playing ? "Pause replay" : "Play replay"}
          onClick={() => {
            if (at === 60) setAt(0);
            play(!playing);
          }}
        >
          {playing ? <Pause /> : <Play />}
        </button>
        <input
          type="range"
          min={0}
          max={60}
          value={at}
          aria-label="Replay time"
          onChange={(e) => {
            play(false);
            setAt(Number(e.target.value));
          }}
        />
        <b>{clock(at)} / 10:00</b>
      </div>
    </div>
  );
}

function Results({ data }: { data: Comparison }) {
  const rows = data.results
    .slice()
    .sort((a, b) => (b.arrival_rate ?? -1) - (a.arrival_rate ?? -1));
  const [pick, select] = useState(rows[0].scheduler);
  const selected = rows.find((x) => x.scheduler === pick) ?? rows[0];
  return (
    <div className="output">
      <div className="labhead stamp">
        <strong>
          <span className="badge">Synthetic</span> Seed {data.config.seed}
        </strong>
        <div className="actions">
          <button onClick={() => download(data, true)}>
            <Download />
            CSV
          </button>
          <button onClick={() => download(data, false)}>
            <Download />
            JSON
          </button>
        </div>
      </div>
      <div className="labstats">
        {[
          ["Arrivals", data.arrivals],
          ["Link available", data.online + "s"],
          ["Eligible arrivals", rows[0].arrival_eligible],
          ["Best on time", pct(rows[0].arrival_rate)],
        ].map(([label, n]) => (
          <div key={label}>
            <span>{label}</span>
            <b>{n}</b>
          </div>
        ))}
      </div>
      {data.oversize > 0 && (
        <p className="notice">
          {data.oversize} of 24 files exceed the storage limit and cannot be
          fetched.
        </p>
      )}
      <Plot data={data} />
      <div className="panel leaderboard">
        <div className="labhead">
          <h2>
            <ChartNoAxesCombined />
            Deadline fulfillment
          </h2>
          <small>Final · 10 min</small>
        </div>
        <div className="board cols">
          <span>Scheduler</span>
          <span>On time</span>
          <span>p95 wait</span>
          <span>Old waits</span>
        </div>
        {rows.map((r) => (
          <button
            key={r.scheduler}
            onClick={() => select(r.scheduler)}
            aria-pressed={r.scheduler === pick}
            className="board"
          >
            <span>
              <i style={{ background: palette[r.scheduler] }} />
              {titles[r.scheduler]}
            </span>
            <span>
              <progress max="1" value={r.arrival_rate ?? 0} />
              {pct(r.arrival_rate)}
            </span>
            <span>{duration(r.p95)}</span>
            <span>{r.starved}</span>
          </button>
        ))}
        <h3>
          {titles[selected.scheduler]} · {selected.arrival_timely} of{" "}
          {selected.arrival_eligible} eligible arrivals on time
        </h3>
        <div className="detailsline">
          {[
            ["Delivered", selected.delivered],
            ["Unfinished", selected.unfinished],
            ["Duplicates", selected.duplicates],
            ["Upstream", bytes(selected.upstream)],
            ["Cache hits", pct(selected.hit)],
            ["Fairness", selected.fairness?.toFixed(3) ?? "—"],
          ].map(([l, v]) => (
            <span key={l}>
              {l}
              <b>{v}</b>
            </span>
          ))}
        </div>
        <details>
          <summary>How are these measured?</summary>
          <p>
            Each policy sees the same generated workload and one transfer slot.
            A resource counts as available when it finishes at the host. All
            arrivals due by 10:00 count toward the on-time rate. Repeated
            requests from a waiting user keep their first place in the queue.
            The 95th percentile uses completed requests. Old waits count
            unfinished requests aged at least 120 seconds. Fairness uses Jain’s
            index of per-user completion fractions.
          </p>
          <p>
            Link bars show mean available capacity per 10 seconds. The trace ID
            identifies the generated inputs. No library files or settings are
            changed.
          </p>
          <code>{data.trace}</code>
        </details>
      </div>
    </div>
  );
}

export function Lab({ settings, local }: { settings: Config; local: boolean }) {
  const [draft, set] = useState(initial),
    [data, result] = useState<Comparison>(),
    [busy, lock] = useState(false),
    [error, alert] = useState(""),
    [study, load] = useState<Study | null>(null),
    [validation, report] = useState<Validation | null>(null);
  const [view, show] = useState(local ? "lab" : "study");
  const [preset, choose] = useState("School Wi-Fi");
  const edited =
    data &&
    JSON.stringify(draft) !== JSON.stringify({ ...initial, ...data.config });
  async function run(c: Scenario) {
    lock(true);
    alert("");
    try {
      result(await api<Comparison>("/experiments/compare", "POST", c));
    } catch (e) {
      alert((e as Error).message);
    } finally {
      lock(false);
    }
  }
  useEffect(() => {
    if (local) run(initial);
    Promise.all([
      api<Study | null>("/experiments"),
      api<Validation | null>("/experiments/validation"),
    ])
      .then(([original, fresh]) => {
        load(original);
        report(fresh);
      })
      .catch((e) => alert(e.message));
  }, [local]);
  function change(p: Partial<Scenario>) {
    set((d) => ({ ...d, ...p }));
    choose("Custom");
  }
  function scale(
    k:
      | "mbps"
      | "users"
      | "availability"
      | "storage"
      | "interval"
      | "requests"
      | "file_mib"
      | "deadline"
      | "popularity",
    title: string,
    unit: string,
    min: number,
    max: number,
    step = 1,
  ) {
    return (
      <label>
        {title}
        <output>
          {draft[k]}
          {unit}
        </output>
        <input
          aria-label={title}
          type="range"
          min={min}
          max={max}
          step={step}
          value={draft[k]}
          onChange={(e) => change({ [k]: Number(e.target.value) })}
        />
      </label>
    );
  }
  return (
    <div className="lab">
      <div className="tabs">
        {local && (
          <button
            className={view === "lab" ? "active" : ""}
            onClick={() => show("lab")}
          >
            <FlaskConical />
            Simulation lab
          </button>
        )}
        <button
          className={view === "study" ? "active" : ""}
          onClick={() => show("study")}
        >
          <ChartNoAxesCombined />
          Saved studies
        </button>
      </div>
      {error && <div role="alert">{error}</div>}
      {view === "lab" ? (
        <div className="labgrid">
          <form
            className="panel labform"
            onSubmit={(e) => {
              e.preventDefault();
              run(draft);
            }}
          >
            <div className="labhead">
              <h2>
                <SlidersHorizontal />
                Scenario
              </h2>
              <button
                type="button"
                className="icon"
                aria-label="Reset controls"
                onClick={() => {
                  set(initial);
                  choose("School Wi-Fi");
                }}
              >
                <RotateCcw />
              </button>
            </div>
            <select
              aria-label="Preset"
              value={preset}
              onChange={(e) => {
                choose(e.target.value);
                set({ ...initial, ...presets[e.target.value] });
              }}
            >
              <option disabled>Custom</option>
              {Object.keys(presets).map((p) => (
                <option key={p}>{p}</option>
              ))}
            </select>
            <label>
              Connectivity
              <select
                value={draft.pattern}
                onChange={(e) => change({ pattern: e.target.value })}
              >
                <option value="periodic">Periodic windows</option>
                <option value="bursty">10-second bursts</option>
                <option value="random">Random each second</option>
              </select>
            </label>
            {scale("mbps", "Bandwidth", " Mbps", 0.1, 50, 0.1)}
            {scale("availability", "Availability", "%", 0, 100)}
            {scale("users", "Users", "", 1, 250)}
            {scale("storage", "Storage", " MiB", 1, 256)}
            <details>
              <summary>Workload & cache</summary>
              {draft.pattern === "periodic" &&
                scale("interval", "Window cycle", "s", 10, 300)}
              {scale("requests", "Avg. groups per minute", "", 1, 60)}
              {scale("deadline", "Maximum deadline", "s", 5, 240)}
              {scale("file_mib", "Maximum file size", " MiB", 1, 32)}
              {scale("popularity", "Demand concentration", "", 1, 6)}
              <label>
                Eviction
                <select
                  value={draft.cache}
                  onChange={(e) => change({ cache: e.target.value })}
                >
                  {settings.evictions.map((k) => (
                    <option key={k}>{k}</option>
                  ))}
                </select>
              </label>
              <label className="check">
                <input
                  type="checkbox"
                  checked={draft.resume}
                  onChange={(e) => change({ resume: e.target.checked })}
                />
                Resume after interruption
              </label>
            </details>
            <details>
              <summary>Schedulers · {draft.policies.length} selected</summary>
              <fieldset aria-label="Policies to compare">
                {Object.keys(titles).map((k) => (
                  <label key={k} className="check">
                    <input
                      type="checkbox"
                      checked={draft.policies.includes(k)}
                      onChange={(e) =>
                        change({
                          policies: e.target.checked
                            ? [...draft.policies, k]
                            : draft.policies.filter((p) => p !== k),
                        })
                      }
                    />
                    {titles[k]}
                  </label>
                ))}
              </fieldset>
            </details>
            {draft.policies.length < 2 && (
              <p role="alert">Select at least two policies.</p>
            )}
            <label className="seed">
              Random seed
              <input
                type="number"
                min="0"
                max="2147483647"
                required
                value={draft.seed}
                onChange={(e) => change({ seed: Number(e.target.value) })}
              />
            </label>
            <button
              className="primary"
              disabled={busy || draft.policies.length < 2}
            >
              <Play />
              {busy ? "Simulating…" : "Run experiment"}
            </button>
          </form>
          <div className="labresults">
            {edited && (
              <p className="notice">
                Controls changed. Run again to update these results.
              </p>
            )}
            {data ? (
              <Results key={JSON.stringify(data.config)} data={data} />
            ) : (
              <div className="empty">
                {busy
                  ? "Generating the shared workload…"
                  : "Choose your scenario and run an experiment."}
              </div>
            )}
          </div>
        </div>
      ) : (
        <>
          {validation && (
            <div className="panel">
              <h2>
                V2 validation · {validation.runs.toLocaleString()} synthetic
                replays
              </h2>
              <p>
                Across {validation.pairs} paired traces, V2 beat benefit per
                byte {validation.wins} times, tied {validation.ties} times and
                lost {validation.losses} times. The default remains benefit per
                byte.
              </p>
              {Object.entries(validation.metrics)
                .sort((a, b) => b[1].arrival_rate - a[1].arrival_rate)
                .map(([name, v]) => (
                  <div className="chartrow" key={name}>
                    <span>{titles[name]}</span>
                    <progress value={v.arrival_rate} max={1} />
                    <b>{pct(v.arrival_rate)}</b>
                  </div>
                ))}
              <p>
                V2 averaged {validation.metrics.adaptive_v2.starved.toFixed(1)}{" "}
                unfinished requests aged 120 seconds or more. Benefit per byte
                averaged {validation.metrics.benefit.starved.toFixed(1)}.
              </p>
            </div>
          )}
          <div className="panel">
            <h2>Original study · deadline fulfillment</h2>
            {study ? (
              <>
                <p>
                  {study.traces} traces · {study.runs.toLocaleString()}{" "}
                  synthetic runs. These workloads use the original counting
                  rules and cannot be directly compared with V2 validation.
                </p>
                {Object.entries(study.scores).map(([name, v]) => (
                  <div className="chartrow" key={name}>
                    <span>{name}</span>
                    <progress value={v.deadline.mean} max={1} />
                    <b>{pct(v.deadline.mean)}</b>
                  </div>
                ))}
                <h2>Demand prediction</h2>
                <p>Chronological test F1</p>
                {Object.entries(study.f1).map(([name, score]) => (
                  <div className="chartrow" key={name}>
                    <span>{name}</span>
                    <progress value={score} max={1} />
                    <b>{score.toFixed(3)}</b>
                  </div>
                ))}
              </>
            ) : (
              <p>
                Generate saved studies with python -m simulator.run and python
                -m simulator.validation in the research environment.
              </p>
            )}
          </div>
        </>
      )}
    </div>
  );
}
