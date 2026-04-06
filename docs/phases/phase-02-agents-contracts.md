# Phase 02 - Agent definitions & shared state contracts

## Goal

Define clear agent responsibilities and the shared state contract that flows through LangGraph.

## What to do

1. **Write agent contracts (inputs/outputs)**
   - Scriptwriter (`src/agents/scriptwriter.py`)
     - Input: prompt + optional constraints
     - Output: structured scenes + visual cues
   - Validator (`src/agents/validator.py`)
     - Input: raw manual script
     - Output: validated + normalized internal format OR rejection + reasons
   - HITL (`src/agents/hitl.py`)
     - Input: candidate script/manifest
     - Output: approved/denied + notes
   - Character Designer (`src/agents/character_designer.py`)
     - Input: scene manifest
     - Output: character_db entries + updated manifest references
   - Image Synthesizer (`src/agents/image_synthesizer.py`)
     - Input: character_db entries + style hints
     - Output: images + references stored in artifacts and memory

2. **Define shared state schema**
   - Put shared types in `src/memory/schemas.py` (or `src/models/manifest.py`)
   - Include:
     - mode (manual/autonomous)
     - raw_input / prompt
     - scene_manifest (in-memory object)
     - character_db (in-memory object)
     - tool_registry snapshot (from MCP discovery)
     - errors / warnings

3. **Define “done” for each node**
   - Each agent should have a deterministic output contract so routing is stable.

## Deliverable for this phase

- Documented agent contracts and a draft shared-state schema.

