"""Disposable local coordinator crashes, not physical power-loss claims."""

import asyncio
import fcntl
import hashlib
import os
import signal
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

import pytest

from backend.fixture import Origin
from backend.store import Store
from backend.worker import Dispatcher
from scripts.backup import backup, restore


def approve(store, data, url):
    key = hashlib.sha256(data).hexdigest()
    store.approve(key, "Generated", "Recovery lab", "text/plain", "Own", len(data), url)
    return key


def await_condition(predicate, timeout=8):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(0.02)
    pytest.fail("recovery fixture milestone timed out")


async def until_ready(store, key):
    dispatcher = Dispatcher(store)
    try:

        async def ready():
            while store.get(key)["status"] != "ready":
                await asyncio.sleep(0.025)

        await asyncio.wait_for(ready(), 15)
    finally:
        await dispatcher.close()


def crash_child(base, key, boundary, origin):
    # The child alone owns the temporary coordinator and worker. Kill only that
    # explicit process, after observing its deterministic boundary marker.
    script = """
import asyncio, os, sys
from pathlib import Path
from backend.store import Store
from backend.worker import Dispatcher
base, key, boundary = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
s = Store(base)
if boundary == 'reservation':
    s.reserve(key)
    with s.db:
        s.sql("update resources set status='active' where id=?", (key,))
    print("BOUNDARY", flush=True)
elif boundary in ('renamed', 'bad-renamed'):
    s.path(key, ".part").replace(s.path(key))
    print("BOUNDARY", flush=True)
else:
    async def main():
        dispatcher = Dispatcher(s)
        while True:
            part = s.path(key, ".part")
            if boundary == 'partial':
                if part.exists() and part.stat().st_size >= 131072:
                    break
            elif key in dispatcher.processes:
                break
            await asyncio.sleep(.01)
        print("BOUNDARY", flush=True)
        await asyncio.Event().wait()
    asyncio.run(main())
    raise AssertionError("unreachable")
import time
time.sleep(30)
"""
    child = subprocess.Popen(
        [sys.executable, "-c", script, str(base), key, boundary],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env={**os.environ, "NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1"},
    )
    try:
        # Avoid indefinite readline on a failed child.
        marker = []
        reader = threading.Thread(
            target=lambda: marker.append(child.stdout.readline()), daemon=True
        )
        reader.start()
        reader.join(12)
        assert marker == ["BOUNDARY\n"], f"child did not reach {boundary}"
        if boundary == "stall":
            await_condition(lambda: bool(origin.hits))
        child.kill()
        assert child.wait(timeout=5) == -signal.SIGKILL
    finally:
        if child.poll() is None:
            child.kill()
            child.wait(timeout=5)
        child.stdout.close()
        child.stderr.close()


@pytest.mark.parametrize(
    "boundary", ["reservation", "partial", "renamed", "bad-renamed", "stall"]
)
def test_coordinator_abrupt_exit_matrix(tmp_path, boundary):
    data = b"deterministic generated content\n" * 32768
    origin = Origin({"/object": data}, delay=0.025)
    library = tmp_path / "library"
    try:
        store = Store(library)
        cached = approve(store, b"verified offline", None)
        store.path(cached, ".part").write_bytes(b"verified offline")
        store.publish(cached)
        key = approve(store, data, origin.url + "/object")
        receipt = store.request(key, "test", None)
        if boundary == "renamed":
            # Crash exactly after a validated atomic rename and before the
            # SQLite ready/receipt transaction. The store rehashes on reopening.
            store.path(key, ".part").write_bytes(data)
            assert (
                hashlib.sha256(store.path(key, ".part").read_bytes()).hexdigest() == key
            )
        if boundary == "bad-renamed":
            # Damaged data of the expected size must never be published by recovery.
            store.path(key, ".part").write_bytes(b"!" * len(data))
            with store.db:
                store.sql("update resources set status='active' where id=?", (key,))
        if boundary == "stall":
            origin.mode = "stall"
        store.close()
        crash_child(library, key, boundary, origin)
        store = Store(library)
        try:
            assert store.cache()["reserved"] == 0
            assert store.get(cached)["status"] == "ready"
            assert store.path(cached).read_bytes() == b"verified offline"
            if boundary != "renamed":
                assert store.get(key)["status"] == "queued"
                assert (
                    store.sql(
                        "select done from requests where id=?", (receipt,)
                    ).fetchone()[0]
                    is None
                )
                # Simulate torn/corrupted checkpoint suffix before retry.
                if boundary == "partial":
                    part = store.path(key, ".part")
                    assert part.stat().st_size >= 131072
                    with part.open("r+b") as stream:
                        stream.seek(0)
                        stream.write(b"!bad!")
                origin.mode = "normal"
                origin.release_stall.set()
                asyncio.run(until_ready(store, key))
            assert store.get(key)["status"] == "ready"
            assert store.get(key)["progress"] == len(data)
            assert store.cache()["reserved"] == 0
            assert (
                store.sql(
                    "select done from requests where id=?", (receipt,)
                ).fetchone()[0]
                is not None
            )
            assert store.path(key).read_bytes() == data
        finally:
            store.close()
        origin.mode = "down"
        archive = tmp_path / "snapshot.tar.gz"
        backup(library, archive)
        restored = tmp_path / "restore"
        restore(archive, restored)
        with pytest.raises(ValueError):
            restore(archive, restored)
        store = Store(restored)
        try:
            assert store.cache()["reserved"] == 0
            assert store.get(key)["status"] == "ready"
            assert store.path(key).read_bytes() == data
            assert store.path(cached).read_bytes() == b"verified offline"
            assert (
                store.sql(
                    "select done from requests where id=?", (receipt,)
                ).fetchone()[0]
                is not None
            )
            assert library != restored
        finally:
            store.close()
    finally:
        origin.close()


def test_storage_fault_and_validation_gate(tmp_path, monkeypatch):
    data = b"expected"
    origin = Origin({"/object": data})
    s = Store(tmp_path)
    try:
        key = approve(s, data, origin.url + "/object")
        receipt = s.request(key, "test", None)
        # Inject low space only in the coordinator; don't fill any real disk.
        with monkeypatch.context() as patch:
            patch.setattr(
                "backend.store.shutil.disk_usage", lambda path: SimpleNamespace(free=0)
            )

            async def fail_reservation():
                dispatcher = Dispatcher(s)
                try:

                    async def failed():
                        while s.get(key)["status"] != "failed":
                            await asyncio.sleep(0.025)

                    await asyncio.wait_for(failed(), 5)
                finally:
                    await dispatcher.close()

            asyncio.run(fail_reservation())
        assert s.get(key)["error"] == "Insufficient disk space"
        assert s.cache()["reserved"] == 0
        s.path(key, ".part").write_bytes(b"corrupt!")
        with pytest.raises(ValueError, match="unverified"):
            s.publish(key)
        assert not s.path(key).exists()
        assert (
            s.sql("select done from requests where id=?", (receipt,)).fetchone()[0]
            is None
        )
        s.path(key, ".part").unlink()

        async def resume():
            dispatcher = Dispatcher(s)
            try:
                await dispatcher.control(key, "resume")

                async def ready():
                    while s.get(key)["status"] != "ready":
                        await asyncio.sleep(0.025)

                await asyncio.wait_for(ready(), 10)
            finally:
                await dispatcher.close()

        asyncio.run(resume())
        assert s.path(key).read_bytes() == data
    finally:
        s.close()
        origin.close()


def test_startup_reconciles_only_after_object_lease_release(tmp_path):
    data = b"partial generated body"
    store = Store(tmp_path)
    key = approve(store, data, "http://127.0.0.1:1/generated")
    store.path(key, ".part").write_bytes(data[:4])
    receipt = store.request(key, "test", None)
    lease = store.path(key, ".lock")
    with store.db:
        store.sql("update resources set status='active' where id=?", (key,))
    store.close()
    with lease.open("wb") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)

        # Simulate the prior worker still flushing/checkpointing as startup begins.
        def release():
            time.sleep(0.12)
            fcntl.flock(handle, fcntl.LOCK_UN)

        thread = threading.Thread(target=release)
        thread.start()
        start = time.monotonic()
        try:
            store = Store(tmp_path)
            assert time.monotonic() - start >= 0.08
            assert store.get(key)["status"] == "queued"
            assert store.get(key)["progress"] == 4
            assert store.cache()["reserved"] == 0
            assert (
                store.sql(
                    "select done from requests where id=?", (receipt,)
                ).fetchone()[0]
                is None
            )
            store.close()
        finally:
            thread.join()
