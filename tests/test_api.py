from fastapi.testclient import TestClient

from orrery.server import create_app


def _client():
    return TestClient(create_app())


def test_meta_endpoint():
    r = _client().get("/api/meta")
    assert r.status_code == 200
    data = r.json()
    assert data["name"] == "Orrery"
    assert data["project_count"] >= 25
    assert data["chunk_count"] > 0


def test_projects_endpoint_lists_known_projects():
    r = _client().get("/api/projects")
    assert r.status_code == 200
    names = {p["name"] for p in r.json()}
    assert "mutant" in names
    assert "udhavi" in names


def test_ask_endpoint():
    r = _client().post("/api/ask", json={"question": "Which project detects API drift?", "use_llm": False})
    assert r.status_code == 200
    data = r.json()
    assert data["source"] == "fallback"
    assert any(c["project_name"] == "shadow" for c in data["citations"])


def test_sweep_endpoint():
    r = _client().get("/api/sweep")
    assert r.status_code == 200
    data = r.json()
    assert data["accuracy"] >= 0.85


def test_dashboard_is_served():
    r = _client().get("/web/index.html")
    assert r.status_code == 200
    assert "Orrery" in r.text
