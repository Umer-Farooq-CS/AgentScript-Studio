# Architecture (Phase 1) - The Writer’s Room

## Objective

Transform **raw human intent** into a **structured, machine-interpretable narrative representation**:

- `artifacts/scene_manifest.json` (structured screenplay with visual cues)
- `artifacts/character_db.json` (persistent character identity store)
- `artifacts/image_assets/` (character reference images)

## Agent model (Supervisor-Worker)

- **Supervisor**: orchestration/router implemented via LangGraph workflow
- **Workers**:
  - Scriptwriter
  - Script Validator (for manual scripts)
  - Human-in-the-loop (checkpoint)
  - Character Designer
  - Image Synthesizer

## Constraints

- **No hardcoded tools**: all tool capabilities must be discovered at runtime via MCP.
- **Shared persistent memory**: vector DB (ChromaDB/FAISS) stores script history, character metadata, and image references.

## High-level flow

```mermaid
flowchart TD
  userInput[UserInput] --> modeSelect[ModeSelectorNode]

  modeSelect -->|ManualScript| validate[ValidatorNode]
  validate -->|Valid| hitl[HITLNode]
  validate -->|Invalid| userFix[UserFixesScript]

  modeSelect -->|PromptToScript| write[ScriptwriterNode]
  write --> hitl

  hitl -->|Approved| character[CharacterNode]
  character --> image[ImageNode]
  image --> memCommit[MemoryCommitNode]
  memCommit --> outputs[WriteArtifacts]
```

## Output contracts (targets)

- `scene_manifest.json`: scenes, dialogues, actions, visual cues, character references
- `character_db.json`: character profiles (traits, appearance, style) + stable IDs

