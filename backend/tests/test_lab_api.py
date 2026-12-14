from fastapi.testclient import TestClient

from backend.api import create


def test_lab_isolated(tmp_path):
    with TestClient(
        create(tmp_path, ""), base_url="http://127.0.0.1", client=("127.0.0.1", 4000)
    ) as client:
        path = "/api/v1/experiments/compare"
        before = client.get("/api/v1/settings").json()
        run = client.post(
            path, json={"seed": 321, "policies": ["benefit", "adaptive_v2"]}
        )
        assert run.status_code == 200, run.text
        assert run.json()["synthetic"] and len(run.json()["results"]) == 2
        assert client.post(path, json={"users": 0}).status_code == 422
        assert client.get("/api/v1/settings").json() == before
        assert client.get("/api/v1/resources").json()["total"] == 0
        assert client.get("/api/v1/analytics").json()["requests"] == 0
        assert client.get("/api/v1/health").json()["local"]
        assert client.get("/api/v1/downloads").json() == []


def test_lan_computation_disabled(tmp_path):
    with TestClient(
        create(tmp_path, "", host="192.168.1.10"),
        base_url="http://192.168.1.10",
        client=("192.168.1.11", 4000),
    ) as client:
        assert client.post("/api/v1/experiments/compare", json={}).status_code == 403
        assert not client.get("/api/v1/health").json()["local"]
