from __future__ import annotations

from typing import Any

from src.mcp.registry import discover_tools, find_tool
from src.mcp.tools import invoke_tool
from src.memory.schemas import ToolSpec


class MemoryToolingError(RuntimeError):
    pass


def _require_tool(tools: list[ToolSpec], name: str) -> ToolSpec:
    tool = find_tool(tools, name)
    if tool is None:
        raise MemoryToolingError(f"Required MCP tool not found: {name}")
    return tool


def commit_memory_via_mcp(
    registry_url: str,
    *,
    text: str,
    metadata: dict[str, Any] | None = None,
    id: str | None = None,
) -> str:
    tools = discover_tools(registry_url)
    tool = _require_tool(tools, "commit_memory")
    payload: dict[str, Any] = {"text": text}
    if metadata:
        payload["metadata"] = metadata
    if id:
        payload["id"] = id
    res = invoke_tool(registry_url, tool, payload)
    mem_id = res.get("id")
    if not isinstance(mem_id, str) or not mem_id:
        raise MemoryToolingError("commit_memory did not return a valid id")
    return mem_id


def query_memory_via_mcp(registry_url: str, *, query: str, top_k: int = 5) -> list[dict[str, Any]]:
    tools = discover_tools(registry_url)
    tool = _require_tool(tools, "query_memory")
    res = invoke_tool(registry_url, tool, {"query": query, "top_k": top_k})
    results = res.get("results", [])
    if not isinstance(results, list):
        raise MemoryToolingError("query_memory returned invalid results")
    return results
