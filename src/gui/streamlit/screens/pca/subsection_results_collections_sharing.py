# subsection_results_collections_sharing.py

import streamlit as st

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisResponse,
)

from src.gui.streamlit.screens.pca.pca_shared import (
    REIMBURSEMENT_METRICS,
    metric_summaries_to_tables_rows,
    format_metric_value,
    extract_metric_value,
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


def _lookup_activity_metrics(
        rows: list[dict[str, str | int]],
) -> tuple[str, str, str]:
    practitioner_mean: str = extract_metric_value(
        rows=rows,
        metric_name="Practitioner receipts",
        metric_value_label="Mean",
        key_name="Measure",
    )

    ccc_mean: str = extract_metric_value(
        rows=rows,
        metric_name="CCC percentage-share receipts",
        metric_value_label="Mean",
        key_name="Measure",
    )
    af_mean: str = extract_metric_value(
        rows=rows,
        metric_name="Alerta Family receipts",
        metric_value_label="Mean",
        key_name="Measure",
    )

    return practitioner_mean, ccc_mean, af_mean


def _render_collections_metrics(
        practitioner: str,
        ccc: str,
        af: str,
):
    cpt_cols = st.columns(4)
    cpt_cols[0].metric(
        "Practitioner Share",
        format_metric_value(
            practitioner,
            decimal_places=2,
        ),
    )
    cpt_cols[1].metric(
        "CCC Share",
        format_metric_value(
            ccc,
            decimal_places=2,
        ),
    )
    cpt_cols[2].metric(
        "Alerta Family Share",
        format_metric_value(
            af,
            decimal_places=2,
        ),
    )


def render_rtm_collections_sharing(
        result: PcaAnalysisResponse,
):
    rows: list[dict[str, str | int]] = (metric_summaries_to_tables_rows(
        summaries=dict(result.summaries),
        labels=REIMBURSEMENT_METRICS,
        money_fields=set(REIMBURSEMENT_METRICS),
    ))

    metrics_results: tuple[str, str, str] = _lookup_activity_metrics(
        rows=rows,
    )

    # --- RENDER DATA

    _format_expander()
    with st.expander(
            "RTM Collections Sharing",
            expanded=False,
            key="pca_results_collections_sharing_expander",
    ):
        st.write("")

        _render_collections_metrics(
            practitioner=metrics_results[0],
            ccc=metrics_results[1],
            af=metrics_results[2],
        )

        st.write("")
        st.write("")

        st.dataframe(
            rows,
            hide_index=True,
            width="stretch",
        )
