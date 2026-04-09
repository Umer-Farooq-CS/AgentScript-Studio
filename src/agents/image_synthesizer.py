from __future__ import annotations

import os
from pathlib import Path

from src.mcp.registry import discover_tools, find_tool
from src.mcp.tools import invoke_tool
from src.memory.schemas import AgentError, WriterRoomState


def image_synthesizer_agent(state: WriterRoomState) -> WriterRoomState:
    """
    Contract:
    - Input: state.character_db exists and HITL approved
    - Output: character_db.image_refs populated (Phase 06) and images written to artifacts

    Phase 02: stub only. Phase 06 will integrate ComfyUI/Stable Diffusion via MCP.
    """
    if not state.hitl or not state.hitl.approved:
        state.errors.append(
            AgentError(
                agent="image_synthesizer",
                code="hitl_not_approved",
                message="HITL approval is required before image generation.",
            )
        )
        return state

    if state.character_db is None:
        state.errors.append(
            AgentError(
                agent="image_synthesizer",
                code="missing_character_db",
                message="character_db is required before image generation.",
            )
        )
        return state

    registry_url = _get_registry_url(state)
    if registry_url is None:
        return state

    tool = _get_image_tool(state, registry_url)
    if tool is None:
        return state

    artifacts_dir = state.artifacts_dir or os.getenv("ARTIFACTS_DIR", "./artifacts")
    _ensure_image_dir(artifacts_dir)
    _generate_images_for_characters(state, registry_url, tool, artifacts_dir)

    return state


def _build_character_image_prompt(name: str, appearance: str | None, style: str | None) -> str:
    parts = [f"Character reference portrait of {name}"]
    if appearance:
        parts.append(appearance)
    if style:
        parts.append(f"Style: {style}")
    parts.append("high quality, consistent face, neutral background")
    return ". ".join(parts)


def _get_registry_url(state: WriterRoomState) -> str | None:
    registry_url = state.mcp_registry_url or os.getenv("MCP_REGISTRY_URL")
    if not registry_url:
        state.errors.append(
            AgentError(
                agent="image_synthesizer",
                code="missing_mcp_registry_url",
                message="MCP_REGISTRY_URL is required to generate images via MCP.",
            )
        )
        return None
    return registry_url


def _get_image_tool(state: WriterRoomState, registry_url: str):
    tools = discover_tools(registry_url)
    tool = find_tool(tools, "generate_character_image")
    if tool is None:
        state.errors.append(
            AgentError(
                agent="image_synthesizer",
                code="missing_tool_generate_character_image",
                message="MCP tool 'generate_character_image' not found.",
            )
        )
        return None
    return tool


def _ensure_image_dir(artifacts_dir: str) -> None:
    (Path(artifacts_dir) / "image_assets").mkdir(parents=True, exist_ok=True)


def _generate_images_for_characters(state: WriterRoomState, registry_url: str, tool, artifacts_dir: str) -> None:
    comfy_wait_s = float(os.getenv("COMFYUI_HISTORY_TIMEOUT_S", "600"))
    for c in state.character_db.characters:
        prompt = _build_character_image_prompt(c.name, c.appearance, c.reference_style)
        try:
            res = invoke_tool(
                registry_url,
                tool,
                {
                    "prompt": prompt,
                    "character_id": c.character_id,
                    "artifacts_dir": artifacts_dir,
                    # How long the MCP registry should wait for /history/{prompt_id}
                    # to contain rendered outputs for this prompt.
                    "timeout_s": comfy_wait_s,
                },
                # ComfyUI runs can take a while; the MCP registry waits up to payload.timeout_s (default 120s),
                # so the client-side HTTP timeout must exceed that.
                timeout_s=float(os.getenv("MCP_TOOL_TIMEOUT_S", "300")),
            )
            _append_image_refs(c.image_refs, res.get("images", []))
        except Exception as e:
            state.warnings.append(f"Image generation failed for {c.name}: {e}")


def _append_image_refs(image_refs: list[str], images: object) -> None:
    if not isinstance(images, list):
        return
    for p in images:
        if isinstance(p, str):
            image_refs.append(p)
