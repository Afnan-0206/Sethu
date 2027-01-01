"""The coordinator is the only writer. Never hold a transaction across await."""

import fcntl
import hashlib
import json
import os
import re
import secrets
import shutil
import sqlite3
import time
from collections import Counter
from pathlib import Path
from random import Random
from urllib.parse import urlsplit

from .policies import Entry, Job, network, order, victims

ROOT = Path(__file__).resolve().parents[1]
DEFAULTS = {
    "scheduler": "benefit",
    "eviction": "lru",
    "budget": 536870912,
    "workers": 2,
    "rate": 0,
    "chunk": 65536,
    "retention": 30,
}
TYPES = {
    "text/plain",
    "application/pdf",
    "video/mp4",
    "audio/mpeg",
    "application/octet-stream",
}


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


class Store:
    def __init__(self, base: Path):
        base.mkdir(parents=True, exist_ok=True)
        if base.is_symlink() or any(
            (base / name).is_symlink()
            for name in ("state.sqlite3", "coordinator.lock", "admin.token")
        ):
            raise ValueError("Unsafe root")
        self.files = base / "objects"
        self.files.mkdir(exist_ok=True)
        if self.files.is_symlink():
            raise ValueError("Unsafe object directory")
        self.lock = (base / "coordinator.lock").open("a")
        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.db = sqlite3.connect(base / "state.sqlite3")
        self.db.row_factory = sqlite3.Row
        self.sql = self.db.execute
        self.sql("pragma foreign_keys=on")
        version = self.sql("pragma user_version").fetchone()[0]
        if not version:
            self.db.executescript((ROOT / "backend/migrations/001.sql").read_text())
        elif version != 1:
            raise RuntimeError("Unknown schema")
        row = self.sql("select config from settings").fetchone()
        self.config = DEFAULTS | (json.loads(row[0]) if row else {})
        self.readers = Counter()
        self.accesses = {}
        try:
            self.recover()
            self.prune()
        except BaseException:
            # Failed startup must not retain the coordinator lease in this process.
            self.db.close()
            self.lock.close()
            raise

    def close(self):
        self.flush_accesses()
        self.db.close()
        self.lock.close()

    def rows(self, query, *params):
        return [dict(r) for r in self.sql(query, params)]

    def get(self, key):
        rows = self.rows("select * from resources where id=?", key)
        if not rows:
            raise KeyError(key)
        return rows[0]

    def path(self, key, suffix=".blob"):
        if not re.fullmatch("[a-f0-9]{64}", key):
            raise ValueError("Invalid digest")
        p = self.files / (key + suffix)
        if p.is_symlink() or (
            p.exists() and (not p.is_file() or p.stat().st_nlink != 1)
        ):
            raise ValueError("Unsafe object")
        return p

    def count(self, name, n=1):
        self.sql(
            "insert into metrics values(?,?) on conflict(key) do update set value=value+excluded.value",
            (name, n),
        )

    def record_read(self, key: str, total: int):
        hits, size, _ = self.accesses.get(key, (0, 0, 0))
        self.accesses[key] = (hits + 1, size + total, time.time())
        if len(self.accesses) >= 256:
            self.flush_accesses()

    def flush_accesses(self):
        # Only telemetry can be lost on a crash. Publication always commits separately.
        if not self.accesses:
            return
        with self.db:
            hits = sum(x[0] for x in self.accesses.values())
            self.count("lookups", hits)
            self.count("hits", hits)
            self.count("local", sum(x[1] for x in self.accesses.values()))
            self.db.executemany(
                "update resources set hits=hits+?,used=? where id=?",
                [(count, at, key) for key, (count, _, at) in self.accesses.items()],
            )
        self.accesses.clear()

    def prune(self):
        cutoff = time.time() - self.config["retention"] * 86400
        with self.db:
            self.sql(
                "delete from requests where coalesce(done,cancelled)>0 and coalesce(done,cancelled)<?",
                (cutoff,),
            )
            self.sql("delete from samples where at<?", (cutoff,))

    def await_worker_release(self, key):
        """Reconcile only after a dying previous worker releases its file lease."""
        path = self.path(key, ".lock")
        if not path.exists():
            return
        with os.fdopen(os.open(path, os.O_RDWR | os.O_NOFOLLOW), "rb") as lease:
            deadline = time.monotonic() + 5
            while True:
                try:
                    fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    return
                except BlockingIOError:
                    if time.monotonic() >= deadline:
                        raise RuntimeError(
                            "Previous transfer still holds its object lease"
                        )
                    time.sleep(0.02)

    def recover(self):
        with self.db:
            for r in self.rows("select * from resources"):
                k = r["id"]
                self.await_worker_release(k)
                blob = self.path(k)
                part = self.path(k, ".part")
                if (
                    blob.exists()
                    and blob.stat().st_size == r["size"]
                    and digest(blob) == k
                ):
                    self.finish(k, recovered=True)
                    part.unlink(missing_ok=True)
                    for suffix in (".etag", ".chunks"):
                        self.path(k, suffix).unlink(missing_ok=True)
                    continue
                if blob.exists():
                    blob.unlink()
                self.sql("delete from pages where resource=?", (k,))
                n = part.stat().st_size if part.exists() else 0
                state = r["status"]
                if state == "active":
                    state = "queued"
                if state == "ready":
                    state = "available" if r["source"] else "failed"
                self.sql(
                    "update resources set status=?,progress=? where id=?", (state, n, k)
                )

    def approve(
        self,
        key: str,
        title: str,
        category: str,
        mime: str,
        credit: str,
        size: int,
        source: str | None,
    ):
        self.path(key)
        if source is not None:
            parsed = urlsplit(source)
            if (
                parsed.scheme not in ("http", "https")
                or not parsed.hostname
                or parsed.username is not None
                or len(source.encode()) > 4096
                or any(ord(c) <= 32 for c in source)
            ):
                raise ValueError("Use an approved HTTP(S) URL without credentials")
        if (
            not title.strip()
            or not credit.strip()
            or not category.strip()
            or max(map(len, (title, credit, category))) > 240
        ):
            raise ValueError("Supply short title, category and permission/attribution")
        if mime not in TYPES or not 0 <= size <= 2**40:
            raise ValueError("Unsupported metadata")
        with self.db:
            self.sql(
                """insert into resources(id,title,category,mime,attribution,size,source)
                values(?,?,?,?,?,?,?) on conflict(id) do update set source=coalesce(excluded.source,resources.source)
                where size=excluded.size""",
                (key, title, category, mime, credit, size, source),
            )
            if self.get(key)["size"] != size:
                raise ValueError("Digest size conflict")

    def finish(self, key, recovered=False):
        now = time.time()
        self.sql(
            """update resources set status='ready',progress=size,error=null,retry=0,
            stored=case when ? and stored>0 then stored else ? end,
            used=case when ? and used>0 then used else ? end where id=?""",
            (recovered, now, recovered, now, key),
        )
        self.sql(
            "update requests set done=? where resource=? and done is null and cancelled is null",
            (now, key),
        )

    def publish(self, key):
        part = self.path(key, ".part")
        size = self.get(key)["size"]
        if not part.is_file() or part.stat().st_size != size or digest(part) != key:
            raise ValueError("Cannot publish unverified object")
        with self.db:
            part.replace(self.path(key))
            self.path(key, ".etag").unlink(missing_ok=True)
            self.path(key, ".chunks").unlink(missing_ok=True)
            self.finish(key)

    def cache(self):
        used = reserved = 0
        for r in self.rows("select id,size,status from resources"):
            if r["status"] == "ready":
                used += r["size"]
            else:
                part = self.path(r["id"], ".part")
                n = part.stat().st_size if part.exists() else 0
                used += n
                if r["status"] == "active":
                    reserved += max(0, r["size"] - n)
        return {"used": used, "reserved": reserved, "budget": self.config["budget"]}

    def reserve(self, key):
        self.flush_accesses()
        r = self.get(key)
        cache = self.cache()
        part = self.path(key, ".part")
        extra = max(0, r["size"] - (part.stat().st_size if part.exists() else 0))
        need = cache["used"] + cache["reserved"] + extra - cache["budget"]
        if extra + cache["reserved"] > shutil.disk_usage(self.files).free:
            raise ValueError("Insufficient disk space")
        if need <= 0:
            return
        options = [
            Entry(
                row["id"],
                row["size"],
                row["stored"],
                row["used"],
                row["hits"],
                row["priority"],
            )
            for row in self.rows(
                "select * from resources where status='ready' and pinned=0 and source is not null"
            )
            if not self.readers[row["id"]] and row["id"] != key
        ]
        if sum(e.size for e in options) < need:
            raise ValueError("Insufficient unprotected cache space")
        with self.db:
            for victim in victims(
                options, self.config["eviction"], time.time(), Random()
            ):
                self.path(victim.key).unlink(missing_ok=True)
                self.sql("delete from pages where resource=?", (victim.key,))
                self.sql(
                    "update resources set status='available',progress=0 where id=?",
                    (victim.key,),
                )
                self.count("evictions")
                need -= victim.size
                if need <= 0:
                    break

    def ingest(self, path: Path, title, category, mime, credit):
        key = digest(path)
        self.approve(key, title, category, mime, credit, path.stat().st_size, None)
        if self.get(key)["status"] == "ready":
            return key
        self.reserve(key)
        part = self.path(key, ".part")
        with path.open("rb") as src, part.open("xb") as out:
            shutil.copyfileobj(src, out)
        if digest(part) != key:
            part.unlink()
            raise ValueError("Import changed")
        self.publish(key)
        with self.db:
            self.sql("update resources set pinned=1 where id=?", (key,))
        return key

    def request(self, key, client, deadline):
        r = self.get(key)
        if r["status"] == "ready" and not self.path(key).is_file():
            with self.db:
                self.sql(
                    "update resources set status=?,progress=0 where id=?",
                    ("available" if r["source"] else "failed", key),
                )
                self.sql("delete from pages where resource=?", (key,))
            r = self.get(key)
        if not r["source"] and r["status"] != "ready":
            raise ValueError("Reimport the original file")
        existing = self.rows(
            "select id from requests where resource=? and client=? and done is null and cancelled is null",
            key,
            client,
        )
        if existing:
            return existing[0]["id"]
        if (
            self.sql(
                "select count(*) from requests where done is null and cancelled is null"
            ).fetchone()[0]
            >= 4096
        ):
            raise ValueError("Queue full")
        uid = secrets.token_hex(16)
        now = time.time()
        ready = r["status"] == "ready"
        with self.db:
            self.sql(
                "insert into requests values(?,?,?,?,?,?,null)",
                (uid, key, client, now, deadline, now if ready else None),
            )
            if r["status"] in ("available", "cancelled", "failed"):
                self.sql(
                    "update resources set status='queued',retry=0,attempts=0,error=null where id=?",
                    (key,),
                )
            elif not ready:
                self.count("merged")
        return uid

    def backlog(self):
        groups = {}
        for r in self.rows(
            """select resource,created,deadline,size-progress as remaining,priority,last_turn
            from requests join resources on resource=resources.id where status='queued'
            and done is null and cancelled is null and retry<=? order by created""",
            time.time(),
        ):
            groups.setdefault(r["resource"], []).append(r)
        jobs = [
            Job(
                k,
                rs[0]["created"],
                rs[0]["remaining"],
                tuple(r["deadline"] for r in rs),
                rs[0]["priority"],
                rs[0]["last_turn"],
            )
            for k, rs in groups.items()
        ]
        if not jobs:
            return []
        return order(jobs, self.config["scheduler"], time.time(), self.speed()["ewma"])

    def speed(self):
        samples = self.rows(
            "select bytes/seconds as speed from samples where seconds>0 and bytes>0 and at>? order by id desc limit 30",
            time.time() - 3600,
        )
        return network([r["speed"] for r in reversed(samples)])
