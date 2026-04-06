# Phase 00 - Repo setup & conventions

## Goal

Prepare the repository so implementation work can proceed safely and reproducibly.

## What to do

1. **Verify structure**
   - Confirm folders exist: `src/`, `docs/`, `artifacts/`, `tests/`, `scripts/`
   - Confirm placeholders exist: `artifacts/scene_manifest.json`, `artifacts/character_db.json`, `artifacts/image_assets/.gitkeep`

2. **Create local environment**
   - Create a Python virtual environment
   - Install dependencies (later you will fill `requirements.txt`)

3. **Configure environment**
   - Copy `.env.example` → `.env`
   - Fill in values for your selected LLM provider and MCP registry/tooling

4. **Decide “local vs via MCP” boundaries**
   - Vector DB: ChromaDB or FAISS
   - Image generation: Stable Diffusion / ComfyUI (accessed via MCP)

## Deliverable for this phase

- Repo is ready to run locally (even if it does nothing yet)
- `.env` exists locally and is not committed

