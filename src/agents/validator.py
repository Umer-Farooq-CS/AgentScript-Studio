from __future__ import annotations

from src.io.script_ingest import parse_manual_script_to_manifest, validate_manual_script
from src.memory.schemas import AgentError, WriterRoomState


def validator_agent(state: WriterRoomState) -> WriterRoomState:
    """
    Contract:
    - Input: state.mode == 'manual' and state.raw_script is provided
    - Output (success): state.scene_manifest is populated
    - Output (failure): state.errors contains validation failures; scene_manifest stays None
    """
    if state.mode != "manual":
        return state
    if not state.raw_script:
        state.errors.append(
            AgentError(agent="validator", code="missing_raw_script", message="raw_script is required for manual mode.")
        )
        return state

    issues = validate_manual_script(state.raw_script)
    if issues:
        for i in issues:
            state.errors.append(
                AgentError(
                    agent="validator",
                    code=i.code,
                    message=i.message,
                    details={"suggestion": i.suggestion} if i.suggestion else None,
                )
            )
        return state

    state.scene_manifest = parse_manual_script_to_manifest(state.raw_script)
    return state
