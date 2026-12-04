# tests/streamlit_pca_preview_app.py

import streamlit as st

from src.gui.streamlit.screens.pca.section_pca_inputs import render_inputs_section


form_data = render_inputs_section()
st.session_state["test_pca_preview_request"] = form_data.request
st.session_state["test_pca_preview_modes"] = (
    form_data.session_count_distribution.mode,
    form_data.session_duration_distribution.mode,
)

