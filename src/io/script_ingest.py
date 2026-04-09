from __future__ import annotations

import re
from dataclasses import dataclass

from src.models.manifest import DialogueLine, Scene, SceneManifest, VisualCue


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    message: str
    suggestion: str | None = None


_SCENE_HEADING_RE = re.compile(r"^(SCENE\s*\d+|INT\.|EXT\.|INT\/EXT\.|I\/E\.)", re.IGNORECASE)
_DIALOGUE_RE = re.compile(r"^([A-Z][A-Z0-9 _-]{1,40})\s*:\s*(.+)$")
_CUE_RE = re.compile(r"^\[(VISUAL|CUE)\s*:\s*(.+)\]\s*$", re.IGNORECASE)


def validate_manual_script(text: str) -> list[ValidationIssue]:
    scenes = _extract_scene_headings(text)
    has_dialogue = bool(_find_dialogue_lines(text))
    has_action = bool(_find_action_lines(text))

    issues: list[ValidationIssue] = []
    if scenes == 0:
        issues.append(
            ValidationIssue(
                code="missing_scene_headings",
                message="No scene headings found.",
                suggestion="Add headings like 'INT. LOCATION - TIME' or 'SCENE 1: ...' to separate scenes.",
            )
        )
    if not has_dialogue:
        issues.append(
            ValidationIssue(
                code="missing_dialogue_labels",
                message="No dialogue labels found.",
                suggestion="Format dialogue as 'CHARACTER: line of dialogue'. Use ALL CAPS character names.",
            )
        )
    if not has_action:
        issues.append(
            ValidationIssue(
                code="missing_action_descriptions",
                message="No action/description lines found.",
                suggestion="Add action lines describing what happens between dialogue lines.",
            )
        )
    return issues


def parse_manual_script_to_manifest(text: str, *, title: str | None = None) -> SceneManifest:
    issues = validate_manual_script(text)
    if issues:
        raise ValueError("Manual script validation failed: " + "; ".join(i.code for i in issues))

    lines = [ln.rstrip() for ln in text.splitlines()]
    scenes: list[Scene] = []

    current: Scene | None = None
    last_speaker: str | None = None

    def push_scene() -> None:
        nonlocal current
        if current is not None:
            scenes.append(current)
        current = None

    for raw in lines:
        ln = raw.strip()
        if not ln:
            continue

        if _is_scene_heading(ln):
            push_scene()
            scene_id = f"scene_{len(scenes)+1:02d}"
            current = Scene(scene_id=scene_id, heading=ln, visual_cues=VisualCue())
            last_speaker = None
            continue

        if current is None:
            # Allow some preface; first real scene heading starts the manifest.
            continue

        cue_match = _CUE_RE.match(ln)
        if cue_match:
            cue_text = cue_match.group(2).strip()
            # Put raw cue text in notes for now (Phase 01).
            current.visual_cues.notes = (current.visual_cues.notes + "\n" if current.visual_cues.notes else "") + cue_text
            continue

        dmatch = _DIALOGUE_RE.match(ln)
        if dmatch:
            speaker = dmatch.group(1).strip()
            text_part = dmatch.group(2).strip()
            current.dialogues.append(DialogueLine(speaker=speaker, text=text_part))
            if speaker not in current.characters:
                current.characters.append(speaker)
            last_speaker = speaker
            continue

        # Heuristic: lines in parentheses after a dialogue are action beats
        if ln.startswith("(") and ln.endswith(")") and last_speaker is not None:
            current.actions.append(ln.strip("()").strip())
            continue

        # Default: treat as action/description
        current.actions.append(ln)

    push_scene()
    if not scenes:
        raise ValueError("No scenes could be parsed from manual script.")

    return SceneManifest(mode="manual", title=title, scenes=scenes)


def _is_scene_heading(line: str) -> bool:
    return bool(_SCENE_HEADING_RE.match(line))


def _extract_scene_headings(text: str) -> int:
    count = 0
    for ln in text.splitlines():
        if _is_scene_heading(ln.strip()):
            count += 1
    return count


def _find_dialogue_lines(text: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for ln in text.splitlines():
        m = _DIALOGUE_RE.match(ln.strip())
        if m:
            out.append((m.group(1).strip(), m.group(2).strip()))
    return out


def _find_action_lines(text: str) -> list[str]:
    actions: list[str] = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            continue
        if _is_scene_heading(s):
            continue
        if _DIALOGUE_RE.match(s):
            continue
        if _CUE_RE.match(s):
            continue
        actions.append(s)
    return actions
