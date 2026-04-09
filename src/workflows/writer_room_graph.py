from __future__ import annotations

import os
import time
from typing import Literal

from langgraph.graph import END, StateGraph

from src.agents.character_designer import character_designer_agent
from src.agents.hitl import hitl_agent
from src.agents.image_synthesizer import image_synthesizer_agent
from src.agents import scriptwriter as scriptwriter_agent
from src.agents.validator import validator_agent
from src.io.exporters import write_character_db, write_character_db_placeholder, write_scene_manifest
from src.memory.vector_store import commit_memory_via_mcp
from src.memory.schemas import AgentError, WriterRoomState


def mode_selector_node(state: WriterRoomState) -> WriterRoomState:
    # Mode is already set by caller; this node exists for explicit routing.
    return state


def validator_node(state: WriterRoomState) -> WriterRoomState:
    return validator_agent(state)


def scriptwriter_node(state: WriterRoomState) -> WriterRoomState:
    if state.mode != "autonomous":
        return state
    if not state.prompt:
        state.errors.append(
            AgentError(agent="scriptwriter", code="missing_prompt", message="prompt is required for autonomous mode.")
        )
        return state

    model = state.ollama_model or os.getenv("LLM_MODEL", "qwen2.5:14b-instruct")
    host = state.ollama_host or os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
    state.scene_manifest = scriptwriter_agent.generate_manifest_from_prompt(state.prompt, model=model, host=host)
    return state


def hitl_node(state: WriterRoomState) -> WriterRoomState:
    # UI is expected to set state.hitl before resuming; if missing, default-deny.
    approved = state.hitl.approved if state.hitl is not None else None
    notes = state.hitl.notes if state.hitl is not None else None
    return hitl_agent(state, approved=approved, notes=notes)


def character_node(state: WriterRoomState) -> WriterRoomState:
    return character_designer_agent(state)


def image_node(state: WriterRoomState) -> WriterRoomState:
    return image_synthesizer_agent(state)


def memory_commit_node(state: WriterRoomState) -> WriterRoomState:
    registry_url = state.mcp_registry_url or os.getenv("MCP_REGISTRY_URL")
    if not registry_url:
        state.warnings.append("MCP_REGISTRY_URL not set; skipping memory commit.")
        return state
    if state.scene_manifest is None:
        state.errors.append(
            AgentError(agent="memory_commit", code="missing_scene_manifest", message="scene_manifest required for memory commit.")
        )
        return state

    # Commit one entry per scene (simple, rubric-friendly)
    for sc in state.scene_manifest.scenes:
        text = f"{sc.heading}\n" + "\n".join(sc.actions) + "\n" + "\n".join([f"{d.speaker}: {d.text}" for d in sc.dialogues])
        metadata = {"type": "scene", "scene_id": sc.scene_id, "characters": sc.characters}
        try:
            commit_memory_via_mcp(registry_url, text=text, metadata=metadata, id=f"scene:{sc.scene_id}")
        except Exception as e:
            state.warnings.append(f"Memory commit failed for {sc.scene_id}: {e}")

    return state


def outputs_node(state: WriterRoomState) -> WriterRoomState:
    if state.scene_manifest is None:
        state.errors.append(
            AgentError(agent="outputs", code="missing_scene_manifest", message="scene_manifest must exist to write outputs.")
        )
        return state

    artifacts_dir = state.artifacts_dir or os.getenv("ARTIFACTS_DIR", "./artifacts")
    write_scene_manifest(state.scene_manifest, artifacts_dir=artifacts_dir)

    if state.character_db is not None:
        write_character_db(state.character_db, artifacts_dir=artifacts_dir)
    else:
        write_character_db_placeholder(artifacts_dir=artifacts_dir)
    return state


def _route_after_mode(state: WriterRoomState) -> Literal["validator", "scriptwriter"]:
    return "validator" if state.mode == "manual" else "scriptwriter"


def _route_after_hitl(state: WriterRoomState) -> Literal["character", "scriptwriter", "end"]:
    if state.hitl is None:
        return "end"
    if state.hitl.approved:
        return "character"
    # If rejected: allow auto-regenerate; manual ends with feedback.
    return "scriptwriter" if state.mode == "autonomous" else "end"


def build_writer_room_graph():
    g = StateGraph(WriterRoomState)

    g.add_node("mode_selector", mode_selector_node)
    g.add_node("validator", validator_node)
    g.add_node("scriptwriter", scriptwriter_node)
    g.add_node("hitl", hitl_node)
    g.add_node("character", character_node)
    g.add_node("image", image_node)
    g.add_node("memory_commit", memory_commit_node)
    g.add_node("outputs", outputs_node)

    g.set_entry_point("mode_selector")
    g.add_conditional_edges("mode_selector", _route_after_mode, {"validator": "validator", "scriptwriter": "scriptwriter"})

    g.add_edge("validator", "hitl")
    g.add_edge("scriptwriter", "hitl")

    g.add_conditional_edges(
        "hitl",
        _route_after_hitl,
        {"character": "character", "scriptwriter": "scriptwriter", "end": END},
    )

    g.add_edge("character", "image")
    g.add_edge("image", "memory_commit")
    g.add_edge("memory_commit", "outputs")
    g.add_edge("outputs", END)

    return g.compile()


def invoke_writer_room(graph, state: WriterRoomState) -> WriterRoomState:
    """
    LangGraph may return a raw dict depending on runtime; normalize to WriterRoomState.
    """
    # Prefer streaming so callers can see progress in real-time.
    # If streaming isn't supported by the installed LangGraph version, fall back to invoke().
    start = time.perf_counter()
    try:
        last_t = start
        for update in graph.stream(state, stream_mode="updates"):
            if not isinstance(update, dict) or not update:
                continue
            # update is usually {node_name: partial_state_dict_or_model}
            for node_name, payload in update.items():
                now = time.perf_counter()
                dt = now - last_t
                total = now - start
                print(f"[writer-room] step={node_name} +{dt:.2f}s (total {total:.2f}s)")
                last_t = now

                # Keep "state" moving forward so we can return the final state even in stream mode.
                if isinstance(payload, WriterRoomState):
                    state = payload
                elif isinstance(payload, dict):
                    try:
                        state = WriterRoomState.model_validate({**state.model_dump(), **payload})
                    except Exception:
                        # If payload isn't a state dict (some runtimes emit other info), ignore it.
                        pass
        return state
    except Exception:
        out = graph.invoke(state)
        if isinstance(out, WriterRoomState):
            return out
        return WriterRoomState.model_validate(out)
