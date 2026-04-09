from __future__ import annotations

from typing import Any

import requests

from src.memory.schemas import ToolSpec


class MCPRegistryError(RuntimeError):
    pass


def discover_tools(registry_url: str, *, timeout_s: float = 10.0) -> list[ToolSpec]:
    """
    Discover tools dynamically from an MCP registry.

    Expected endpoint (minimal, project-defined contract for now):
    - GET {registry_url}/tools
      -> { "tools": [ { "name": str, "description": str|null, "input_schema": object|null }, ... ] }

    Phase 03 focuses on discovery + typed representation.
    """
    base = registry_url.rstrip("/")
    url = f"{base}/tools"
    try:
        resp = requests.get(url, timeout=timeout_s)
    except requests.RequestException as e:
        raise MCPRegistryError(f"Failed to connect to MCP registry at {url}") from e

    if resp.status_code != 200:
        raise MCPRegistryError(f"MCP registry returned {resp.status_code} for {url}: {resp.text}")

    data: dict[str, Any] = resp.json()
    raw_tools = data.get("tools", [])
    return [ToolSpec.model_validate(t) for t in raw_tools]


def find_tool(tools: list[ToolSpec], name: str) -> ToolSpec | None:
    for t in tools:
        if t.name == name:
            return t
    return None
