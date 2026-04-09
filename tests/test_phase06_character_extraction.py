from __future__ import annotations

import pytest

from src.agents.character_designer import _extract_characters_with_ollama
from src.memory.schemas import HITLDecision, WriterRoomState
from src.models.manifest import DialogueLine, Scene, SceneManifest


def test_character_extraction_fallback_when_ollama_unavailable(monkeypatch: pytest.MonkeyPatch):
    # Force _extract_characters_with_ollama to raise
    def boom(_state):
        raise RuntimeError("no ollama")

    monkeypatch.setattr("src.agents.character_designer._extract_characters_with_ollama", boom)

    manifest = SceneManifest(
        mode="manual",
        scenes=[
            Scene(
                scene_id="scene_01",
                heading="INT. ROOM - DAY",
                characters=["ALI", "SARA"],
                actions=["Does something."],
                dialogues=[DialogueLine(speaker="ALI", text="Hi")],
            )
        ],
    )
    state = WriterRoomState(mode="manual", scene_manifest=manifest, hitl=HITLDecision(approved=True))

    from src.agents.character_designer import character_designer_agent

    out = character_designer_agent(state)
    assert out.character_db is not None
    names = {c.name for c in out.character_db.characters}
    assert names == {"ALI", "SARA"}

