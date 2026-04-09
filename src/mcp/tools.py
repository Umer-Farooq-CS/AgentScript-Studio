from __future__ import annotations

from typing import Any

import requests

from src.mcp.registry import MCPRegistryError
from src.memory.schemas import ToolSpec


class MCPToolInvocationError(RuntimeError):
    pass


def validate_payload_against_schema(payload: dict[str, Any], schema: dict[str, Any] | None) -> None:
    """
    Phase 03: minimal validation.
    - If schema declares required fields, ensure they exist.
    Full JSONSchema validation can be added later if needed.
    """
    if not schema:
        return
    required = schema.get("required")
    if isinstance(required, list):
        missing = [k for k in required if k not in payload]
        if missing:
            raise MCPToolInvocationError(f"Missing required fields: {missing}")


def invoke_tool(
    registry_url: str,
    tool: ToolSpec,
    payload: dict[str, Any],
    *,
    timeout_s: float = 30.0,
) -> dict[str, Any]:
    """
    Invoke an MCP-discovered tool by name (schema-driven).

    Expected endpoint (minimal, project-defined contract for now):
    - POST {registry_url}/tools/{tool.name}/invoke
      body: payload (JSON)
      -> { "ok": true, "result": object } OR { "ok": false, "error": {...} }
    """
    validate_payload_against_schema(payload, tool.input_schema)

    base = registry_url.rstrip("/")
    url = f"{base}/tools/{tool.name}/invoke"
    try:
        resp = requests.post(url, json=payload, timeout=timeout_s)
    except requests.RequestException as e:
        raise MCPRegistryError(f"Failed to invoke MCP tool at {url}") from e

    if resp.status_code != 200:
        raise MCPToolInvocationError(f"Tool '{tool.name}' returned {resp.status_code}: {resp.text}")

    data: dict[str, Any] = resp.json()
    if data.get("ok") is True:
        return data.get("result", {})

    err = data.get("error") or {}
    raise MCPToolInvocationError(f"Tool '{tool.name}' invocation failed: {err}")
