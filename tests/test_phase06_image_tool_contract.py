from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.mcp.local_registry import app


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("ARTIFACTS_DIR", str(tmp_path / "artifacts"))
    monkeypatch.setenv("COMFYUI_URL", "http://comfy.local")
    # Provide a tiny workflow that includes {{prompt}} placeholder.
    wf = {"1": {"class_type": "TextNode", "inputs": {"text": "{{prompt}}"}}}
    wf_path = tmp_path / "wf.json"
    wf_path.write_text(json.dumps(wf), encoding="utf-8")
    monkeypatch.setenv("COMFYUI_WORKFLOW_PATH", str(wf_path))
    return TestClient(app)


def test_generate_character_image_contract(monkeypatch: pytest.MonkeyPatch, client: TestClient):
    # Mock ComfyUI HTTP calls
    def fake_post(url, json, timeout):
        assert url.endswith("/prompt")
        return _Resp(200, {"prompt_id": "pid_1"})

    def fake_get(url, timeout):
        if "/history/" in url:
            return _Resp(
                200,
                {
                    "pid_1": {
                        "outputs": {
                            "node": {
                                "images": [{"filename": "a.png", "subfolder": "", "type": "output"}]
                            }
                        }
                    }
                },
            )
        if url.startswith("http://comfy.local/view"):
            r = _Resp(200, {})
            r.content = b"PNGDATA"
            return r
        raise AssertionError(f"Unexpected GET {url}")

    monkeypatch.setattr("requests.post", fake_post)
    monkeypatch.setattr("requests.get", fake_get)

    r = client.post(
        "/tools/generate_character_image/invoke",
        json={"prompt": "portrait", "character_id": "char_01", "timeout_s": 1},
    )
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    imgs = data["result"]["images"]
    assert imgs and imgs[0].startswith("image_assets/")


class _Resp:
    def __init__(self, status_code: int, data: dict):
        self.status_code = status_code
        self._data = data
        self.text = str(data)
        self.content = b""

    def json(self):
        return self._data

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(self.text)

