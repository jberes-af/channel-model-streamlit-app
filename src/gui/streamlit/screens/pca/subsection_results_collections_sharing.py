# subsection_results_collections_sharing.py

import streamlit as st

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisResponse,
)

from src.gui.streamlit.screens.pca.pca_shared import (
    REIMBURSEMENT_METRICS,
    metric_summaries_to_tables_rows,
)


def _format_expander() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_collections_sharing_expander details {
            border: none;
        }
        .st-key-pca_results_collections_sharing_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def render_rtm_collections_sharing(
        result: PcaAnalysisResponse,
):
    _format_expander()
    with st.expander(
            "RTM Collections Sharing",
            expanded=False,
            key="pca_results_collections_sharing_expander",
    ):
        st.dataframe(
            metric_summaries_to_tables_rows(
                summaries=dict(result.summaries),
                labels=REIMBURSEMENT_METRICS,
                money_fields=set(REIMBURSEMENT_METRICS),
            ),
            hide_index=True,
            width="stretch",
        )
