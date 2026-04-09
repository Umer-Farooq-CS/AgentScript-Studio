from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path
from typing import Any, Callable

import chromadb
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.memory.schemas import ToolSpec


load_dotenv(override=False)

app = FastAPI(title="Local MCP Registry", version="0.1.0")


class InvokeResponse(BaseModel):
    ok: bool
    result: dict[str, Any] | None = None
    error: dict[str, Any] | None = None


def _chroma_client() -> chromadb.PersistentClient:
    persist_dir = os.getenv("CHROMA_PERSIST_DIR", "./.local/chroma")
    return chromadb.PersistentClient(path=persist_dir)


def _memory_collection():
    client = _chroma_client()
    # One collection for Phase 1. You can split later by type.
    return client.get_or_create_collection(name="writer_room_memory")


def _tool_commit_memory(payload: dict[str, Any]) -> dict[str, Any]:
    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty string")
    metadata = payload.get("metadata") if isinstance(payload.get("metadata"), dict) else {}
    doc_id = payload.get("id") or f"mem_{uuid.uuid4().hex[:12]}"

    col = _memory_collection()
    col.add(ids=[doc_id], documents=[text], metadatas=[metadata])
    return {"id": doc_id}


def _tool_query_memory(payload: dict[str, Any]) -> dict[str, Any]:
    query = payload.get("query")
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a non-empty string")
    top_k = payload.get("top_k", 5)
    if not isinstance(top_k, int) or top_k <= 0 or top_k > 50:
        raise ValueError("top_k must be an int between 1 and 50")

    col = _memory_collection()
    res = col.query(query_texts=[query], n_results=top_k)

    ids = (res.get("ids") or [[]])[0]
    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    dists = (res.get("distances") or [[]])[0]

    results = []
    for i in range(len(ids)):
        results.append(
            {
                "id": ids[i],
                "text": docs[i],
                "metadata": metas[i],
                "distance": dists[i] if i < len(dists) else None,
            }
        )
    return {"results": results}


def _tool_generate_character_image(payload: dict[str, Any]) -> dict[str, Any]:
    """
    Minimal ComfyUI bridge placeholder.
    For Phase 03, we expose the tool via discovery; real workflow wiring is Phase 06.
    """
    comfy_url = os.getenv("COMFYUI_URL")
    if not comfy_url:
        raise RuntimeError("COMFYUI_URL is not set")

    prompt = payload.get("prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt must be a non-empty string")

    workflow = _load_workflow(payload)
    workflow = _inject_prompt(workflow, prompt)

    artifacts_dir = payload.get("artifacts_dir") or os.getenv("ARTIFACTS_DIR", "./artifacts")
    out_dir = Path(artifacts_dir) / "image_assets"
    out_dir.mkdir(parents=True, exist_ok=True)

    prompt_id = _submit_comfyui_prompt(comfy_url, workflow)
    outputs = _wait_for_comfyui_outputs(comfy_url, prompt_id, timeout_s=float(payload.get("timeout_s", 120)))
    images_meta = _extract_images_meta(outputs)
    saved = _download_and_save_images(
        comfy_url,
        images_meta,
        out_dir=out_dir,
        artifacts_dir=Path(artifacts_dir),
        character_id=str(payload.get("character_id", "char")),
    )

    return {"images": saved, "prompt_id": prompt_id}


def _load_workflow(payload: dict[str, Any]) -> dict[str, Any]:
    workflow = payload.get("workflow_json")
    if workflow is None:
        wf_path = os.getenv("COMFYUI_WORKFLOW_PATH")
        if wf_path:
            workflow = json.loads(Path(wf_path).read_text(encoding="utf-8"))
    if not isinstance(workflow, dict):
        raise RuntimeError(
            "No ComfyUI workflow provided. Set COMFYUI_WORKFLOW_PATH or pass workflow_json in the MCP payload."
        )
    return workflow


def _inject_prompt(workflow: dict[str, Any], prompt: str) -> dict[str, Any]:
    workflow_str = json.dumps(workflow)
    workflow_str = workflow_str.replace("{{prompt}}", prompt)
    return json.loads(workflow_str)


def _submit_comfyui_prompt(comfy_url: str, workflow: dict[str, Any]) -> str:
    prompt_url = comfy_url.rstrip("/") + "/prompt"
    try:
        r = requests.post(prompt_url, json={"prompt": workflow}, timeout=30)
        r.raise_for_status()
        prompt_id = r.json().get("prompt_id")
        if not prompt_id:
            raise RuntimeError("ComfyUI did not return prompt_id")
        return str(prompt_id)
    except requests.RequestException as e:
        raise RuntimeError(f"Failed to submit workflow to ComfyUI at {prompt_url}") from e


def _wait_for_comfyui_outputs(comfy_url: str, prompt_id: str, *, timeout_s: float) -> dict[str, Any]:
    history_url = comfy_url.rstrip("/") + f"/history/{prompt_id}"
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            hr = requests.get(history_url, timeout=10)
            if hr.status_code == 200:
                history = hr.json()
                if isinstance(history, dict) and isinstance(history.get(prompt_id), dict):
                    entry = history[prompt_id]
                    outputs = entry.get("outputs", {})
                    if isinstance(outputs, dict) and outputs:
                        return outputs
        except requests.RequestException:
            pass
        time.sleep(1.0)
    raise RuntimeError("Timed out waiting for ComfyUI history")


def _extract_images_meta(outputs: dict[str, Any]) -> list[dict[str, Any]]:
    images_meta: list[dict[str, Any]] = []
    for node_out in outputs.values():
        if not isinstance(node_out, dict):
            continue
        imgs = node_out.get("images")
        if isinstance(imgs, list):
            for im in imgs:
                if isinstance(im, dict) and "filename" in im:
                    images_meta.append(im)
    if not images_meta:
        raise RuntimeError("No images found in ComfyUI history output")
    return images_meta


def _download_and_save_images(
    comfy_url: str,
    images_meta: list[dict[str, Any]],
    *,
    out_dir: Path,
    artifacts_dir: Path,
    character_id: str,
) -> list[str]:
    saved: list[str] = []
    for im in images_meta:
        filename = im.get("filename")
        subfolder = im.get("subfolder", "")
        img_type = im.get("type", "output")
        view_url = comfy_url.rstrip("/") + f"/view?filename={filename}&subfolder={subfolder}&type={img_type}"
        try:
            vr = requests.get(view_url, timeout=30)
            vr.raise_for_status()
        except requests.RequestException as e:
            raise RuntimeError(f"Failed to download image from ComfyUI view endpoint: {view_url}") from e

        local_name = f"{character_id}_{filename}"
        local_path = out_dir / local_name
        local_path.write_bytes(vr.content)
        saved.append(local_path.relative_to(artifacts_dir).as_posix())
    return saved


def _build_tools() -> dict[str, tuple[ToolSpec, Callable[[dict[str, Any]], dict[str, Any]]]]:
    tools: dict[str, tuple[ToolSpec, Callable[[dict[str, Any]], dict[str, Any]]]] = {}

    tools["commit_memory"] = (
        ToolSpec(
            name="commit_memory",
            description="Store text + metadata into persistent memory (Chroma).",
            input_schema={"required": ["text"]},
        ),
        _tool_commit_memory,
    )

    tools["query_memory"] = (
        ToolSpec(
            name="query_memory",
            description="Semantic query over persistent memory (Chroma).",
            input_schema={"required": ["query"]},
        ),
        _tool_query_memory,
    )

    tools["generate_character_image"] = (
        ToolSpec(
            name="generate_character_image",
            description="Generate or request a character image via ComfyUI (Phase 06 wiring).",
            input_schema={"required": ["prompt"]},
        ),
        _tool_generate_character_image,
    )

    return tools


@app.get("/tools")
def list_tools() -> dict[str, Any]:
    tools = _build_tools()
    return {"tools": [spec.model_dump() for spec, _ in tools.values()]}


@app.post(
    "/tools/{tool_name}/invoke",
    responses={404: {"description": "Unknown tool"}},
)
def invoke(tool_name: str, payload: dict[str, Any]) -> InvokeResponse:
    tools = _build_tools()
    if tool_name not in tools:
        raise HTTPException(status_code=404, detail=f"Unknown tool: {tool_name}")

    spec, fn = tools[tool_name]

    # Minimal schema-driven required-field check (mirrors client behavior)
    required = (spec.input_schema or {}).get("required", [])
    if isinstance(required, list):
        missing = [k for k in required if k not in payload]
        if missing:
            return InvokeResponse(ok=False, error={"code": "missing_required_fields", "missing": missing})

    try:
        result = fn(payload)
        return InvokeResponse(ok=True, result=result)
    except Exception as e:
        return InvokeResponse(ok=False, error={"code": "tool_error", "message": str(e)})

