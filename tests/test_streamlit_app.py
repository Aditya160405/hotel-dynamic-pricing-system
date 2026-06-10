from pathlib import Path


def test_streamlit_app_exists():
    app_path = Path("streamlit_app.py")

    assert app_path.exists()
    assert "Hotel Revenue Intelligence" in app_path.read_text()

