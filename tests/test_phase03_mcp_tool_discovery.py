from __future__ import annotations

import json

import pytest

from src.mcp.registry import MCPRegistryError, discover_tools, find_tool
from src.mcp.tools import MCPToolInvocationError, invoke_tool
from src.memory.schemas import ToolSpec


class DummyResponse:
    def __init__(self, status_code: int, data: dict, text: str | None = None):
        self.status_code = status_code
        self._data = data
        self.text = text if text is not None else json.dumps(data)

    def json(self):
        return self._data


def test_discover_tools_returns_tool_specs(monkeypatch):
    def fake_get(url, timeout):
        assert url.endswith("/tools")
        return DummyResponse(
            200,
            {
                "tools": [
                    {
                        "name": "commit_memory",
                        "description": "Store something in memory",
                        "input_schema": {"required": ["text"]},
                    }
                ]
            },
        )

    monkeypatch.setattr("requests.get", fake_get)
    tools = discover_tools("http://registry.local")
    assert len(tools) == 1
    assert tools[0].name == "commit_memory"


def test_find_tool_by_name():
    tools = [ToolSpec(name="a"), ToolSpec(name="b")]
    assert find_tool(tools, "b").name == "b"
    assert find_tool(tools, "missing") is None


def test_invoke_tool_validates_required_fields(monkeypatch):
    def fake_post(url, json, timeout):
        raise AssertionError("Should not POST when payload invalid")

    monkeypatch.setattr("requests.post", fake_post)

    tool = ToolSpec(name="commit_memory", input_schema={"required": ["text"]})
    with pytest.raises(MCPToolInvocationError):
        invoke_tool("http://registry.local", tool, payload={})


def test_invoke_tool_success(monkeypatch):
    def fake_post(url, json, timeout):
        assert url.endswith("/tools/commit_memory/invoke")
        assert json == {"text": "hello"}
        return DummyResponse(200, {"ok": True, "result": {"id": "mem_1"}})

    monkeypatch.setattr("requests.post", fake_post)

    tool = ToolSpec(name="commit_memory", input_schema={"required": ["text"]})
    result = invoke_tool("http://registry.local", tool, payload={"text": "hello"})
    assert result["id"] == "mem_1"


def test_invoke_tool_non_200_raises(monkeypatch):
    def fake_post(url, json, timeout):
        return DummyResponse(500, {"ok": False, "error": {"message": "boom"}}, text="boom")

    monkeypatch.setattr("requests.post", fake_post)

    tool = ToolSpec(name="commit_memory", input_schema=None)
    with pytest.raises(MCPToolInvocationError):
        invoke_tool("http://registry.local", tool, payload={"x": 1})


def test_discover_tools_non_200_raises(monkeypatch):
    def fake_get(url, timeout):
        return DummyResponse(404, {"error": "not found"}, text="not found")

    monkeypatch.setattr("requests.get", fake_get)

    with pytest.raises(MCPRegistryError):
        discover_tools("http://registry.local")

