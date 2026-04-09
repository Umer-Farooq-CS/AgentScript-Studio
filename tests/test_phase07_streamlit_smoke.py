from __future__ import annotations

def test_streamlit_app_imports():
    # Smoke test: ensure the Streamlit UI module imports without errors.
    import src.ui.app  # noqa: F401

