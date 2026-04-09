from __future__ import annotations

import json
import os
from pathlib import Path

import streamlit as st
from streamlit.runtime.scriptrunner_utils.script_run_context import get_script_run_ctx

from src.io.exporters import validate_artifacts
from src.memory.schemas import HITLDecision, WriterRoomState
from src.workflows.writer_room_graph import build_writer_room_graph, invoke_writer_room


def _env(key: str, default: str | None = None) -> str | None:
    return os.getenv(key, default)


def _get_artifacts_dir() -> str:
    return _env("ARTIFACTS_DIR", "./artifacts") or "./artifacts"


def _init_state() -> None:
    if "graph" not in st.session_state:
        st.session_state.graph = build_writer_room_graph()
    if "writer_state" not in st.session_state:
        st.session_state.writer_state = None


def run_app() -> None:
    st.set_page_config(page_title="Project Montage - Writer's Room", layout="wide")
    _init_state()

    st.title("THE WRITER’S ROOM — Project Montage (Phase 1)")

    colA, colB, colC = st.columns(3)
    with colA:
        st.caption("LLM (Ollama)")
        st.text_input("OLLAMA_HOST", value=_env("OLLAMA_HOST", "http://127.0.0.1:11434"), key="ollama_host")
        st.text_input("LLM_MODEL", value=_env("LLM_MODEL", "qwen2.5:14b-instruct"), key="ollama_model")
    with colB:
        st.caption("MCP Registry")
        st.text_input("MCP_REGISTRY_URL", value=_env("MCP_REGISTRY_URL", "http://127.0.0.1:3333"), key="mcp_registry_url")
    with colC:
        st.caption("Artifacts")
        st.text_input("ARTIFACTS_DIR", value=_get_artifacts_dir(), key="artifacts_dir")

    tab_manual, tab_auto, tab_hitl, tab_run, tab_outputs = st.tabs(
        ["Manual Script", "Autonomous Prompt", "HITL", "Run Pipeline", "Outputs"]
    )

    with tab_manual:
        st.subheader("Manual script intake")
        upload = st.file_uploader("Upload a .txt script", type=["txt"])
        if upload is not None:
            txt = upload.read().decode("utf-8", errors="replace")
            st.text_area("Script preview", value=txt, height=250)
            if st.button("Use this script", type="primary"):
                st.session_state.writer_state = WriterRoomState(
                    mode="manual",
                    raw_script=txt,
                    artifacts_dir=st.session_state.artifacts_dir,
                    mcp_registry_url=st.session_state.mcp_registry_url,
                    ollama_model=st.session_state.ollama_model,
                    ollama_host=st.session_state.ollama_host,
                )
                st.success("Loaded manual script into session.")

    with tab_auto:
        st.subheader("Autonomous prompt intake (Ollama)")
        prompt = st.text_area("Prompt", height=180, placeholder="Describe the story you want...")
        if st.button("Use this prompt", type="primary"):
            st.session_state.writer_state = WriterRoomState(
                mode="autonomous",
                prompt=prompt,
                artifacts_dir=st.session_state.artifacts_dir,
                mcp_registry_url=st.session_state.mcp_registry_url,
                ollama_model=st.session_state.ollama_model,
                ollama_host=st.session_state.ollama_host,
            )
            st.success("Loaded prompt into session.")

    with tab_hitl:
        st.subheader("Human-in-the-loop approval")
        if st.session_state.writer_state is None or st.session_state.writer_state.scene_manifest is None:
            st.info("Generate or ingest a script first (Manual/Autonomous), then preview it in Run Pipeline.")
        else:
            st.json(st.session_state.writer_state.scene_manifest.model_dump())
            approved = st.radio("Decision", ["Reject", "Approve"], horizontal=True)
            notes = st.text_input("Notes (optional)")
            if st.button("Save HITL decision", type="primary"):
                st.session_state.writer_state.hitl = HITLDecision(approved=(approved == "Approve"), notes=notes or None)
                st.success("HITL decision saved.")

    with tab_run:
        st.subheader("Run the workflow")
        if st.session_state.writer_state is None:
            st.warning("Load a manual script or a prompt first.")
        else:
            if st.button("Run LangGraph", type="primary"):
                st.session_state.writer_state = invoke_writer_room(st.session_state.graph, st.session_state.writer_state)
                st.success("Workflow completed.")

            st.markdown("#### Current state")
            st.write(st.session_state.writer_state)
            if st.session_state.writer_state.scene_manifest is not None:
                st.markdown("#### Scene manifest preview")
                st.json(st.session_state.writer_state.scene_manifest.model_dump())

    with tab_outputs:
        st.subheader("Artifacts")
        artifacts_dir = Path(st.session_state.artifacts_dir)
        st.write(f"Artifacts directory: `{artifacts_dir}`")

        issues = validate_artifacts(str(artifacts_dir))
        if issues:
            st.error("Artifact validation issues:")
            for i in issues:
                st.write(f"- {i}")
        else:
            st.success("Artifacts look good.")

        scene_path = artifacts_dir / "scene_manifest.json"
        char_path = artifacts_dir / "character_db.json"

        if scene_path.exists():
            st.download_button("Download scene_manifest.json", data=scene_path.read_bytes(), file_name="scene_manifest.json")
        if char_path.exists():
            st.download_button("Download character_db.json", data=char_path.read_bytes(), file_name="character_db.json")


# Only execute UI when run via `streamlit run`.
if get_script_run_ctx() is not None:
    run_app()

