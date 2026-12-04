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

    with st.expander(
            "Patient-level RTM Management Activity",
            expanded=False,
    ):

        # st.subheader("Patient-level RTM Management Activity")
        st.caption(PCA_RESULTS_TEXT_NOTES_LOOKUP["pca_results_caption_2"])
        code_rows = []
        for code, summary in result.code_unit_summaries.items():
            amount = result.code_reference_summaries.get(code)
            code_rows.append({
                "Code":
                    code,
                "Mean units per PCA-month":
                    decimal_or_percent_to_string_number(summary.mean),
                "P10 units":
                    decimal_or_percent_to_string_number(summary.p10),
                "P90 units":
                    decimal_or_percent_to_string_number(summary.p90),
                "Mean reference amount":
                    "Unavailable" if amount is None else f"${amount.mean:,.2f}",
                "P10 reference amount":
                    "Unavailable" if amount is None else f"${amount.p10:,.2f}",
                "P90 reference amount":
                    "Unavailable" if amount is None else f"${amount.p90:,.2f}",
            })
        if code_rows:
            st.dataframe(code_rows, hide_index=True, width="stretch")
        st.dataframe(
            metric_summaries_to_tables_rows(
                dict(result.summaries),
                REIMBURSEMENT_METRICS,
                money_fields=set(REIMBURSEMENT_METRICS),
            ),
            hide_index=True,
            width="stretch",
        )

    with st.expander(
            "Collection allocation and CCC fee comparison",
            expanded=False,
    ):

        # st.subheader("Collection allocation and CCC fee comparison")
        st.write({
            "Practitioner share":
                f"{result.practitioner_collection_share:.1%}",
            "CCC share":
                f"{result.ccc_collection_share:.1%}",
            "Alerta share (remainder)":
                f"{result.alerta_collection_share:.1%}",
            "Share total":
                f"{result.practitioner_collection_share + result.ccc_collection_share + result.alerta_collection_share:.1%}",
            "CCC fee benchmark":
                f"${result.bundled_fee_per_patient_month:,.2f} per admitted active patient-month",
        })
        st.caption(
            "Percentage allocation and fixed fee are alternatives, not additive receipts. No profit or cost-coverage claim is made."
        )
        st.dataframe(
            metric_summaries_to_tables_rows(
                dict(result.summaries),
                FEE_METRICS,
                money_fields={
                    "fixed_fee_receipts",
                    "ccc_receipts_difference",
                    "post_practitioner_shortfall",
                    "ccc_share_receipts_per_patient",
                    "fixed_fee_receipts_per_patient",
                    "ccc_share_receipts_per_paid_hour",
                    "fixed_fee_receipts_per_paid_hour",
                },
                percent_fields={
                    "required_ccc_share", "required_share_exceeds_pool"
                },
            ),
            hide_index=True,
            width="stretch",
        )

        if result.selected_trial_number is not None:
            with st.expander(
                    f"Patient detail: reproducible trial {result.selected_trial_number}"
            ):
                st.caption(
                    "The selected trial is the first valid trial in the seeded sequence. Detail is bounded to 500 patients and 5,000 session-duration values."
                )
                detail_rows = []
                for patient in result.selected_trial_patients:
                    detail_rows.append({
                        "PCA":
                            "PCA-1",
                        "Patient ID":
                            patient.patient_id,
                        "Sessions":
                            patient.session_count,
                        "Session durations (minutes)":
                            ", ".join(f"{value:.3f}"
                                      for value in patient.session_minutes),
                        "Total monthly minutes":
                            f"{patient.total_session_minutes:.3f}",
                        "Qualifying management minutes":
                            patient.qualifying_management_minutes,
                        "Codes / units":
                            ", ".join(
                                f"{code}: {units:g}"
                                for code, units in patient.code_units.items()
                                if units),
                        "Reference reimbursement":
                            f"${patient.reference_reimbursement:,.2f}",
                        "Expected management collections":
                            f"${patient.expected_management_collections:,.2f}",
                    })
                if detail_rows:
                    st.dataframe(detail_rows, hide_index=True, width="stretch")
                if result.selected_trial_detail_truncated:
                    st.warning(
                        "Detail rows or stored session durations were truncated to keep output bounded."
                    )
