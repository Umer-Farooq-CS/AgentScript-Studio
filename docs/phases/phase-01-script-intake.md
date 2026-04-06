# Phase 01 - Script intake (manual vs autonomous)

## Goal

Implement the **dual-mode script ingestion** required by the assignment:

- **Mode 1 (Manual)**: user provides a script → validate → convert to standardized JSON
- **Mode 2 (Autonomous)**: user provides a prompt → generate multi-scene script with dialogues + visual cues

## What to do

1. **Define the standardized JSON shape**
   - Use `src/models/manifest.py` as the target place for the data model (later)
   - Ensure it can represent:
     - scenes (heading, setting, time)
     - dialogues (speaker, text)
     - actions
     - visual cues (camera/style/lighting/props)
     - character references

2. **Manual script ingestion path**
   - Implement parsing/normalization entry point in `src/io/script_ingest.py`
   - Validator checks (from assignment):
     - scene headings exist
     - dialogue labels exist
     - action descriptions exist / are structured
   - Failure handling:
     - reject input
     - provide correction suggestions

3. **Autonomous generation path**
   - Scriptwriter agent entry point in `src/agents/scriptwriter.py`
   - Output must be multi-scene, coherent, and include visual cues

## Deliverable for this phase

- A single internal representation that both modes can produce: `scene_manifest` data structure

