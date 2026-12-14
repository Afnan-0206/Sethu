import asyncio
import logging
import random
import time

from .policies import Job
from .store import ROOT, Store, digest


def decision(job: Job, policy: str, speed: float | None, now: float) -> str:
    size = job.remaining
    eta = size / speed if speed and speed > 0 else None
    waiting = len(job.deadlines)
    slack = [d - now for d in job.deadlines if d is not None]
    if policy == "benefit":
        return f"Benefit per byte · {waiting} waiting for {size:,} remaining bytes"
    if policy == "adaptive_v2":
        boost = min(35, round(35 * max(0, now - job.first) / 120))
        if eta is None:
            estimate = "no recent speed sample"
        else:
            estimate = f"{sum(s >= eta for s in slack)} of {len(slack)} deadlines within reach at the estimated rate"
        return f"Adaptive V2 · {waiting} waiting · {estimate} · {boost}% age boost"
    return f"{policy} · {waiting} waiting · {size:,} bytes remaining"


ENGINE = ROOT / "engine/build/release/sethu-engine"
log = logging.getLogger("sethu")


class Dispatcher:
    def __init__(self, store: Store):
        self.store = store
        self.tasks = {}
        self.processes = {}
        self.stopping = set()
        self.wake = asyncio.Event()
        self.closed = False
        self.last_prune = time.time()
        self.dispatch = asyncio.create_task(self.loop())

    async def close(self):
        self.closed = True
        self.wake.set()
        await self.dispatch
        for p in list(self.processes.values()):
            if p.returncode is None:
                p.terminate()
        await asyncio.gather(*list(self.tasks.values()))

    async def loop(self):
        while not self.closed:
            self.wake.clear()
            try:
                self.store.flush_accesses()
                if time.time() - self.last_prune > 3600:
                    self.store.prune()
                    self.last_prune = time.time()
                if len(self.tasks) < self.store.config["workers"]:
                    for job in self.store.backlog():
                        if len(self.tasks) >= self.store.config["workers"]:
                            break
                        key = job.key
                        if key in self.tasks or key in self.stopping:
                            continue
                        try:
                            self.store.reserve(key)
                        except (ValueError, OSError) as error:
                            with self.store.db:
                                self.store.sql(
                                    "update resources set status='failed',error=? where id=?",
                                    (str(error), key),
                                )
                            continue
                        reason = decision(
                            job,
                            self.store.config["scheduler"],
                            self.store.speed()["ewma"],
                            time.time(),
                        )
                        with self.store.db:
                            self.store.sql(
                                "update resources set status='active',attempts=attempts+1,last_turn=?,reason=?,error=null where id=?",
                                (time.time(), reason, key),
                            )
                        self.tasks[key] = asyncio.create_task(self.run(key))
            except Exception:
                log.exception("dispatch failed")
            try:
                await asyncio.wait_for(self.wake.wait(), 1)
            except TimeoutError:
                pass

    async def control(self, key: str, action: str):
        if key in self.stopping:
            raise ValueError("Finishing previous command")
        self.stopping.add(key)
        try:
            await self._change(key, action)
        finally:
            self.stopping.remove(key)
            self.wake.set()

    async def _change(self, key: str, action: str):
        s = self.store
        state = s.get(key)["status"]
        if (
            action == "resume"
            and state in ("paused", "failed")
            and key not in self.tasks
        ):
            if not s.get(key)["source"]:
                raise ValueError("Source missing")
            with s.db:
                s.sql(
                    "update resources set status='queued',attempts=0,retry=0,error=null where id=?",
                    (key,),
                )
        elif action in ("pause", "cancel") and state in (
            "queued",
            "active",
            "failed",
            "paused",
        ):
            status = "paused" if action == "pause" else "cancelled"
            with s.db:
                s.sql("update resources set status=? where id=?", (status, key))
                if status == "cancelled":
                    s.sql(
                        "update requests set cancelled=? where resource=? and done is null and cancelled is null",
                        (time.time(), key),
                    )
            p = self.processes.get(key)
            if p and p.returncode is None:
                p.terminate()
            if key in self.tasks:
                await asyncio.shield(self.tasks[key])
            if status == "cancelled":
                self.clear(key)
                with s.db:
                    s.sql("update resources set progress=0 where id=?", (key,))
        else:
            raise ValueError("Invalid state transition")
        self.wake.set()

    def clear(self, key):
        for suffix in (".part", ".etag", ".chunks"):
            self.store.path(key, suffix).unlink(missing_ok=True)

    async def run(self, key):
        s = self.store
        row = s.get(key)
        conf = s.config
        start = time.monotonic()
        received = 0
        latency = None
        result = "worker_exit"
        p = None
        turn = False
        try:
            rate = conf["rate"] // conf["workers"] if conf["rate"] else 0
            p = await asyncio.create_subprocess_exec(
                str(ENGINE),
                "--worker",
                key,
                str(row["size"]),
                str(conf["chunk"]),
                str(rate),
                cwd=s.files,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                limit=4096,
            )
            self.processes[key] = p
            if self.closed or s.get(key)["status"] != "active":
                p.terminate()
            else:
                p.stdin.write((row["source"] + "\n").encode())
                p.stdin.close()
            async for line in p.stdout:
                event = line.decode().strip().split()
                if event[0] == "bytes":
                    position, received = map(int, event[1:])
                    if latency is None:
                        latency = time.monotonic() - start
                    with s.db:
                        s.sql(
                            "update resources set progress=? where id=?",
                            (position, key),
                        )
                    if (
                        not turn
                        and conf["scheduler"] == "round_robin"
                        and time.monotonic() - start > 5
                        and position < row["size"]
                        and s.path(key, ".etag").exists()
                        and s.backlog()
                        and p.returncode is None
                    ):
                        turn = True
                        p.terminate()
                elif event[0] == "verified":
                    result = "verified"
                elif event[0] == "error":
                    result = event[1]
            code = await p.wait()
            if result == "verified":
                part = s.path(key, ".part")
                if (
                    code
                    or part.stat().st_size != row["size"]
                    or await asyncio.to_thread(digest, part) != key
                ):
                    result = "checksum"
                elif s.get(key)["status"] == "active":
                    s.publish(key)
        except (OSError, ValueError, IndexError) as exc:
            log.warning("transfer %s failed %s", key[:8], type(exc).__name__)
            result = "worker_error"
        finally:
            if p and p.returncode is None:
                p.kill()
                await p.wait()
            self.processes.pop(key, None)
            self.tasks.pop(key, None)
            state = s.get(key)["status"]
            if state in ("paused", "cancelled"):
                result = state
            elif self.closed and state == "active":
                result = "shutdown"
            elif turn:
                result = "quantum"
            if result in ("checksum", "invalid_range", "http_416"):
                self.clear(key)
            part = s.path(key, ".part")
            progress = part.stat().st_size if part.exists() else 0
            elapsed = max(0.000001, time.monotonic() - start)
            with s.db:
                if state == "active":
                    normal = turn or self.closed
                    attempt = 0 if normal else row["attempts"]
                    status = "failed" if attempt >= 4 else "queued"
                    retry = (
                        0
                        if normal
                        else time.time() + 2 ** (attempt - 1) + random.random()
                    )
                    s.sql(
                        "update resources set status=?,progress=?,error=?,attempts=?,retry=? where id=?",
                        (
                            status,
                            progress,
                            None if normal else result,
                            attempt,
                            retry,
                            key,
                        ),
                    )
                    if not normal and status == "queued":
                        s.count("retries")
                if state == "paused":
                    s.sql("update resources set progress=? where id=?", (progress, key))
                s.count("upstream", received)
                s.sql(
                    "insert into samples(resource,at,bytes,seconds,latency,result) values(?,?,?,?,?,?)",
                    (key, time.time(), received, elapsed, latency, result),
                )
            self.wake.set()
