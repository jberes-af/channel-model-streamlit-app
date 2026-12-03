# tests/streamlit_two_pages_app.py
from pathlib import Path

from src.main.compose_streamlit_app import build_streamlit_app


build_streamlit_app(Path(__file__).resolve().parents[1]).run()
