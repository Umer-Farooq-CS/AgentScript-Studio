# Phase 07 - Outputs, validation, and submission readiness

## Goal

Produce all deliverables and verify rubric compliance.

## What to do

1. **Write artifacts**
   - Ensure the pipeline writes:
     - `artifacts/scene_manifest.json`
     - `artifacts/character_db.json`
     - `artifacts/image_assets/*` images

2. **Validate output completeness**
   - Scene manifest:
     - multiple scenes
     - dialogues + action descriptions
     - visual cues per scene
   - Character DB:
     - stable identity for each character
     - consistent references across scenes
     - image references present

3. **Edge cases**
   - Manual script invalid → rejection with suggestions
   - HITL rejection → safe rerun/regeneration without corrupting memory
   - MCP tools missing → user-facing error explaining what’s required

4. **Rubric pass**
   - Use `docs/rubric-checklist.md` and ensure every box can be checked.

## Deliverable for this phase

- A demo run that produces all artifacts and satisfies the rubric.

