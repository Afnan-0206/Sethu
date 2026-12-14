import { useState, useEffect, useRef } from "react";
import { createRoot } from "react-dom/client";
import {
  LibraryBig,
  ArrowDownToLine,
  Users,
  ChartNoAxesCombined,
  FlaskConical,
  Activity,
  Radio,
  Settings,
  HardDrive,
  Menu,
  Search,
  ChevronRight,
  LayoutGrid,
  List,
  CloudDownload,
  CheckCircle2,
  Clock3,
  Plus,
  X,
  FileText,
  PanelLeft,
  LockKeyhole,
  ShieldCheck,
  Download,
  Sun,
  Moon,
  SlidersHorizontal,
  ArrowUpRight,
  BookOpen,
  RefreshCw,
  Pin,
  Bookmark,
} from "lucide-react";
import "@fontsource-variable/inter/index.css";
import "@fontsource-variable/manrope/index.css";
import "./style.css";
import { Artwork } from "./Artwork";
import { Insights } from "./Insights";
import { MyReceipt, Receipt, useShelf } from "./Shelf";
import {
  api,
  bytes,
  library,
  ready,
  waiting,
  url,
  Item,
  State,
  Match,
} from "./data";

const nav = [
  ["Resource library", LibraryBig],
  ["Download queue", ArrowDownToLine],
  ["Community requests", Users],
  ["Network", Radio],
  ["Analytics", ChartNoAxesCombined],
  ["Experiments", FlaskConical],
  ["System health", Activity],
  ["Settings", Settings],
] as const;
const tabs = [
  "All resources",
  "Available offline",
  "Requested",
  "My requests",
  "Saved",
];
const descriptions = [
  "Browse and request learning material on your local server.",
  "Track transfers and manage interrupted downloads.",
  "See which resources your community is waiting for.",
  "Measurements from the edge server’s own transfers.",
  "Activity recorded by this library.",
  "Compare policies under the same simulated conditions.",
  "Current readings from the local server.",
  "Configure storage, bandwidth and scheduling.",
];
const format = (item: Item) =>
  ({
    "text/plain": "TXT",
    "application/pdf": "PDF",
    "video/mp4": "MP4",
    "audio/mpeg": "MP3",
  })[item.mime] || "FILE";
const status = (r: Item) =>
  ready(r)
    ? "Available offline"
    : r.status === "active"
      ? "Downloading"
      : r.status === "available" || r.status === "cancelled"
        ? "On request"
        : r.status[0].toUpperCase() + r.status.slice(1);
function browserId() {
  const key = "sethu-browser";
  let id = localStorage.getItem(key);
  if (!id) {
    id = Array.from(crypto.getRandomValues(new Uint32Array(4))).join("-");
    localStorage.setItem(key, id);
  }
  return id;
}
function App() {
  const [page, go] = useState(location.hash === "#lab" ? 5 : 0),
    [open, menu] = useState(false),
    [thin, compact] = useState(false);
  const [dark, theme] = useState(localStorage.theme === "dark");
  const [state, update] = useState<State>(),
    [items, replace] = useState<Item[]>([]),
    [failed, offline] = useState(false);
  const [q, search] = useState(""),
    [semantic, related] = useState(false),
    [searching, setSearching] = useState(false),
    [matches, found] = useState<Match[]>([]),
    [category, filter] = useState("All subjects"),
    [tab, choose] = useState(0),
    [list, toggle] = useState(false);
  const [mode, modal] = useState(""),
    [key, select] = useState(""),
    [minutes, setTime] = useState(60);
  const [token, authorize] = useState(""),
    [draft, enter] = useState(""),
    [toast, notify] = useState(""),
    [error, alert] = useState(""),
    [busy, lock] = useState(false);
  const box = useRef<HTMLDialogElement>(null),
    input = useRef<HTMLInputElement>(null);
  const generation = useRef(0);
  const selected = items.find((r) => r.id === key);
  const shelf = useShelf(!!state?.health.demo);
  const [downloads, ordered] = useState<Item[]>();
  useEffect(() => {
    if (page !== 1) return;
    let active = true;
    let timer = 0;
    async function refreshOrder() {
      try {
        const jobs = await api<Item[]>("/downloads");
        if (active) ordered(jobs);
      } catch {
        if (active) ordered(undefined);
      }
      if (active) timer = window.setTimeout(refreshOrder, 2500);
    }
    refreshOrder();
    return () => {
      active = false;
      clearTimeout(timer);
      ordered(undefined);
    };
  }, [page]);
  const pending = items.filter(waiting),
    local = items.filter(ready);
  const shelves = [
    items,
    local,
    pending,
    items.filter((r) => shelf.mine[r.id]),
    items.filter((r) => shelf.saved.includes(r.id)),
  ];
  const display = shelves[tab].filter(
    (r) =>
      (category === "All subjects" || r.category === category) &&
      ((r.title + " " + r.category).toLowerCase().includes(q.toLowerCase()) ||
        matches.some((m) => m.resource === r.id)),
  );
  if (q.trim() && matches.length) {
    const order = new Map<string, number>();
    matches.forEach((m, i) => {
      if (!order.has(m.resource)) order.set(m.resource, i);
    });
    display.sort((a, b) => (order.get(a.id) ?? 99) - (order.get(b.id) ?? 99));
  }
  const queue =
    page === 2
      ? pending.slice().sort((a, b) => b.demand - a.demand)
      : (downloads?.filter(waiting) ?? pending);
  const refresh = async () => {
    const seq = ++generation.current;
    try {
      const [data, rows] = await Promise.all([
        api<State>("/status"),
        library(),
      ]);
      if (seq === generation.current) {
        update(data);
        replace(rows);
        offline(false);
      }
    } catch {
      offline(true);
    }
  };
  useEffect(() => {
    let done = false;
    let timer = 0;
    async function tick() {
      await refresh();
      if (!done) timer = window.setTimeout(tick, 1800);
    }
    tick();
    function shortcut(e: KeyboardEvent) {
      if ((e.ctrlKey || e.metaKey) && e.key === "k") {
        e.preventDefault();
        navigate(0);
        requestAnimationFrame(() => input.current?.focus());
      }
      if (e.key === "Escape") menu(false);
    }
    window.addEventListener("keydown", shortcut);
    return () => {
      done = true;
      clearTimeout(timer);
      window.removeEventListener("keydown", shortcut);
    };
  }, []);
  useEffect(() => {
    document.documentElement.dataset.mode = dark ? "dark" : "light";
    localStorage.theme = dark ? "dark" : "light";
  }, [dark]);
  useEffect(() => {
    if (!toast) return;
    const t = setTimeout(() => notify(""), 3800);
    return () => clearTimeout(t);
  }, [toast]);
  useEffect(() => {
    let active = true;
    found([]);
    setSearching(!!q.trim());
    if (!q.trim()) return;
    const t = setTimeout(
      () =>
        api<Match[]>(
          "/search?semantic=" + semantic + "&q=" + encodeURIComponent(q),
        )
          .then((data) => {
            if (active) found(data);
          })
          .catch(() => {
            if (active) notify("Document search unavailable");
          })
          .finally(() => {
            if (active) setSearching(false);
          }),
      250,
    );
    return () => {
      active = false;
      clearTimeout(t);
    };
  }, [q, semantic]);
  useEffect(() => {
    if (mode) box.current?.showModal();
    else box.current?.close();
    alert("");
  }, [mode]);
  function show(action: string, item?: Item) {
    select(item?.id || "");
    modal(action);
  }
  async function mutate(path: string, data?: unknown, method = "POST") {
    lock(true);
    alert("");
    try {
      const receipt = await api<Receipt>(path, method, data, token);
      const remembered = path !== "/requests" || shelf.record(receipt);
      await refresh();
      modal("");
      notify(
        path === "/requests"
          ? remembered
            ? "Receipt added to My requests."
            : "Request received. Receipt available until refresh."
          : "Changes saved.",
      );
    } catch (e) {
      const msg = (e as Error).message;
      if (mode) alert(msg);
      else notify(msg);
    } finally {
      lock(false);
    }
  }
  function navigate(i: number) {
    history.replaceState(null, "", location.pathname + (i === 5 ? "#lab" : ""));
    go(i);
    menu(false);
    window.scrollTo(0, 0);
    document.title = "Sethu · " + nav[i][0];
  }
  function request(r?: Item) {
    show("request", r || items.find((x) => !ready(x)));
  }
  function controls(r: Item) {
    if (ready(r))
      return (
        <>
          <a className="primary" href={url(r)} target="_blank" rel="noreferrer">
            <BookOpen />
            Open
          </a>
          <a href={url(r) + "?download=true"} className="secondary">
            <Download />
            Download
          </a>
        </>
      );
    return (
      <button className="primary" onClick={() => request(r)}>
        {waiting(r) ? "Join request" : "Request resource"}
      </button>
    );
  }
  return (
    <div
      className={["shell", open ? "open" : "", thin ? "thin" : ""].join(" ")}
    >
      {open && (
        <button
          className="overlay"
          aria-label="Close navigation"
          onClick={() => menu(false)}
        />
      )}
      <aside>
        <div className="brand">
          <img src="/bridge.svg" alt="" />
          Sethu
        </div>
        <nav>
          {nav.map(([label, Icon], i) => (
            <div key={label} hidden={i === 7 && !state?.health.local}>
              {[0, 3, 6].includes(i) && (
                <small>
                  {i === 0 ? "Workspace" : i === 3 ? "Insights" : "System"}
                </small>
              )}
              <button
                className={page === i ? "active" : ""}
                aria-current={page === i ? "page" : undefined}
                onClick={() => navigate(i)}
              >
                <Icon />
                {label}
                {i === 1 && pending.length > 0 && <b>{pending.length}</b>}
              </button>
            </div>
          ))}
        </nav>
        <div className="sidebottom">
          {state && (
            <div className="storage">
              <strong>
                <HardDrive />
                Local storage
              </strong>
              <progress max={state.cache.budget} value={state.cache.used} />
              {bytes(state.cache.used)} of {bytes(state.cache.budget)} used
            </div>
          )}
          {state?.health.local && (
            <button onClick={() => (token ? authorize("") : modal("login"))}>
              <span className="avatar">
                {token ? <ShieldCheck /> : <LockKeyhole />}
              </span>
              <span>
                {token ? "Operator" : "Reader"}
                <small>{token ? "Lock controls" : "Operator sign in"}</small>
              </span>
              <ChevronRight />
            </button>
          )}
        </div>
      </aside>
      <main>
        <header>
          <button
            className="icon mobile"
            aria-label="Open navigation"
            onClick={() => menu(true)}
          >
            <Menu />
          </button>
          <button
            className="icon desktop"
            aria-label="Toggle sidebar"
            onClick={() => compact(!thin)}
          >
            <PanelLeft />
          </button>
          <span className="crumb">
            {page < 3 ? "Workspace" : page < 6 ? "Insights" : "System"}
            <ChevronRight />
            {nav[page][0]}
          </span>
          <div className="grow" />
          {state?.health.demo && <span className="badge">Demo mode</span>}
          <span className={"signal " + (failed ? "off" : "")}>
            <i />
            {failed ? "Disconnected" : state ? "Server online" : "Connecting"}
          </span>
          <button
            className="icon"
            aria-label="Toggle theme"
            onClick={() => theme(!dark)}
          >
            {dark ? <Sun /> : <Moon />}
          </button>
        </header>
        <div className="wrap">
          {failed && (
            <div className="notice">
              Local server unreachable. Showing the last known state.
              <button onClick={refresh}>
                <RefreshCw />
                Retry
              </button>
            </div>
          )}
          {state?.origin === "down" && (
            <div className="notice">
              Test origin offline. Local copies are still available.
            </div>
          )}
          <section className="intro">
            <div>
              <h1>{nav[page][0]}</h1>
              <p>{descriptions[page]}</p>
            </div>
            {page < 3 && (
              <button
                className="primary"
                onClick={() => request()}
                disabled={failed || !items.some((r) => !ready(r))}
              >
                <Plus />
                Request resource
              </button>
            )}
          </section>
          {!state ? (
            <div className="empty">
              {failed
                ? "Start the local server to access the library."
                : "Loading library…"}
            </div>
          ) : page === 0 ? (
            <>
              <div className="toolbar">
                <div className="search">
                  <Search />
                  <input
                    ref={input}
                    type="search"
                    value={q}
                    maxLength={120}
                    onChange={(e) => search(e.target.value)}
                    aria-label="Search library"
                    placeholder="Search titles, subjects and documents…"
                  />
                  {q ? (
                    <button
                      className="related"
                      aria-pressed={semantic}
                      onClick={() => related(!semantic)}
                    >
                      Related
                    </button>
                  ) : (
                    <kbd>Ctrl K</kbd>
                  )}
                </div>
                <div className="select">
                  <SlidersHorizontal />
                  <select
                    aria-label="Subject"
                    value={category}
                    onChange={(e) => filter(e.target.value)}
                  >
                    {[
                      "All subjects",
                      ...new Set(items.map((r) => r.category)),
                    ].map((c) => (
                      <option key={c}>{c}</option>
                    ))}
                  </select>
                </div>
                <div className="switch">
                  <button
                    aria-label="Grid view"
                    className={!list ? "on" : ""}
                    onClick={() => toggle(false)}
                  >
                    <LayoutGrid />
                  </button>
                  <button
                    aria-label="List view"
                    className={list ? "on" : ""}
                    onClick={() => toggle(true)}
                  >
                    <List />
                  </button>
                </div>
              </div>
              {searching && (
                <p role="status">
                  {semantic
                    ? "Matching related passages locally. The first index build can take a moment…"
                    : "Searching local documents…"}
                </p>
              )}
              <div className="tabs">
                {tabs.map((label, i) => (
                  <button
                    key={label}
                    className={tab === i ? "active" : ""}
                    onClick={() => choose(i)}
                  >
                    {label}
                    <span>{shelves[i].length}</span>
                  </button>
                ))}
              </div>
              {tab === 3 && (
                <div className="shelfinfo">
                  <p>
                    Latest receipts for up to 50 resources in this tab. Open a
                    title to check your deadline.
                  </p>
                  {shelves[3].length > 0 && (
                    <button
                      className="link"
                      onClick={() =>
                        notify(
                          shelf.record()
                            ? "Tab history cleared. Shared requests continue."
                            : "Browser storage unavailable.",
                        )
                      }
                    >
                      Clear tab history
                    </button>
                  )}
                </div>
              )}
              {tab === 4 && (
                <div className="shelfinfo">
                  <p>
                    Bookmarks stay in this browser. Saving a title does not
                    download or pin a file.
                  </p>
                </div>
              )}
              {display.length === 0 ? (
                <div className="empty">
                  <LibraryBig />
                  <h2>
                    {items.length
                      ? "No matching resources"
                      : "Your library is empty"}
                  </h2>
                  {items.length ? (
                    <button
                      className="secondary"
                      onClick={() => {
                        search("");
                        filter("All subjects");
                        choose(0);
                      }}
                    >
                      Clear filters
                    </button>
                  ) : (
                    <p>
                      Use the operator CLI to import a file or approve a source.
                    </p>
                  )}
                </div>
              ) : (
                <div className={list ? "cards rows" : "cards"}>
                  {display.map((r) => {
                    const match = matches.find((m) => m.resource === r.id);
                    return (
                      <article key={r.id}>
                        <button
                          className="cover"
                          onClick={() => show("details", r)}
                          aria-label={"Details for " + r.title}
                        >
                          <Artwork index={items.indexOf(r)} />
                          <span>
                            <FileText />
                            {format(r)}
                          </span>
                          {!!r.pinned && <Pin />}
                        </button>
                        <div className="desc">
                          <button
                            className="bookmark"
                            aria-label={
                              (shelf.saved.includes(r.id)
                                ? "Remove bookmark for "
                                : "Bookmark ") + r.title
                            }
                            aria-pressed={shelf.saved.includes(r.id)}
                            onClick={() => {
                              if (!shelf.toggle(r.id))
                                notify("Browser storage unavailable.");
                            }}
                          >
                            <Bookmark
                              fill={
                                shelf.saved.includes(r.id)
                                  ? "currentColor"
                                  : "none"
                              }
                            />
                          </button>
                          <button onClick={() => show("details", r)}>
                            {r.title}
                          </button>
                          <p>
                            {r.category} <span>·</span> {bytes(r.size)}
                          </p>
                          {match && (
                            <p className="excerpt">
                              p. {match.page} · {match.excerpt}
                            </p>
                          )}
                        </div>
                        <div className="action">
                          <span
                            className={
                              ready(r) ? "ready" : waiting(r) ? "waiting" : ""
                            }
                          >
                            {ready(r) ? (
                              <CheckCircle2 />
                            ) : waiting(r) ? (
                              <Clock3 />
                            ) : (
                              <CloudDownload />
                            )}
                            {status(r)}
                            {r.status === "active"
                              ? " " +
                                Math.round(
                                  (100 * r.progress) / Math.max(1, r.size),
                                ) +
                                "%"
                              : ""}
                          </span>
                          {ready(r) ? (
                            <>
                              <a
                                className="link"
                                href={url(r)}
                                target="_blank"
                                rel="noreferrer"
                              >
                                Open
                                <ArrowUpRight />
                              </a>
                              <a
                                className="icon"
                                aria-label={"Download " + r.title}
                                href={url(r) + "?download=true"}
                              >
                                <Download />
                              </a>
                            </>
                          ) : (
                            <button
                              className="link"
                              onClick={() =>
                                waiting(r) ? show("details", r) : request(r)
                              }
                            >
                              {waiting(r) ? "Details" : "Request"}
                              <ChevronRight />
                            </button>
                          )}
                        </div>
                      </article>
                    );
                  })}
                </div>
              )}
            </>
          ) : page <= 2 ? (
            <div className="panel">
              {!queue.length ? (
                <div className="empty">
                  <CheckCircle2 />
                  <h2>No pending requests</h2>
                  <button className="secondary" onClick={() => navigate(0)}>
                    Browse library
                  </button>
                </div>
              ) : (
                queue.map((r) => (
                  <div key={r.id} className="queue">
                    <button onClick={() => show("details", r)}>
                      {r.rank && <span className="rank">#{r.rank}</span>}
                      {r.title}
                      <ChevronRight />
                    </button>
                    <p>
                      {status(r)} · {r.demand} waiting · {bytes(r.progress)} of{" "}
                      {bytes(r.size)}{" "}
                      {r.status === "active" && state.network.ewma
                        ? " · Est. " +
                          Math.ceil(
                            (r.size - r.progress) / state.network.ewma,
                          ) +
                          "s remaining"
                        : ""}
                      {r.deadline
                        ? " · Due " +
                          new Date(r.deadline * 1000).toLocaleString()
                        : ""}
                    </p>
                    <progress value={r.progress} max={r.size || 1} />
                    <p>
                      {r.error ||
                        (r.rank
                          ? "Current order under " +
                            state.settings.scheduler +
                            " · May change as requests arrive"
                          : r.reason || "Waiting for a transfer slot")}
                    </p>
                    {token ? (
                      <div className="actions">
                        {[
                          r.status === "paused" || r.status === "failed"
                            ? "resume"
                            : "pause",
                          "cancel",
                        ].map((a) => (
                          <button
                            disabled={busy}
                            className="secondary"
                            key={a}
                            onClick={() =>
                              mutate("/downloads/" + r.id + "/" + a)
                            }
                          >
                            {a}
                          </button>
                        ))}
                      </div>
                    ) : (
                      state.health.local && (
                        <button className="link" onClick={() => modal("login")}>
                          Unlock controls
                        </button>
                      )
                    )}
                  </div>
                ))
              )}
            </div>
          ) : (
            <Insights
              key={page}
              page={nav[page][0]}
              state={state}
              token={token}
              unlock={() => modal("login")}
              mutate={mutate}
            />
          )}
        </div>
      </main>
      <dialog ref={box} onCancel={() => modal("")}>
        <button
          className="icon close"
          aria-label="Close"
          onClick={() => modal("")}
        >
          <X />
        </button>
        {mode === "login" ? (
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              try {
                await api("/operator", "GET", undefined, draft.trim());
                authorize(draft.trim());
                enter("");
                menu(false);
                modal("");
              } catch (e) {
                alert((e as Error).message);
              }
            }}
          >
            <h2>Operator sign in</h2>
            <p>
              Use the local token in var/
              {state?.health.demo ? "demo" : "library"}/admin.token. The server
              checks it on each protected action.
            </p>
            <label>
              Token
              <input
                type="password"
                required
                autoComplete="off"
                value={draft}
                onChange={(e) => enter(e.target.value)}
              />
            </label>
            <button className="primary">Use token</button>
          </form>
        ) : mode === "request" ? (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              mutate("/requests", {
                resource: key,
                minutes: minutes || null,
                client: browserId(),
              });
            }}
          >
            <h2>Request resource</h2>
            <p>
              The server will fetch a shared copy for everyone on this network.
              {selected &&
                waiting(selected) &&
                " A repeat request from this browser keeps its original deadline."}
            </p>
            <label>
              Resource
              <select value={key} onChange={(e) => select(e.target.value)}>
                {items
                  .filter((r) => !ready(r))
                  .map((r) => (
                    <option value={r.id} key={r.id}>
                      {r.title}
                    </option>
                  ))}
              </select>
            </label>
            <label>
              Needed within
              <select
                value={minutes}
                onChange={(e) => setTime(Number(e.target.value))}
              >
                {[
                  [5, "5 minutes"],
                  [30, "30 minutes"],
                  [60, "1 hour"],
                  [240, "4 hours"],
                  [1440, "1 day"],
                  [0, "No deadline"],
                ].map(([v, l]) => (
                  <option key={v} value={v}>
                    {l}
                  </option>
                ))}
              </select>
            </label>
            <button
              className="primary"
              disabled={busy || !selected || ready(selected)}
            >
              Submit request
            </button>
          </form>
        ) : (
          selected && (
            <>
              <h2>{selected.title}</h2>
              <p>
                {selected.category} · {format(selected)} ·{" "}
                {bytes(selected.size)}
              </p>
              <p>{selected.attribution}</p>
              <strong>{status(selected)}</strong>
              {shelf.mine[key] && (
                <MyReceipt
                  key={shelf.mine[key]}
                  id={shelf.mine[key]}
                  status={selected.status}
                />
              )}
              <p>
                {selected.reason} {selected.error}
              </p>
              <small>SHA-256</small>
              <code>{key}</code>
              <div className="actions">{controls(selected)}</div>
              {token && (
                <>
                  <hr />
                  <div className="actions">
                    <button
                      className="secondary"
                      onClick={() =>
                        mutate(
                          "/resources/" + key,
                          {
                            pinned: !selected.pinned,
                            priority: selected.priority,
                          },
                          "PATCH",
                        )
                      }
                    >
                      <Pin />
                      {selected.pinned ? "Unpin" : "Pin"}
                    </button>
                    <label>
                      Priority
                      <select
                        value={selected.priority}
                        onChange={(e) =>
                          mutate(
                            "/resources/" + key,
                            {
                              pinned: !!selected.pinned,
                              priority: Number(e.target.value),
                            },
                            "PATCH",
                          )
                        }
                      >
                        {[0, 1, 2, 3, 4, 5].map((n) => (
                          <option key={n}>{n}</option>
                        ))}
                      </select>
                    </label>
                  </div>
                </>
              )}
            </>
          )
        )}
        {error && <p role="alert">{error}</p>}
      </dialog>
      {toast && (
        <div className="toast" role="status">
          {toast}
        </div>
      )}
    </div>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
