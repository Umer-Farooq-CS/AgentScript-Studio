from __future__ import annotations

import json
import os

from ollama import Client

from src.memory.schemas import AgentError, CharacterDB, CharacterProfile, WriterRoomState


def character_designer_agent(state: WriterRoomState) -> WriterRoomState:
    """
    Contract:
    - Input: state.scene_manifest exists and HITL approved
    - Output: state.character_db populated with stable character identities

    Phase 02 provides a minimal deterministic implementation (no LLM yet).
    Phase 06 will expand this to richer traits/appearance/style extraction.
    """
    if state.scene_manifest is None:
        state.errors.append(
            AgentError(
                agent="character_designer",
                code="missing_scene_manifest",
                message="scene_manifest is required to extract characters.",
            )
        )
        return state

    if not state.hitl or not state.hitl.approved:
        state.errors.append(
            AgentError(
                agent="character_designer",
                code="hitl_not_approved",
                message="HITL approval is required before character extraction.",
            )
        )
        return state

    try:
        state.character_db = _extract_characters_with_ollama(state)
    except Exception as e:
        # Fallback to deterministic minimal profiles (still produces stable IDs)
        state.warnings.append(f"Character extraction via Ollama failed; using fallback. Error: {e}")

        names: dict[str, str] = {}
        for sc in state.scene_manifest.scenes:
            for nm in sc.characters:
                names[nm] = nm

        characters: list[CharacterProfile] = []
        for idx, nm in enumerate(sorted(names.keys()), start=1):
            characters.append(CharacterProfile(character_id=f"char_{idx:02d}", name=nm))

        state.character_db = CharacterDB(characters=characters)
    return state


def _extract_characters_with_ollama(state: WriterRoomState) -> CharacterDB:
    if state.scene_manifest is None:
        raise ValueError("scene_manifest missing")

    model = state.ollama_model or os.getenv("LLM_MODEL", "qwen2.5:14b-instruct")
    host = state.ollama_host or os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
    client = Client(host=host)

    # Provide names for stable mapping, but ask the model to enrich fields.
    names = sorted({nm for sc in state.scene_manifest.scenes for nm in sc.characters})
    if not names:
        return CharacterDB(characters=[])

    schema_hint = {
        "version": "1.0",
        "characters": [
            {
                "character_id": "char_01",
                "name": "NAME",
                "personality_traits": ["trait1", "trait2"],
                "appearance": "string|null",
                "reference_style": "string|null",
                "image_refs": [],
            }
        ],
    }

    manifest_text = json.dumps(state.scene_manifest.model_dump(), ensure_ascii=False)
    messages = [
        {
            "role": "user",
            "content": (
                "Extract and enrich character identities from this scene_manifest. "
                "Return STRICT JSON only (no markdown). Must match this schema shape:\n"
                f"{json.dumps(schema_hint, ensure_ascii=False)}\n\n"
                f"Known character names (must be used exactly): {names}\n\n"
                f"scene_manifest:\n{manifest_text}\n"
            ),
        }
    ]
    resp = client.chat(model=model, messages=messages, format="json")
    data = json.loads(resp.message.content)

    # Enforce stable IDs deterministically by sorted name order.
    char_items = data.get("characters", [])
    by_name = {c.get("name"): c for c in char_items if isinstance(c, dict) and c.get("name")}
    out_chars: list[CharacterProfile] = []
    for idx, nm in enumerate(names, start=1):
        raw = by_name.get(nm, {"name": nm})
        out_chars.append(
            CharacterProfile(
                character_id=f"char_{idx:02d}",
                name=nm,
                personality_traits=list(raw.get("personality_traits") or [])[:6],
                appearance=raw.get("appearance"),
                reference_style=raw.get("reference_style"),
                image_refs=[],
            )
        )
    return CharacterDB(characters=out_chars)
