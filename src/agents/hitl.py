from __future__ import annotations

from src.memory.schemas import AgentError, HITLDecision, WriterRoomState


def hitl_agent(state: WriterRoomState, *, approved: bool | None = None, notes: str | None = None) -> WriterRoomState:
    """
    Human-in-the-loop checkpoint.

    Contract:
    - Input: state.scene_manifest must exist
    - Output: state.hitl must be set to approved/denied decision

    In the full system, approval is collected interactively (UI/CLI). For now, pass
    `approved=True/False` when calling.
    """
    if state.scene_manifest is None:
        state.errors.append(
            AgentError(agent="hitl", code="missing_scene_manifest", message="scene_manifest is required before HITL.")
        )
        return state

    if approved is None:
        state.hitl = HITLDecision(approved=False, notes="No HITL decision provided (default deny).")
        return state

    state.hitl = HITLDecision(approved=approved, notes=notes)
    return state
