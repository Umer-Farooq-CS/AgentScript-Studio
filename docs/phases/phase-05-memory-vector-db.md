# Phase 05 - Persistent memory (Vector DB)

## Goal

Implement the persistent memory layer required for continuity and recovery:

- Script history
- Character metadata
- Image references

## What to do

1. **Choose backend**
   - ChromaDB (persistence directory)
   - FAISS (index directory)

2. **Define memory API**
   - Target: `src/memory/vector_store.py`
   - Core operations:
     - commit memory (upsert)
     - query memory (semantic similarity search)
     - persist/load

3. **What gets stored**
   - Script segments (scene summaries + cues)
   - Character profiles (traits + appearance + stable IDs)
   - Image metadata (file paths + prompts + style tags)

4. **Integrate with MCP**
   - If `commit_memory` exists as an MCP tool, ensure your system uses MCP invocation rather than direct DB calls (to satisfy “no hardcoding”).
   - Otherwise, keep the DB calls modular so swapping to MCP is trivial.

## Deliverable for this phase

- Memory commit/query works and is integrated into the graph’s end-to-end flow.

