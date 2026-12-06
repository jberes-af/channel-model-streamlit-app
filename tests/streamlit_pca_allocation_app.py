# tests/streamlit_pca_allocation_app.py

import streamlit as st

from src.gui.streamlit.screens.pca.inputs.subsection_inputs_revenue_shares import (
    render_rtm_revenue_percent_allocations,
)


st.session_state["test_pca_allocation_shares"] = (
    render_rtm_revenue_percent_allocations(include_device_service_scenario=True)
)
