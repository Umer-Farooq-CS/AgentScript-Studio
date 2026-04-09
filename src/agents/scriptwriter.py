from __future__ import annotations

import json

from ollama import Client

from src.models.manifest import SceneManifest


def generate_manifest_from_prompt(
    prompt: str,
    *,
    model: str,
    host: str = "http://127.0.0.1:11434",
) -> SceneManifest:
    """
    Phase 01: produce a SceneManifest from a user prompt using Ollama.
    Dynamic prompting is handled by the caller; this function enforces JSON output.
    """
    client = Client(host=host)

    schema_hint = {
        "version": "1.0",
        "mode": "autonomous",
        "title": "string|null",
        "logline": "string|null",
        "scenes": [
            {
                "scene_id": "scene_01",
                "heading": "INT. LOCATION - TIME",
                "setting": "string|null",
                "time_of_day": "string|null",
                "characters": ["NAME"],
                "actions": ["string"],
                "dialogues": [{"speaker": "NAME", "text": "string"}],
                "visual_cues": {
                    "camera": "string|null",
                    "lighting": "string|null",
                    "style": "string|null",
                    "props": ["string"],
                    "notes": "string|null",
                },
            }
        ],
    }

    messages = [
        {
            "role": "user",
            "content": (
                "Generate a multi-scene screenplay as STRICT JSON only (no markdown, no extra text). "
                "Hard requirements:\n"
                "- Return at least 3 scenes.\n"
                "- EVERY scene must have at least 1 action line in 'actions'.\n"
                "- EVERY scene must have at least 1 dialogue line in 'dialogues' (speaker + text).\n"
                "- 'visual_cues' must be an object for every scene.\n"
                "It must follow this schema shape:\n"
                f"{json.dumps(schema_hint, ensure_ascii=False)}\n\n"
                f"User prompt:\n{prompt}\n"
            ),
        }
    ]

    resp = client.chat(model=model, messages=messages, format="json")
    content = resp.message.content

    data = json.loads(content)
    data["mode"] = "autonomous"
    return SceneManifest.model_validate(data)
