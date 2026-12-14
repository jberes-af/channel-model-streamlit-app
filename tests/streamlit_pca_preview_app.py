# tests/streamlit_pca_preview_app.py

import streamlit as st

from src.gui.streamlit.screens.pca_model.inputs.section_pca_inputs import render_inputs_section
from src.interface_adapters.controllers.pca_analysis_inputs import PcaAnalysisInputs


inputs: PcaAnalysisInputs = render_inputs_section()
st.session_state["test_pca_preview_inputs"] = inputs
st.session_state["test_pca_preview_modes"] = (
    inputs.session_count_distribution.mode,
    inputs.session_duration_distribution.mode,
)

