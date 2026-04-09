from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.mcp.local_registry import app
from src.memory.vector_store import commit_memory_via_mcp, query_memory_via_mcp


@pytest.fixture()
def registry_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("CHROMA_PERSIST_DIR", str(tmp_path / "chroma"))
    return TestClient(app)


class _Resp:
    def __init__(self, status_code: int, data: dict):
        self.status_code = status_code
        self._data = data
        self.text = str(data)

    def json(self):
        return self._data


def test_memory_wrapper_commit_and_query(registry_client: TestClient, monkeypatch: pytest.MonkeyPatch):
    """
    The MCP client uses requests over HTTP. In tests we patch requests.get/post
    to route into the in-process FastAPI TestClient.
    """

    def fake_get(url: str, timeout: float):
        # Only /tools is needed for discovery
        assert url.endswith("/tools")
        r = registry_client.get("/tools")
        return _Resp(r.status_code, r.json())

    def fake_post(url: str, json: dict, timeout: float):
        # Expect /tools/<name>/invoke
        path = url.split("://", 1)[-1]
        path = "/" + path.split("/", 1)[-1]  # strip host
        r = registry_client.post(path, json=json)
        return _Resp(r.status_code, r.json())

    monkeypatch.setattr("requests.get", fake_get)
    monkeypatch.setattr("requests.post", fake_post)

    base = "http://registry.local"
    mem_id = commit_memory_via_mcp(base, text="writer room memory test", metadata={"tag": "t"})
    assert mem_id

    results = query_memory_via_mcp(base, query="writer room", top_k=5)
    assert any(r.get("id") == mem_id for r in results)

