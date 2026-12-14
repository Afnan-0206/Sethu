import hashlib
import time
from random import Random

import pytest
from fastapi.testclient import TestClient

from backend.api import create
from backend.policies import Entry, Job, network, order, victims
from backend.store import Store
from backend.worker import Dispatcher

AUTH = {"Authorization": "Bearer test-operator"}
API = "/api/v1"


def server(path):
    return TestClient(
        create(path, "test-operator", True),
        base_url="http://127.0.0.1",
        client=("127.0.0.1", 45123),
    )


def item(c, n):
    return c.get(API + "/resources").json()["items"][n]


def ask(c, key, who="a"):
    r = c.post(
        API + "/requests", json={"client": who * 18, "resource": key, "minutes": 5}
    )
    assert r.status_code == 201, r.text
    return r.json()["id"]


def wait_for(c, k, state):
    for _ in range(180):
        r = c.get(API + "/resources/" + k).json()
        if r["status"] == state:
            return r
        time.sleep(0.1)
    raise AssertionError(r)


def test_order_preview(tmp_path, monkeypatch):
    async def no_transfers(self):
        return None

    monkeypatch.setattr(Dispatcher, "loop", no_transfers)
    with server(tmp_path) as c:
        jobs = [
            r
            for r in c.get(API + "/resources").json()["items"]
            if r["status"] == "available"
        ]
        a, b = (r["id"] for r in jobs[:2])
        ask(c, a)
        ask(c, b)
        ask(c, b, "b")
        change = c.patch(API + "/settings", headers=AUTH, json={"scheduler": "demand"})
        assert change.status_code == 200

        def snapshot():
            rows = c.get(API + "/downloads").json()
            return [(r["id"], r["rank"]) for r in rows]

        assert snapshot() == [(b, 1), (a, 2)]
        assert c.post(API + f"/downloads/{b}/pause", headers=AUTH).status_code == 200
        assert snapshot() == [(a, 1), (b, None)]


def test_library(tmp_path):
    with server(tmp_path) as c:
        assert c.get(API + "/operator").status_code == 403
        assert c.get(API + "/operator", headers=AUTH).status_code == 200
        assert c.get(API + "/resources/unknown").status_code == 404
        assert c.get(API + "/health").json()["engine"]
        assert c.get(API + "/resources?limit=2").json()["total"] == 9
        k = item(c, 0)["id"]
        path = API + "/resources/" + k + "/content"
        data = c.get(path).content
        assert hashlib.sha256(data).hexdigest() == k
        partial = c.get(path, headers={"Range": "bytes=5-18"})
        assert partial.status_code == 206 and partial.content == data[5:19]
        assert c.get(path, headers={"Range": "bytes=999999-"}).status_code == 416
        assert c.patch(API + "/settings", json={"workers": 1}).status_code == 403
        assert (
            c.patch(API + "/settings", headers=AUTH, json={"workers": 1}).status_code
            == 200
        )
        assert (
            c.patch(API + "/settings", headers=AUTH, json={"budget": 1024}).status_code
            == 409
        )
        assert c.post(API + "/demo/down", headers=AUTH).status_code == 200
        assert c.get(path).content == data
        assert c.get(API + "/search?q=round%20robin").json()
        assert c.get(API + "/analytics").json()["local"] == 2 * len(data) + 14
        assert (
            c.post(
                API + "/requests", json={"resource": "../file", "client": "x"}
            ).status_code
            == 422
        )
        assert c.get(API + "/resources?limit=201").status_code == 422
        assert c.get(API + "/settings").json()["rate"] == 0
        assert "source" not in item(c, 0)
        assert c.get("/openapi.json").status_code == 200


def test_queue(tmp_path):
    with server(tmp_path) as c:
        key = item(c, 3)["id"]
        rid = ask(c, key)
        assert rid == ask(c, key)
        ask(c, key, "b")
        wait_for(c, key, "active")
        time.sleep(0.6)
        url = API + "/downloads/" + key
        assert c.post(url + "/pause", headers=AUTH).status_code == 200
        assert wait_for(c, key, "paused")["progress"] > 0
    with server(tmp_path) as c:
        assert item(c, 3)["status"] == "paused"
        assert c.post(url + "/resume", headers=AUTH).status_code == 200
        wait_for(c, key, "ready")
        assert c.get(API + "/requests/" + rid).json()["done"]
        assert c.get(API + "/analytics").json()["merged"] == 1
        assert (
            hashlib.sha256(
                c.get(API + "/resources/" + key + "/content").content
            ).hexdigest()
            == key
        )
        second = item(c, 4)["id"]
        rid = ask(c, second)
        wait_for(c, second, "active")
        assert (
            c.post(API + "/downloads/" + second + "/cancel", headers=AUTH).status_code
            == 200
        )
        assert c.get(API + "/requests/" + rid).json()["cancelled"]
        assert not (tmp_path / "objects" / (second + ".part")).exists()


def test_recovery(tmp_path):
    original = tmp_path / "notes"
    original.write_text("important")
    s = Store(tmp_path / "db")
    key = s.ingest(original, "Notes", "Class", "text/plain", "Owned")
    assert s.get(key)["pinned"]
    s.path(key).write_text("corrupted")
    s.close()
    s = Store(tmp_path / "db")
    assert s.get(key)["status"] == "failed"
    assert original.read_text() == "important"
    s.close()


def test_interrupted_publication(tmp_path):
    s = Store(tmp_path)
    data = b"only publish verified copies"
    k = hashlib.sha256(data).hexdigest()
    s.approve(
        k, "Notes", "Class", "text/plain", "Own", len(data), "http://127.0.0.1/notes"
    )
    s.request(k, "user", None)
    with s.db:
        s.sql("update resources set status='active' where id=?", (k,))
    s.path(k, ".part").write_bytes(data[:10])
    s.close()
    s = Store(tmp_path)
    assert s.get(k)["status"] == "queued" and s.get(k)["progress"] == 10
    s.path(k, ".part").write_bytes(data)
    s.path(k, ".part").replace(s.path(k))
    s.close()
    s = Store(tmp_path)
    assert s.get(k)["status"] == "ready"
    assert s.sql("select done from requests").fetchone()[0]
    s.close()


def test_outage_retry(tmp_path):
    with server(tmp_path) as c:
        k = item(c, 3)["id"]
        assert c.post(API + "/demo/down", headers=AUTH).status_code == 200
        ask(c, k)
        for _ in range(80):
            if c.get(API + "/analytics").json().get("retries"):
                break
            time.sleep(0.1)
        else:
            pytest.fail("worker did not report an interruption")
        assert c.get(API + "/resources/" + k + "/content").status_code == 409
        assert c.post(API + "/demo/normal", headers=AUTH).status_code == 200
        wait_for(c, k, "ready")


def test_eviction(tmp_path):
    s = Store(tmp_path)
    keys = []
    for value in (b"a", b"b", b"c"):
        key = hashlib.sha256(value).hexdigest()
        s.approve(key, "Test", "Lab", "text/plain", "Own", 1, "http://127.0.0.1/file")
        keys.append(key)
        if value != b"c":
            s.path(key, ".part").write_bytes(value)
            s.publish(key)
    s.config["budget"] = 2
    s.readers[keys[0]] = 1
    with s.db:
        s.sql("update resources set pinned=1 where id=?", (keys[1],))
    with pytest.raises(ValueError):
        s.reserve(keys[2])
    assert s.path(keys[0]).exists()
    s.readers.clear()
    s.reserve(keys[2])
    assert not s.path(keys[0]).exists() and s.path(keys[1]).exists()
    s.close()


def test_policies():
    jobs = [Job("a", 0, 500, (100,)), Job("b", 20, 100, (50, 40), 3)]
    assert order(jobs, "fcfs", 20, None)[0].key == "a"
    for p in ("sjf", "priority", "edf", "benefit", "demand"):
        assert order(jobs, p, 20, 0)[0].key == "b"
    assert order(jobs, "adaptive", 310, 100)[0].key == "a"
    assert network([])["ewma"] is None
    assert network([100, 200])["ewma"] == 130
    entries = [Entry("a", 1, 0, 3, 5), Entry("b", 2, 1, 2, 1)]
    assert victims(entries, "fifo", 4, Random(1))[0].key == "a"
    assert victims(entries, "lru", 4, Random(1))[0].key == "b"
