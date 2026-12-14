# tests/streamlit_pca_validation_section_app.py

import streamlit as st

from src.gui.streamlit.screens.pca_comparison.results_section_pca_run_scenario_validation import (
    render_pca_run_scenario_validation_section,
)

render_pca_run_scenario_validation_section(
    st.session_state["test_validation_view_model"]
)
