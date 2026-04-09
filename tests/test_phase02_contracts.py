from __future__ import annotations

import os

import pytest

from src.agents.character_designer import character_designer_agent
from src.agents.hitl import hitl_agent
from src.agents.image_synthesizer import image_synthesizer_agent
from src.agents.validator import validator_agent
from src.memory.schemas import WriterRoomState


VALID_MANUAL_SCRIPT = """
INT. COMPUTER LAB - DAY
Students work at glowing monitors.
UMER: We need a system that turns prompts into scenes.
[VISUAL: overhead shot, close-up on notebook diagrams]
SARA: Then we validate uploaded scripts too.

EXT. CAMPUS WALKWAY - EVENING
They walk outside, laptops in hand.
UMER: Tomorrow we demo prompt-in, screenplay-out.
"""


def test_validator_agent_success_populates_scene_manifest():
    state = WriterRoomState(mode="manual", raw_script=VALID_MANUAL_SCRIPT)
    state = validator_agent(state)

    assert state.scene_manifest is not None
    assert state.scene_manifest.mode == "manual"
    assert state.errors == []
    assert len(state.scene_manifest.scenes) >= 2


def test_validator_agent_failure_adds_structured_errors():
    # Has a scene heading + dialogue, but no action/description lines.
    bad_script = """
INT. ROOM - DAY
ALI: Hello.
"""
    state = WriterRoomState(mode="manual", raw_script=bad_script)
    state = validator_agent(state)

    assert state.scene_manifest is None
    codes = {e.code for e in state.errors}
    assert "missing_scene_headings" not in codes
    assert "missing_dialogue_labels" not in codes
    assert "missing_action_descriptions" in codes


def test_hitl_gates_character_designer_until_approved():
    state = WriterRoomState(mode="manual", raw_script=VALID_MANUAL_SCRIPT)
    state = validator_agent(state)

    # No HITL decision yet → should block character extraction
    state = character_designer_agent(state)
    assert state.character_db is None
    codes = {e.code for e in state.errors}
    assert "hitl_not_approved" in codes


def test_character_designer_after_hitl_approval_populates_character_db():
    state = WriterRoomState(mode="manual", raw_script=VALID_MANUAL_SCRIPT)
    state = validator_agent(state)
    state = hitl_agent(state, approved=True, notes="ok")
    state = character_designer_agent(state)

    assert state.character_db is not None
    assert state.character_db.characters
    names = {c.name for c in state.character_db.characters}
    assert "UMER" in names
    assert "SARA" in names


def test_image_synthesizer_requires_hitl_character_db_and_registry_url(monkeypatch: pytest.MonkeyPatch):
    state = WriterRoomState(mode="manual", raw_script=VALID_MANUAL_SCRIPT)
    state = validator_agent(state)

    # Without HITL approval it should error
    state = image_synthesizer_agent(state)
    assert any(e.code == "hitl_not_approved" for e in state.errors)

    # With approval but without character_db it should error
    state2 = WriterRoomState(mode="manual", raw_script=VALID_MANUAL_SCRIPT)
    state2 = validator_agent(state2)
    state2 = hitl_agent(state2, approved=True)
    state2 = image_synthesizer_agent(state2)
    assert any(e.code == "missing_character_db" for e in state2.errors)

    # With approval + character_db but without MCP registry URL it should error
    monkeypatch.delenv("MCP_REGISTRY_URL", raising=False)
    state3 = WriterRoomState(mode="manual", raw_script=VALID_MANUAL_SCRIPT)
    state3 = validator_agent(state3)
    state3 = hitl_agent(state3, approved=True)
    state3 = character_designer_agent(state3)
    state3 = image_synthesizer_agent(state3)
    assert any(e.code == "missing_mcp_registry_url" for e in state3.errors)

