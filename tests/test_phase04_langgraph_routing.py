from __future__ import annotations

import json
from pathlib import Path

from src.memory.schemas import HITLDecision, WriterRoomState
from src.models.manifest import SceneManifest
from src.workflows.writer_room_graph import build_writer_room_graph, invoke_writer_room


def test_manual_routes_validator_to_hitl_then_end_when_not_approved(tmp_path: Path):
    # Manual script with everything needed for validator to succeed
    script = """
INT. ROOM - DAY
ALI: Hello.
He sits down.
"""
    artifacts = tmp_path / "artifacts"
    graph = build_writer_room_graph()

    state = WriterRoomState(mode="manual", raw_script=script, artifacts_dir=str(artifacts))
    # No HITL decision provided -> hitl_node default-denies -> END
    out = invoke_writer_room(graph, state)

    assert out.scene_manifest is not None
    assert out.hitl is not None
    assert out.hitl.approved is False
    # Outputs node should not run because we ended after hitl
    assert not (artifacts / "scene_manifest.json").exists()


def test_autonomous_routes_scriptwriter_to_outputs_when_approved(monkeypatch, tmp_path: Path):
    # Stub the LLM call for deterministic offline test
    def fake_generate(prompt: str, *, model: str, host: str) -> SceneManifest:
        data = {
            "version": "1.0",
            "mode": "autonomous",
            "title": "T",
            "logline": None,
            "scenes": [
                {
                    "scene_id": "scene_01",
                    "heading": "INT. LAB - DAY",
                    "setting": "lab",
                    "time_of_day": "day",
                    "characters": ["UMER"],
                    "actions": ["Types code."],
                    "dialogues": [{"speaker": "UMER", "text": "Ship it."}],
                    "visual_cues": {"camera": None, "lighting": None, "style": None, "props": [], "notes": None},
                }
            ],
        }
        return SceneManifest.model_validate(data)

    monkeypatch.setattr("src.agents.scriptwriter.generate_manifest_from_prompt", fake_generate)

    artifacts = tmp_path / "artifacts"
    graph = build_writer_room_graph()

    state = WriterRoomState(
        mode="autonomous",
        prompt="Write a scene",
        hitl=HITLDecision(approved=True, notes="ok"),
        artifacts_dir=str(artifacts),
        ollama_model="qwen2.5:14b-instruct",
        ollama_host="http://127.0.0.1:11434",
    )
    out = invoke_writer_room(graph, state)

    assert out.scene_manifest is not None
    assert (artifacts / "scene_manifest.json").exists()

    data = json.loads((artifacts / "scene_manifest.json").read_text(encoding="utf-8"))
    assert data["mode"] == "autonomous"
