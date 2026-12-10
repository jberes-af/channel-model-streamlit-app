# tests/streamlit_pca_patient_sessions_app.py

from dataclasses import replace

import streamlit as st

from src.application.use_cases.pca.pca_analysis_use_case import RunPcaAnalysisUseCase
from src.gui.streamlit.screens.pca.model.section_pca_patient_sessions import (
    render_patient_sessions_section,
)
from test_pca_analysis_model import request


if "test_patient_sessions_response" not in st.session_state:
    st.session_state["test_patient_sessions_response"] = (
        RunPcaAnalysisUseCase().execute(request(simulation_trials=1))
    )
    st.session_state["test_patient_sessions_simulation_count"] = 1

patient_limit = st.selectbox(
    "Test result patient count",
    options=(5, 25),
    key="test_patient_sessions_result_size",
)
source_response = st.session_state["test_patient_sessions_response"]
available_patients = source_response.selected_trial_patients[:patient_limit]
render_patient_sessions_section(replace(
    source_response,
    selected_trial_patients=available_patients,
    selected_trial_detail_truncated=(
        source_response.selected_trial_detail_truncated
        or len(available_patients) < len(source_response.selected_trial_patients)
    ),
))
