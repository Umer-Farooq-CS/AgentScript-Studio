# Rubric checklist (Phase 1)

Use this checklist to ensure every rubric item is satisfied before submission.

## Agent Definition (20)

- [ ] Scriptwriter agent has clear role + reasoning loop
- [ ] Validator agent has clear role + validation checks + failure handling
- [ ] HITL checkpoint is implemented and blocks progression until approval
- [ ] Character Designer agent extracts stable identities
- [ ] Image Synthesizer agent generates character visuals via tool boundary

## Script Generation Quality (15)

- [ ] Multi-scene screenplay is coherent and structured
- [ ] Dialogues are labeled
- [ ] Visual cues are attached per scene
- [ ] Character consistency is maintained across scenes

## MCP Integration (15)

- [ ] Tools are discovered dynamically (no hardcoded APIs)
- [ ] Tool invocation follows schema-driven calls
- [ ] Missing tools are handled gracefully

## LangGraph Workflow (10)

- [ ] Workflow routes: mode select → validator/scriptwriter → HITL → character → image → memory commit
- [ ] State and transitions are correct and testable

## Human-in-the-loop (10)

- [ ] Approval gate exists
- [ ] Rejection path returns to edit/regenerate without corrupting memory

## Output Completeness (5)

- [ ] `artifacts/scene_manifest.json` produced
- [ ] `artifacts/character_db.json` produced
- [ ] `artifacts/image_assets/` contains generated character images

