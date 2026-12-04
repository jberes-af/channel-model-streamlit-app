# subsection_results_rtm_activity.py

import streamlit as st



from src.application.use_cases.pca.pca_analysis_dtos import (
    SimulationMetricSummary,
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


# summaries: Mapping[str, SimulationMetricSummary]

def _format_expander() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_patient_rtm_expander details {
            border: none;
        }
        .st-key-pca_results_patient_rtm_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )





def render_patient_rtm_activity(
        result: PcaAnalysisResponse,
):
    _format_expander()
    with st.expander(
            "Patient-level RTM Management Activity",
            expanded=False,
        key="pca_results_patient_rtm_expander",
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
