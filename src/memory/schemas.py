from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from src.models.manifest import SceneManifest


class ToolSpec(BaseModel):
    """
    Minimal representation of an MCP-discovered tool for Phase 02.
    Phase 03 will replace/extend this with real discovery + schema validation.
    """

    name: str
    description: str | None = None
    input_schema: dict[str, Any] | None = None


class AgentError(BaseModel):
    agent: str
    code: str
    message: str
    details: dict[str, Any] | None = None


class HITLDecision(BaseModel):
    approved: bool
    notes: str | None = None


class CharacterProfile(BaseModel):
    character_id: str
    name: str
    personality_traits: list[str] = Field(default_factory=list)
    appearance: str | None = None
    reference_style: str | None = None
    image_refs: list[str] = Field(default_factory=list)


class CharacterDB(BaseModel):
    version: str = "1.0"
    characters: list[CharacterProfile] = Field(default_factory=list)


class WriterRoomState(BaseModel):
    """
    Shared state contract that flows through the LangGraph workflow.
    Phase 02 focuses on the contract, not full orchestration.
    """

    mode: Literal["manual", "autonomous"]

    # Runtime config
    artifacts_dir: str = "./artifacts"
    mcp_registry_url: str | None = None
    ollama_model: str | None = None
    ollama_host: str | None = None

    # Raw inputs
    raw_script: str | None = None
    prompt: str | None = None

    # Core artifacts in memory
    scene_manifest: SceneManifest | None = None
    character_db: CharacterDB | None = None

    # MCP-discovered tools snapshot (Phase 03 will fill this dynamically)
    tools: list[ToolSpec] = Field(default_factory=list)

    # HITL
    hitl: HITLDecision | None = None

    # Diagnostics
    errors: list[AgentError] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
