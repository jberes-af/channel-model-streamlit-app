# tests/streamlit_partnership_app.py
import streamlit as st
from src.gui.streamlit.screens.partnership.partnership_model_page import PartnershipModelPage
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.main.compose_partnership_model import build_partnership_model_dependencies


class CountingController:
    def __init__(self, delegate): self.delegate = delegate
    def calculate(self, request):
        st.session_state["partnership_run_count"] = st.session_state.get("partnership_run_count", 0) + 1
        return self.delegate.calculate(request)


holder = SessionViewModelHolder("test_partnership_vm")
dependencies = build_partnership_model_dependencies(holder)
page = PartnershipModelPage(CountingController(dependencies.controller), holder)
page.render()
