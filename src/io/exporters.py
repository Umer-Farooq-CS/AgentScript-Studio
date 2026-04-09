from __future__ import annotations

import json
from pathlib import Path

from src.memory.schemas import CharacterDB
from src.models.manifest import SceneManifest

DEFAULT_ARTIFACTS_DIR = "./artifacts"
SCENE_MANIFEST_FILENAME = "scene_manifest.json"
CHARACTER_DB_FILENAME = "character_db.json"
IMAGE_ASSETS_DIRNAME = "image_assets"


def write_scene_manifest(manifest: SceneManifest, *, artifacts_dir: str = DEFAULT_ARTIFACTS_DIR) -> Path:
    out_dir = Path(artifacts_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / SCENE_MANIFEST_FILENAME
    path.write_text(json.dumps(manifest.model_dump(), indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def write_character_db(character_db: CharacterDB, *, artifacts_dir: str = DEFAULT_ARTIFACTS_DIR) -> Path:
    out_dir = Path(artifacts_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / CHARACTER_DB_FILENAME
    path.write_text(json.dumps(character_db.model_dump(), indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def write_character_db_placeholder(*, artifacts_dir: str = DEFAULT_ARTIFACTS_DIR) -> Path:
    out_dir = Path(artifacts_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / CHARACTER_DB_FILENAME
    if not path.exists() or not path.read_text(encoding="utf-8").strip():
        path.write_text(json.dumps({"version": "1.0", "characters": []}, indent=2), encoding="utf-8")
    return path


def validate_artifacts(artifacts_dir: str = DEFAULT_ARTIFACTS_DIR) -> list[str]:
    issues: list[str] = []
    out_dir = Path(artifacts_dir)

    scene_path = out_dir / SCENE_MANIFEST_FILENAME
    char_path = out_dir / CHARACTER_DB_FILENAME
    images_dir = out_dir / IMAGE_ASSETS_DIRNAME

    if not scene_path.exists():
        issues.append("Missing artifacts/scene_manifest.json")
        return issues

    try:
        scene_data = json.loads(scene_path.read_text(encoding="utf-8"))
    except Exception:
        issues.append("scene_manifest.json is not valid JSON")
        return issues

    scenes = scene_data.get("scenes")
    issues.extend(_validate_scenes(scenes))

    if not char_path.exists():
        issues.append("Missing artifacts/character_db.json")
    else:
        issues.extend(_validate_character_db(char_path))

    if not images_dir.exists():
        issues.append("Missing artifacts/image_assets/ directory")
    else:
        issues.extend(_validate_images_dir(images_dir))

    return issues


def _validate_scenes(scenes: object) -> list[str]:
    issues: list[str] = []
    if not isinstance(scenes, list) or len(scenes) == 0:
        return ["scene_manifest.json must contain a non-empty 'scenes' list"]

    for idx, sc in enumerate(scenes, start=1):
        if not isinstance(sc, dict):
            issues.append(f"scene[{idx}] must be an object")
            continue
        if not sc.get("heading"):
            issues.append(f"scene[{idx}] missing heading")
        dialogues = sc.get("dialogues", [])
        actions = sc.get("actions", [])
        if not dialogues:
            issues.append(f"scene[{idx}] should include at least 1 dialogue line")
        if not actions:
            issues.append(f"scene[{idx}] should include at least 1 action line")
        cues = sc.get("visual_cues")
        if not isinstance(cues, dict):
            issues.append(f"scene[{idx}] missing visual_cues object")
    return issues


def _validate_character_db(char_path: Path) -> list[str]:
    issues: list[str] = []
    try:
        char_data = json.loads(char_path.read_text(encoding="utf-8"))
    except Exception:
        return ["character_db.json is not valid JSON"]

    if not isinstance(char_data.get("characters", []), list):
        issues.append("character_db.json must contain a 'characters' list")
    return issues


def _validate_images_dir(images_dir: Path) -> list[str]:
    # We don't require actual images until Phase 06 is complete, but we can flag emptiness.
    has_any = any(p.is_file() and p.name != ".gitkeep" for p in images_dir.iterdir())
    if not has_any:
        return ["artifacts/image_assets/ has no images yet"]
    return []
