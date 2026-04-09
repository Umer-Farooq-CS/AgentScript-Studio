from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.mcp.local_registry import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    # Isolate Chroma persistence for tests
    monkeypatch.setenv("CHROMA_PERSIST_DIR", str(tmp_path / "chroma"))
    return TestClient(app)


def test_list_tools(client: TestClient):
    r = client.get("/tools")
    assert r.status_code == 200
    data = r.json()
    names = {t["name"] for t in data["tools"]}
    assert "commit_memory" in names
    assert "query_memory" in names
    assert "generate_character_image" in names


def test_commit_memory_and_query_memory_roundtrip(client: TestClient):
    r1 = client.post("/tools/commit_memory/invoke", json={"text": "hello memory", "metadata": {"tag": "t1"}})
    assert r1.status_code == 200
    j1 = r1.json()
    assert j1["ok"] is True
    mem_id = j1["result"]["id"]
    assert isinstance(mem_id, str) and mem_id

    r2 = client.post("/tools/query_memory/invoke", json={"query": "hello", "top_k": 3})
    assert r2.status_code == 200
    j2 = r2.json()
    assert j2["ok"] is True
    results = j2["result"]["results"]
    assert isinstance(results, list)
    assert any(item["id"] == mem_id for item in results)


def test_invoke_missing_required_fields_returns_ok_false(client: TestClient):
    r = client.post("/tools/commit_memory/invoke", json={})
    assert r.status_code == 200
    j = r.json()
    assert j["ok"] is False
    assert j["error"]["code"] == "missing_required_fields"


def test_unknown_tool_returns_404(client: TestClient):
    r = client.post("/tools/does_not_exist/invoke", json={})
    assert r.status_code == 404

