# Phase 06 - Characters + image synthesis

## Goal

Extract formal character identities and generate **character reference images**.

## What to do

1. **Character extraction**
   - Implement Character Designer logic in `src/agents/character_designer.py`
   - Output fields required (from assignment):
     - name
     - personality traits
     - appearance description
     - reference style
   - Ensure identities are consistent across scenes using stable IDs

2. **Image synthesis boundary**
   - Implement Image Synthesizer entry point in `src/agents/image_synthesizer.py`
   - Generate images via MCP-exposed tools (Stable Diffusion / ComfyUI)
   - Save images into `artifacts/image_assets/`

3. **Store references**
   - Add image file references into:
     - `character_db` entries
     - memory store (for continuity and reuse)

## Deliverable for this phase

- `character_db` is complete and `artifacts/image_assets/` contains character reference images.

