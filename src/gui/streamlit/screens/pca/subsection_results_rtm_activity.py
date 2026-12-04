# subsection_results_rtm_activity.py

import streamlit as st

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisResponse,
)

from src.gui.streamlit.screens.pca.pca_shared import (
    decimal_or_percent_to_string_number,
    PCA_RESULTS_TEXT_NOTES_LOOKUP,
    format_metric_value,
    extract_metric_value,
)

# ⚠️ NEED TO FIX THIS: NOT CLEAN ARCHITECTURE:
from src.infrastructure.config.app_config import (
    CPT_CODE_DEFINITIONS
)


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


def _lookup_activity_metrics(
        rows: list[dict[str, str | int]],
) -> tuple[str, str, str]:
    code_98979_mean: str = extract_metric_value(
        rows=rows,
        metric_name="98979",
        metric_value_label="Mean reference amount",
        key_name="Code",
    )

    code_98980_mean: str = extract_metric_value(
        rows=rows,
        metric_name="98980",
        metric_value_label="Mean reference amount",
        key_name="Code",
    )
    code_98981_mean: str = extract_metric_value(
        rows=rows,
        metric_name="98981",
        metric_value_label="Mean reference amount",
        key_name="Code",
    )

    return code_98979_mean, code_98980_mean, code_98981_mean


def _render_activity_metrics(
        code_98979: str,
        code_98980: str,
        code_98981: str,
):
    cpt_cols = st.columns(4)
    cpt_cols[0].metric(
        "CPT 98979",
        format_metric_value(
            code_98979,
            decimal_places=2,
        ),
        help=CPT_CODE_DEFINITIONS["98979"],
    )
    cpt_cols[1].metric(
        "CPT 98980",
        format_metric_value(
            code_98980,
            decimal_places=2,
        ),
        help=CPT_CODE_DEFINITIONS["98980"],
    )
    cpt_cols[2].metric(
        "CPT 98981",
        format_metric_value(
            code_98981,
            decimal_places=2,
        ),
        help=CPT_CODE_DEFINITIONS["98981"],
    )


def _build_table(
        result: PcaAnalysisResponse,
) -> list[dict[str, str | int]]:
    code_rows: list[dict[str, str | int]] = []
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
    return code_rows


def render_patient_rtm_activity(
        result: PcaAnalysisResponse,
):
    code_rows: list[dict[str, str | int]] = _build_table(result)

    metrics_results: tuple[str, str, str] = _lookup_activity_metrics(
        rows=code_rows,
    )

    # --- RENDER DATA

    # "CPT Code Contributions from RTM Management Activity"

    _format_expander()
    with st.expander(
            "RTM CPT Code Contributions",
            expanded=False,
            key="pca_results_patient_rtm_expander",
    ):
        st.caption(PCA_RESULTS_TEXT_NOTES_LOOKUP["pca_results_caption_2"])

        st.write("")

        _render_activity_metrics(
            code_98979=metrics_results[0],
            code_98980=metrics_results[1],
            code_98981=metrics_results[2],
        )

        st.write("")
        st.write("")

        st.markdown("**Detailed Results")

        if code_rows:
            st.dataframe(
                code_rows,
                hide_index=True,
                width="stretch",
            )
