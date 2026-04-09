from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class VisualCue(BaseModel):
    camera: str | None = None
    lighting: str | None = None
    style: str | None = None
    props: list[str] = Field(default_factory=list)
    notes: str | None = None


class DialogueLine(BaseModel):
    speaker: str
    text: str


class Scene(BaseModel):
    scene_id: str
    heading: str
    setting: str | None = None
    time_of_day: str | None = None
    characters: list[str] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=list)
    dialogues: list[DialogueLine] = Field(default_factory=list)
    visual_cues: VisualCue = Field(default_factory=VisualCue)


class SceneManifest(BaseModel):
    version: str = "1.0"
    mode: Literal["manual", "autonomous"]
    title: str | None = None
    logline: str | None = None
    scenes: list[Scene]
