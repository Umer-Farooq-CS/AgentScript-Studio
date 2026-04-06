# Phase 03 - MCP tool discovery (no hardcoding)

## Goal

Satisfy the constraint: **all tools must be discovered dynamically via MCP** (no hardcoded APIs).

## What to do

1. **Implement MCP registry client**
   - Target files:
     - `src/mcp/registry.py` (discover tools at runtime)
     - `src/mcp/tools.py` (invoke tools using discovered schemas)

2. **Define tool discovery workflow**
   - Query MCP registry at startup or per-request
   - Store discovered tools + schemas into shared state

3. **Schema-driven invocation**
   - Ensure tool calls are validated against schema before execution
   - Handle missing tools:
     - fail gracefully
     - surface actionable error messages

4. **Identify required tools for Phase 1**
   - Script generation: `generate_script_segment`
   - Memory: `commit_memory`
   - Optional: `query_stock_footage` (for reference style inspiration)
   - Image generation: via MCP boundary (Stable Diffusion / ComfyUI access)

## Deliverable for this phase

- You can list available tools at runtime and call them without hardcoding endpoints.

