# Setup - Project Montage (Phase 1)

## Prerequisites

- Python 3.10+
- pip

## Local environment

1. Create and activate a virtual environment
2. Install dependencies from `requirements.txt`

## Configuration

- Copy `.env.example` to `.env` and fill required values.
- Do not commit `.env` to git.

## Run (local)

- Start dependencies:
  - **Ollama** running at `OLLAMA_HOST` (default `http://127.0.0.1:11434`)
  - **ComfyUI** running locally (ComfyUI Desktop or server) at `COMFYUI_URL`
  - **Local MCP registry** (tool discovery + invocation bridge):

    ```powershell
    .\scripts\run_local.ps1 -Port 3333
    ```

- Run the pipeline:

  ```powershell
  # Autonomous prompt → manifest → characters → images → memory → outputs
  python -m src.main run --prompt "Write a 3-scene script with 2 characters..." --approve
  ```

- Outputs are written to:
  - `artifacts/scene_manifest.json`
  - `artifacts/character_db.json`
  - `artifacts/image_assets/` (images are generated locally and not committed to git by default)

