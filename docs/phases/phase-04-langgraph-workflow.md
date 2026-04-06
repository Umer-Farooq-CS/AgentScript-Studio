# Phase 04 - LangGraph workflow orchestration

## Goal

Implement the LangGraph `StateGraph` that orchestrates the supervisor-worker flow.

## What to do

1. **Create nodes**
   - Implement orchestration in `src/workflows/writer_room_graph.py`
   - Nodes required (from assignment):
     - Mode selector
     - Validator
     - Scriptwriter
     - HITL checkpoint
     - Character designer
     - Image synthesizer
     - Memory commit

2. **Routing logic**
   - Mode selector routes to:
     - Validator if manual script was provided
     - Scriptwriter if prompt was provided
   - After Validator/Scriptwriter, always route to HITL
   - Only if approved, route to Character → Image → Memory commit → Output write

3. **Failure paths**
   - Validator failure: return structured reasons + suggestions
   - HITL reject: route back to scriptwriter (autonomous) or ask user to revise (manual)

## Deliverable for this phase

- A runnable graph that moves state through all nodes (even if node internals are still stubbed).

