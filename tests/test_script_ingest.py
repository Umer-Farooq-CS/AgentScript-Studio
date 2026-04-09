from __future__ import annotations

from src.io.script_ingest import parse_manual_script_to_manifest, validate_manual_script


def test_manual_script_parses_into_manifest():
    script = """
INT. CLASSROOM - DAY
The teacher writes on the board.
ALI: Today we learn agentic AI.
[VISUAL: bright whiteboard, close-up on marker]
SARA: Sounds fun.

EXT. COURTYARD - EVENING
Students walk outside.
ALI: Let's build a montage system.
"""
    issues = validate_manual_script(script)
    assert issues == []

    manifest = parse_manual_script_to_manifest(script, title="Test")
    assert manifest.mode == "manual"
    assert manifest.title == "Test"
    assert len(manifest.scenes) == 2
    assert manifest.scenes[0].dialogues[0].speaker == "ALI"

