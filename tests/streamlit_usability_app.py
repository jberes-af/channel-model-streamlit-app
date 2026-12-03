# tests/streamlit_usability_app.py
import streamlit as st

from src.gui.streamlit.screens.ccc_model.render_channel_baseline import render_channel_baseline
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.main.compose_channel_baseline import build_channel_baseline_dependencies


class CountingController:
    def __init__(self, delegate):
        self.delegate = delegate

    def calculate(self, request):
        st.session_state["test_model_call_count"] = st.session_state.get("test_model_call_count", 0) + 1
        return self.delegate.calculate(request)


if "test_model_call_count" not in st.session_state:
    st.session_state["test_model_call_count"] = 0

holder = SessionViewModelHolder("test_ccc_vm")
dependencies = build_channel_baseline_dependencies(holder)
render_channel_baseline(CountingController(dependencies.controller), holder)
