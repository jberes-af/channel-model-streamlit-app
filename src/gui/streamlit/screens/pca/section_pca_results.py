# src/gui/streamlit/screens/pca/section_pca_results.py

import streamlit as st

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisResponse,
)

from src.gui.streamlit.screens.pca.pca_shared import (
    COUNT_METRICS,
    TIME_METRICS,
    REIMBURSEMENT_METRICS,
    FEE_METRICS,
    decimal_or_percent_to_string_number,
    metric_summaries_to_tables_rows,
    PCA_RESULTS_TEXT_NOTES_LOOKUP,
)
from src.gui.streamlit.screens.pca.subsection_results_pca_performance import (
    render_pca_results_pca_performance
)

from src.gui.streamlit.screens.pca.subsection_results_rtm_activity import (
    render_patient_rtm_activity
)
from src.gui.streamlit.screens.pca.subsection_results_collections_sharing import (
    render_rtm_collections_sharing
)

from src.interface_adapters.view_models.pca_analysis_view_model import (
    PcaAnalysisViewModel,
)


def _render_results_summary_notes(
        result: PcaAnalysisResponse,
):
    # st.write(
    # f"Simulation status: **{result.simulation_status}**. "
    # f"Valid trials: **{result.valid_trial_count} / {result.requested_trial_count}**; "
    # f"incomplete safety-limited trials: **{result.incomplete_trial_count}**."
    # )
    if result.zero_workload_assumption and result.available_patient_minutes > 0:
        st.warning(PCA_RESULTS_TEXT_NOTES_LOOKUP["pca_results_warning_1"])

    if result.valid_trial_count == 0:
        st.info("No valid trial summaries are available for this request.")
        return

    trials = f"{result.valid_trial_count} / {result.requested_trial_count}"

    sim_status_cols = st.columns(4)
    sim_status_cols[0].metric(
        "Simulation Status",
        value=result.simulation_status,
    )
    sim_status_cols[1].metric(
        "Valid Trials",
        value=trials,
    )

    sim_status_cols[2].metric(
        "Incomplete Safety-limited Trials",
        value=result.incomplete_trial_count,
    )

    st.write("")
    st.write("")


def render_results_section(
        view_model: PcaAnalysisViewModel | None) -> None:
    st.subheader(":material/arrow_circle_right: Results")

    if view_model is None:
        st.info(PCA_RESULTS_TEXT_NOTES_LOOKUP["pca_results_info_1"])
        return

    _render_results_summary_notes(result=view_model.response)

    result = view_model.response

    render_pca_results_pca_performance(
        result=view_model.response,
    )

    render_patient_rtm_activity(
        result=view_model.response,
    )

    render_rtm_collections_sharing(
        result=view_model.response,
    )

