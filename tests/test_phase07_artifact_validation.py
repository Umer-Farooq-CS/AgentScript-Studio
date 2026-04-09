from __future__ import annotations

import json
from pathlib import Path

from src.io.exporters import validate_artifacts


def test_validate_artifacts_detects_missing_files(tmp_path: Path):
    issues = validate_artifacts(str(tmp_path))
    assert "Missing artifacts/scene_manifest.json" in issues


def test_validate_artifacts_happy_path(tmp_path: Path):
    (tmp_path / "image_assets").mkdir(parents=True, exist_ok=True)
    (tmp_path / "image_assets" / "x.png").write_bytes(b"not-a-real-png")

    (tmp_path / "scene_manifest.json").write_text(
        json.dumps(
            {
                "version": "1.0",
                "mode": "manual",
                "title": "T",
                "logline": None,
                "scenes": [
                    {
                        "scene_id": "scene_01",
                        "heading": "INT. ROOM - DAY",
                        "setting": None,
                        "time_of_day": None,
                        "characters": ["A"],
                        "actions": ["Does something."],
                        "dialogues": [{"speaker": "A", "text": "Hi"}],
                        "visual_cues": {"camera": None, "lighting": None, "style": None, "props": [], "notes": None},
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "character_db.json").write_text(json.dumps({"version": "1.0", "characters": []}), encoding="utf-8")

    issues = validate_artifacts(str(tmp_path))
    assert issues == []

