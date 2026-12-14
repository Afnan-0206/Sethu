import asyncio
import hashlib
import json
import secrets
import time
from collections import deque
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from urllib.parse import urlsplit

import psutil
from fastapi import (
    APIRouter,
    Depends,
    FastAPI,
    HTTPException,
    Query,
    Request,
    WebSocket,
    WebSocketDisconnect,
)
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from intelligence.retrieval import LocalSearch
from simulator.lab import Scenario, compare

from .demo import seed
from .policies import EVICTIONS, SCHEDULERS
from .search import find, index
from .store import ROOT, Store
from .worker import ENGINE, Dispatcher


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Ask(Strict):
    resource: str = Field(pattern="^[0-9a-f]{64}$")
    client: str = Field(min_length=12, max_length=100)
    minutes: int | None = Field(default=None, ge=1, le=43200)


class Settings(Strict):
    scheduler: str | None = None
    eviction: str | None = None
    budget: int | None = Field(default=None, ge=1024, le=2**40)
    rate: int | None = Field(default=None, ge=0, le=2**32)
    workers: int | None = Field(default=None, ge=1, le=4)
    retention: int | None = Field(default=None, ge=1, le=365)
    chunk: int | None = Field(default=None, ge=1024, le=524288)


class Edit(Strict):
    pinned: bool
    priority: int = Field(ge=0, le=5)


def create(
    base: Path, token: str | None, demo=False, host="127.0.0.1", *, batch_reads=True
):
    s: Store
    worker: Dispatcher
    origin = None
    process = psutil.Process()
    started = time.monotonic()
    recent = deque()
    hosts = [host, "localhost", "127.0.0.1"]
    search_index = LocalSearch()
    lab_lock = asyncio.Lock()

    @asynccontextmanager
    async def lifespan(app):
        nonlocal s, worker, origin, token
        s = Store(base)
        app.state.store = s
        try:
            if token is None and host == "127.0.0.1":
                # Only the process holding the library lock may rotate the credential.
                token = secrets.token_urlsafe(32)
                secret = base / "admin.token"
                if secret.exists() and (
                    not secret.is_file()
                    or secret.stat().st_nlink != 1
                    or secret.stat().st_size != 43
                ):
                    raise RuntimeError("Unexpected operator token file")
                temp = base / ("admin-" + secrets.token_hex(8) + ".token")
                with temp.open("x") as f:
                    temp.chmod(0o600)
                    f.write(token)
                temp.replace(secret)
                print("Local operator token file", secret, flush=True)
            if demo:
                origin = seed(s)
            worker = Dispatcher(s)
            app.state.worker = worker
            task = asyncio.create_task(index(s))
            try:
                yield
            finally:
                task.cancel()
                with suppress(asyncio.CancelledError):
                    await task
                await worker.close()
        finally:
            if origin:
                origin.close()
            s.close()

    app = FastAPI(
        title="SETHU", version="0.3.0", lifespan=lifespan, docs_url=None, redoc_url=None
    )
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=hosts)
    api = APIRouter(prefix="/api/v1")

    @app.middleware("http")
    async def guard(request: Request, call_next):
        if request.method not in ("HEAD", "GET"):
            if request.headers.get("origin") and request.headers["origin"] != str(
                request.base_url
            ).rstrip("/"):
                return JSONResponse({"detail": "Cross-origin write refused"}, 403)
            size = request.headers.get("content-length", "")
            if len(size) > 5 or not size.isdecimal() or int(size) > 4096:
                return JSONResponse({"detail": "Use a bounded request body"}, 413)
            now = time.monotonic()
            while recent and recent[0] < now - 60:
                recent.popleft()
            if len(recent) >= 600:
                return JSONResponse({"detail": "Retry later"}, 429)
            recent.append(now)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(KeyError)
    async def missing(request, exc):
        return JSONResponse({"detail": "Unknown record"}, 404)

    @app.exception_handler(ValueError)
    async def invalid(request, exc):
        return JSONResponse({"detail": str(exc)}, 409)

    async def admin(request: Request):
        if (
            not token
            or request.client.host != "127.0.0.1"
            or host != "127.0.0.1"
            or not secrets.compare_digest(
                request.headers.get("authorization", "").encode(),
                ("Bearer " + token).encode(),
            )
        ):
            raise HTTPException(403, "Local operator token required")

    @api.get("/operator", dependencies=[Depends(admin)])
    async def operator():
        return {"authorized": True}

    @api.get("/health")
    async def health():
        return {
            "version": "0.3.0",
            "local": host == "127.0.0.1",
            "engine": ENGINE.is_file(),
            "database": s.sql("select 1").fetchone()[0] == 1,
            "demo": demo,
            "uptime": time.monotonic() - started,
            "rss": process.memory_info().rss,
            "cpu": process.cpu_percent(),
            "active": len(worker.tasks),
            "readers": sum(s.readers.values()),
        }

    def catalog():
        return s.rows("""select r.id,title,category,mime,attribution,size,priority,pinned,status,progress,
            error,attempts,retry,stored,used,hits,reason,count(q.id) demand,min(q.deadline) deadline
            from resources r left join requests q on q.resource=r.id and q.done is null and q.cancelled is null
            group by r.id order by r.rowid""")

    @api.get("/resources")
    async def resources(
        offset: int = Query(0, ge=0),
        limit: int = Query(50, ge=1, le=200),
        q: str = Query("", max_length=100),
    ):
        items = [
            r
            for r in catalog()
            if q.casefold() in (r["title"] + " " + r["category"]).casefold()
        ]
        return {"items": items[offset : offset + limit], "total": len(items)}

    @api.get("/resources/{key}")
    async def resource(key: str):
        for item in catalog():
            if item["id"] == key:
                return item
        raise KeyError(key)

    @api.patch("/resources/{key}", dependencies=[Depends(admin)])
    async def edit(key: str, data: Edit):
        s.get(key)
        with s.db:
            s.sql(
                "update resources set pinned=?,priority=? where id=?",
                (data.pinned, data.priority, key),
            )
        return await resource(key)

    @api.post("/requests", status_code=201)
    async def request(data: Ask):
        if data.resource in worker.stopping:
            raise ValueError("Transfer state changing, retry shortly")
        hashed = hashlib.sha256(data.client.encode()).hexdigest()
        rid = s.request(
            data.resource,
            hashed,
            time.time() + data.minutes * 60 if data.minutes else None,
        )
        worker.wake.set()
        return await lookup(rid)

    @api.get("/requests/{rid}")
    async def lookup(rid: str):
        rows = s.rows(
            """select q.id,q.resource,created,q.deadline,done,cancelled,r.status from requests q
            join resources r on r.id=q.resource where q.id=?""",
            rid,
        )
        if not rows:
            raise KeyError(rid)
        return rows[0]

    @api.get("/downloads")
    async def downloads():
        positions = {job.key: i for i, job in enumerate(s.backlog(), 1)}
        rows = [
            r | {"rank": positions.get(r["id"])}
            for r in catalog()
            if r["status"] not in ("ready", "available", "cancelled")
        ]
        return sorted(
            rows,
            key=lambda r: (r["status"] != "active", r["rank"] is None, r["rank"] or 0),
        )

    @api.post("/downloads/{key}/{action}", dependencies=[Depends(admin)])
    async def control(key: str, action: str):
        await worker.control(key, action)
        return await resource(key)

    @api.get("/cache/stats")
    async def cache():
        return s.cache()

    @api.get("/network/stats")
    async def network():
        return s.speed() | {
            "samples": list(
                reversed(
                    s.rows(
                        "select at,bytes,seconds,latency,result from samples order by id desc limit 60"
                    )
                )
            )
        }

    @api.get("/analytics")
    async def analytics():
        s.flush_accesses()
        counters = dict(s.sql("select key,value from metrics"))
        summary = s.rows("""select count(*) requests,count(done) fulfilled,
            sum(done is null and cancelled is null) pending,count(deadline) eligible,
            sum(case when done<=deadline then 1 else 0 end) timely,avg(done-created) mean_wait
            from requests""")[0]
        baseline = counters.get("local", 0)
        return (
            counters
            | summary
            | {
                "savings": 1 - counters.get("upstream", 0) / baseline
                if baseline
                else None,
                "hit_rate": counters.get("hits", 0) / counters["lookups"]
                if counters.get("lookups")
                else None,
            }
        )

    @api.get("/settings")
    async def settings():
        return s.config | {"schedulers": SCHEDULERS, "evictions": EVICTIONS}

    @api.patch("/settings", dependencies=[Depends(admin)])
    async def configure(data: Settings):
        updated = s.config | data.model_dump(exclude_none=True)
        if (
            updated["scheduler"] not in SCHEDULERS
            or updated["eviction"] not in EVICTIONS
        ):
            raise ValueError("Unknown policy")
        if 0 < updated["rate"] < 4096:
            raise ValueError("Rate must be zero or at least 4096 B/s")
        stats = s.cache()
        if updated["budget"] < stats["used"] + stats["reserved"]:
            raise ValueError("Budget below occupied storage")
        if worker.tasks and any(
            updated[k] != s.config[k] for k in ("workers", "rate", "chunk")
        ):
            raise ValueError("Pause active downloads before changing worker limits")
        with s.db:
            s.sql("insert or replace into settings values(1,?)", (json.dumps(updated),))
        s.config = updated
        worker.wake.set()
        return await settings()

    @api.get("/search")
    async def search(
        q: str = Query(min_length=1, max_length=120), semantic: bool = False
    ):
        if semantic:
            matches = await search_index.query(s, q)
            if matches:
                return matches
        return find(s, q)

    @api.get("/status")
    async def status():
        return {
            "health": await health(),
            "cache": s.cache(),
            "network": await network(),
            "analytics": await analytics(),
            "settings": await settings(),
            "origin": origin.mode if origin else None,
        }

    @api.post("/demo/{mode}", dependencies=[Depends(admin)])
    async def outage(mode: str):
        if not origin or mode not in ("normal", "down"):
            raise HTTPException(404)
        origin.mode = mode
        return {"mode": mode}

    @api.websocket("/events")
    async def events(ws: WebSocket):
        if (
            ws.headers.get("origin")
            and urlsplit(ws.headers["origin"]).netloc != ws.headers["host"]
        ):
            await ws.close(code=1008)
            return
        await ws.accept()
        try:
            while True:
                await ws.send_json({"active": len(worker.tasks), "time": time.time()})
                await asyncio.sleep(2)
        except WebSocketDisconnect:
            return

    @api.get("/experiments")
    async def experiments():
        path = ROOT / "simulator/reports/summary.json"
        return json.loads(path.read_text()) if path.exists() else None

    @api.post("/experiments/compare")
    async def simulate(data: Scenario, request: Request):
        if host != "127.0.0.1" or request.client.host != "127.0.0.1":
            raise HTTPException(403, "Run simulations on the edge host.")
        if lab_lock.locked():
            raise HTTPException(429, "A comparison is running. Please retry shortly.")
        async with lab_lock:
            return await asyncio.to_thread(compare, data)

    @api.get("/experiments/validation")
    async def validation():
        path = ROOT / "simulator/reports/v2/summary.json"
        return json.loads(path.read_text()) if path.exists() else None

    @api.get("/resources/{key}/content")
    @api.head("/resources/{key}/content", include_in_schema=False)
    async def content(key: str, download: bool = False):
        item = s.get(key)
        path = s.path(key)
        ready = (
            item["status"] == "ready"
            and path.is_file()
            and path.stat().st_size == item["size"]
        )
        if not ready:
            with s.db:
                s.count("lookups")
                if item["status"] == "ready":
                    s.sql(
                        "update resources set status=?, progress=0,error='missing_file' where id=?",
                        ("available" if item["source"] else "failed", key),
                    )
                    s.sql("delete from pages where resource=?", (key,))
            raise HTTPException(409, "Resource unavailable")

        class Leased(FileResponse):
            async def __call__(self, scope, receive, send):
                if not path.is_file():
                    return await JSONResponse({"detail": "Unavailable"}, 409)(
                        scope, receive, send
                    )
                s.readers[key] += 1
                total = 0
                valid = False

                async def meter(message):
                    nonlocal total, valid
                    if message["type"] == "http.response.start":
                        valid = message["status"] in (200, 206)
                    await send(message)
                    if valid:
                        total += len(message.get("body", b""))

                try:
                    await super().__call__(scope, receive, meter)
                finally:
                    s.readers[key] -= 1
                    if valid and scope["method"] == "GET":
                        s.record_read(key, total)
                        if not batch_reads:
                            s.flush_accesses()

        suffix = {
            "text/plain": "txt",
            "video/mp4": "mp4",
            "application/pdf": "pdf",
            "audio/mpeg": "mp3",
        }.get(item["mime"], "bin")
        return Leased(
            path,
            media_type=item["mime"],
            filename=item["title"] + "." + suffix,
            content_disposition_type="attachment" if download else "inline",
        )

    app.include_router(api)
    dist = ROOT / "frontend/dist"
    if dist.is_dir():
        app.mount("/", StaticFiles(directory=dist, html=True), name="browser")
    return app
