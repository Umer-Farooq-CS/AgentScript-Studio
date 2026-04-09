# Project Montage - The Writer’s Room (Phase 1)

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://python.org)
[![LangGraph](https://img.shields.io/badge/LangGraph-Stateful%20Workflows-6A5ACD.svg)](https://langchain-ai.github.io/langgraph/)
[![MCP](https://img.shields.io/badge/MCP-Tool%20Discovery-orange.svg)](https://modelcontextprotocol.io/)
[![VectorDB](https://img.shields.io/badge/VectorDB-Chroma%20%7C%20FAISS-2E8B57.svg)](https://www.trychroma.com/)
[![License](https://img.shields.io/badge/License-Academic%20Use-red.svg)](LICENSE)

**A multi-agent story + character image generation layer that transforms raw human intent into structured multi-scene scripts with visual cues, using LangGraph orchestration, MCP tool discovery (no hardcoding), and persistent memory.**

</div>

---

## Overview

**The Writer’s Room** is Phase 1 of **PROJECT MONTAGE** for CS-4015 Agentic AI. It converts either:

- a **manual script** (validated and normalized), or
- a **prompt** (autonomously expanded),

into a standardized narrative representation and persistent character identity store, enabling downstream multimodal synthesis.

### Key Features

- **Dual-mode script intake** - Manual script validation or prompt-to-screenplay generation
- **Supervisor-worker multi-agent system** - Scriptwriter, Validator, HITL, Character Designer, Image Synthesizer
- **MCP tool discovery constraint** - Tools discovered dynamically at runtime (no hardcoded APIs)
- **Persistent memory layer** - Stores script history, character metadata, and image references (ChromaDB/FAISS)
- **Phase-1 deliverables** - `scene_manifest.json`, `character_db.json`, and `image_assets/`

### System Architecture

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

## Technology Stack

### Core Technologies

- **Python 3.10+** - Primary development language
- **LangGraph** - Stateful workflow orchestration (Supervisor/Router + workers)
- **MCP** - Runtime tool discovery + schema-driven invocation (no hardcoding)
- **ChromaDB / FAISS** - Persistent vector memory backend (selection TBD)
- **Stable Diffusion / ComfyUI (via MCP)** - Character reference image synthesis (boundary)

## Repository Structure

```
.
├── src/                              # Core implementation (empty placeholders for now)
│   ├── main.py
│   ├── workflows/                    # LangGraph StateGraph orchestration
│   ├── agents/                       # Scriptwriter, Validator, HITL, Character, Image
│   ├── mcp/                          # Tool registry discovery + invocation
│   ├── memory/                       # Vector DB interface + state schemas
│   ├── io/                           # Script ingestion + artifact exporters
│   └── models/                       # Manifest / data model definitions
│
├── artifacts/                        # Phase-1 deliverables (tracked skeleton)
│   ├── scene_manifest.json
│   ├── character_db.json
│   └── image_assets/
│       └── .gitkeep
│
├── docs/                             # Documentation (phase-by-phase)
│   ├── README.md
│   ├── architecture.md
│   ├── setup.md
│   ├── rubric-checklist.md
│   └── phases/
│       ├── phase-00-repo-setup.md
│       ├── phase-01-script-intake.md
│       ├── phase-02-agents-contracts.md
│       ├── phase-03-mcp-tool-discovery.md
│       ├── phase-04-langgraph-workflow.md
│       ├── phase-05-memory-vector-db.md
│       ├── phase-06-character-images.md
│       └── phase-07-outputs-validation.md
│
├── scripts/                          # Helper scripts (placeholders)
├── tests/                            # Test scaffolding
├── .env.example                      # Environment template (copy to .env)
├── .gitignore                        # Git hygiene
├── requirements.txt                  # Python dependencies (to fill later)
├── LICENSE                           # Academic use
└── README.md                         # This file
```

## Quick Start

### Prerequisites

- **Python 3.10+**
- **pip**
- **Ollama** installed + running (local LLM)
- **ComfyUI** installed + running (local image generation)

### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd <repo-folder>
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment:**
   - Copy `.env.example` → `.env`
   - Fill required values (LLM + MCP + memory + ComfyUI settings)

### Start local services

1. **Start Ollama**

   - Ensure Ollama is running at `OLLAMA_HOST` (default `http://127.0.0.1:11434`)
   - Ensure the model in `LLM_MODEL` exists (example):

     ```bash
     ollama pull qwen2.5:14b-instruct
     ```

2. **Start ComfyUI**

   - If you use **ComfyUI Desktop**, set:
     - **Host**: `127.0.0.1`
     - **Port**: `8000` (or update `COMFYUI_URL`)
   - Export a workflow JSON and set `COMFYUI_WORKFLOW_PATH`.
     - The text prompt field should contain the literal placeholder `{{prompt}}`
     - A sample workflow is included at `comfy/workflows/character_portrait.json`

3. **Start the local MCP registry**

   This project calls tools via a local MCP registry boundary (tool discovery + schema-driven invocation).

   ```powershell
   .\scripts\run_local.ps1 -Port 3333
   ```

## Deliverables (Phase 1)

1. **`artifacts/scene_manifest.json`** - Structured multi-scene screenplay with visual cues
2. **`artifacts/character_db.json`** - Persistent character identity store
3. **`artifacts/image_assets/`** - AI-generated character visuals
4. **LangGraph workflow** + **MCP tool integration** + **persistent memory layer**

> Note: by default, `artifacts/image_assets/*.png` is gitignored. For submission/demo, generate images locally and include them in your submission zip.

## Restrictions

- Tools must be discovered dynamically via **MCP** (**no hardcoded APIs**)
- The system must use a **stateful memory layer** (ChromaDB/FAISS) for continuity

## Documentation

- **[Documentation Index](docs/README.md)** - Documentation hub
- **[Architecture](docs/architecture.md)** - System design + data flow
- **[Setup](docs/setup.md)** - Local setup instructions
- **[Phases](docs/phases/phase-00-repo-setup.md)** - Step-by-step implementation guide
- **[Rubric checklist](docs/rubric-checklist.md)** - Rubric-aligned checklist

## Run

### Full workflow (recommended)

```powershell
# Manual script → validate → HITL → characters → images → memory → outputs
python -m src.main run --script-path ".\scripts\sample_manual_script_1.txt" --approve

# Prompt → script → HITL → characters → images → memory → outputs
python -m src.main run --prompt "Write a 3-scene script with 2 characters..." --approve
```

During a run you will see step-by-step progress lines like:
`[writer-room] step=scriptwriter ...`, `[writer-room] step=image ...` with timings.

## Author

| Field | Detail |
|-------|--------|
| **Name** | Umer Farooq |
| **Roll Number** | 22I-0891 |
| **Section** | CS-9C |
| **Email** | i220891@nu.edu.pk |
| **Course** | CS-4015 Agentic AI |
| **University** | National University of Computer & Emerging Sciences (FAST-NUCES) |
| **Project** | Course Project — Project Montage (Phase 1) |

## Academic Integrity

This is an individual assignment. All code and documentation are original work by Umer Farooq (22I-0891). Plagiarism or code sharing will result in disciplinary action as per university policy.

---

<div align="center">

**Project Montage - Phase 1 (The Writer’s Room)** | CS-4015 Agentic AI | FAST-NUCES

Umer Farooq (22I-0891) | i220891@nu.edu.pk

</div>
