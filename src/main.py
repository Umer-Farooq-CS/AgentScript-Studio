from __future__ import annotations

import argparse
import os
from pathlib import Path

from dotenv import load_dotenv

from src.agents.scriptwriter import generate_manifest_from_prompt
from src.io.exporters import validate_artifacts, write_character_db_placeholder, write_scene_manifest
from src.io.script_ingest import parse_manual_script_to_manifest, validate_manual_script
from src.memory.schemas import HITLDecision, WriterRoomState
from src.workflows.writer_room_graph import build_writer_room_graph, invoke_writer_room


def main() -> int:
    # Make CLI runs pick up values from the repo's `.env` file.
    load_dotenv(override=False)

    parser = argparse.ArgumentParser(prog="writer-room")
    sub = parser.add_subparsers(dest="cmd", required=True)

    manual = sub.add_parser("manual", help="Ingest a manual script file")
    manual.add_argument("--path", required=True, help="Path to a .txt script file")
    manual.add_argument("--title", default=None)

    auto = sub.add_parser("auto", help="Generate a script from a prompt (Ollama)")
    auto.add_argument("--prompt", required=True, help="Prompt text")
    auto.add_argument("--model", default=os.getenv("LLM_MODEL", "qwen2.5:14b-instruct"))
    auto.add_argument("--host", default=os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434"))
    auto.add_argument("--title", default=None)

    run = sub.add_parser("run", help="Run the full workflow (LangGraph)")
    run_mode = run.add_mutually_exclusive_group(required=True)
    run_mode.add_argument("--script-path", help="Manual script .txt path")
    run_mode.add_argument("--prompt", help="Autonomous prompt")
    run.add_argument("--approve", action="store_true", help="Auto-approve HITL (for CLI runs)")
    run.add_argument("--notes", default=None, help="HITL notes")

    args = parser.parse_args()
    artifacts_dir = os.getenv("ARTIFACTS_DIR", "./artifacts")

    if args.cmd == "manual":
        return _cmd_manual(args.path, args.title, artifacts_dir)

    if args.cmd == "auto":
        return _cmd_auto(args.prompt, args.model, args.host, args.title, artifacts_dir)

    if args.cmd == "run":
        return _cmd_run(args.script_path, args.prompt, args.approve, args.notes, artifacts_dir)

    return 1


def _cmd_manual(path: str, title: str | None, artifacts_dir: str) -> int:
    text = Path(path).read_text(encoding="utf-8")
    issues = validate_manual_script(text)
    if issues:
        for i in issues:
            print(f"[{i.code}] {i.message}")
            if i.suggestion:
                print(f"  suggestion: {i.suggestion}")
        return 2

    manifest = parse_manual_script_to_manifest(text, title=title)
    out = write_scene_manifest(manifest, artifacts_dir=artifacts_dir)
    write_character_db_placeholder(artifacts_dir=artifacts_dir)
    print(f"Wrote {out}")
    return 0


def _cmd_auto(prompt: str, model: str, host: str, title: str | None, artifacts_dir: str) -> int:
    manifest = generate_manifest_from_prompt(prompt, model=model, host=host)
    if title:
        manifest.title = title
    out = write_scene_manifest(manifest, artifacts_dir=artifacts_dir)
    write_character_db_placeholder(artifacts_dir=artifacts_dir)
    print(f"Wrote {out}")
    return 0


def _cmd_run(script_path: str | None, prompt: str | None, approve: bool, notes: str | None, artifacts_dir: str) -> int:
    graph = build_writer_room_graph()
    state = WriterRoomState(
        mode="manual" if script_path else "autonomous",
        raw_script=Path(script_path).read_text(encoding="utf-8") if script_path else None,
        prompt=prompt if prompt else None,
        artifacts_dir=artifacts_dir,
        mcp_registry_url=os.getenv("MCP_REGISTRY_URL"),
        ollama_model=os.getenv("LLM_MODEL"),
        ollama_host=os.getenv("OLLAMA_HOST"),
        hitl=HITLDecision(approved=True, notes=notes) if approve else None,
    )
    state = invoke_writer_room(graph, state)
    issues = validate_artifacts(artifacts_dir)
    if issues:
        print("Artifact validation issues:")
        for i in issues:
            print(f"- {i}")
        _print_diagnostics(state)
        return 3
    _print_diagnostics(state)
    print("Run complete. Artifacts are valid.")
    return 0


def _print_diagnostics(state: WriterRoomState) -> None:
    if state.errors:
        print("Errors:")
        for e in state.errors:
            print(f"- [{e.agent}:{e.code}] {e.message}")
    if state.warnings:
        print("Warnings:")
        for w in state.warnings:
            print(f"- {w}")


if __name__ == "__main__":
    raise SystemExit(main())
