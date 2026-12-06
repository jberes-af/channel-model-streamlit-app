# src/gui/streamlit/screens/pca/results/subsection_results_rtm_activity.py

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
from src.gui.streamlit.screens.pca.utils_pca_format import (
    _format_expander_pca_results_rtm_activity
)
from src.gui.streamlit.screens.pca.results.subsection_results_device_service import (
    extract_device_monitoring_rows,
    extract_total_rows,
    render_device_service_contributions,
)
from src.interface_adapters.view_models.pca_device_service_view_model import (
    PcaDeviceServiceViewModel,
)

# ⚠️ NEED TO FIX THIS: NOT CLEAN ARCHITECTURE:
from src.infrastructure.config.app_config import (
    CPT_CODE_DEFINITIONS
)


def _lookup_activity_metrics_device(
        rows: list[dict[str, str | int]],
) -> tuple[str, str]:
    code_98977_mean = extract_metric_value(
        rows=rows,
        metric_name="98977",
        metric_value_label="Reference amount (mean)",
        key_name="CPT code",
    )

    code_98985_mean: str = extract_metric_value(
        rows=rows,
        metric_name="98985",
        metric_value_label="Reference amount (mean)",
        key_name="CPT code",
    )

    return code_98977_mean, code_98985_mean


def _lookup_activity_metrics_minutes(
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
        code_98977: str,
        code_98985: str,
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

    device_cols = st.columns(4)
    device_cols[0].metric(
        "CPT 98985",
        format_metric_value(
            code_98985,
            decimal_places=2,
        ),
        help=CPT_CODE_DEFINITIONS["98985"],
    )
    device_cols[1].metric(
        "CPT 98977",
        format_metric_value(
            code_98977,
            decimal_places=2,
        ),
        help=CPT_CODE_DEFINITIONS["98977"],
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
    device_service: PcaDeviceServiceViewModel,
) -> None:
    code_rows = _build_table(result)
    device_rows = extract_device_monitoring_rows(device_service)
    total_rows = extract_total_rows(device_service.response)

    minutes_metrics = _lookup_activity_metrics_minutes(code_rows)
    device_metrics = _lookup_activity_metrics_device(device_rows)

    _format_expander_pca_results_rtm_activity()

    with st.expander(
        "RTM CPT Code Contributions",
        expanded=False,
        key="pca_results_patient_rtm_expander",
    ):
        st.caption(PCA_RESULTS_TEXT_NOTES_LOOKUP["pca_results_caption_2"])

        if device_service.response.include_device_service_scenario:
            weights = device_service.response.device_day_band_weights
            st.caption(
                "Device-day planning weights: "
                f"0–1 days {weights[0]:.0%}; "
                f"2–15 days {weights[1]:.0%}; "
                f"16–30 days {weights[2]:.0%}. "
                "These are not patient-level evidence."
            )
        else:
            st.caption("Device-service scenario excluded.")

        _render_activity_metrics(
            code_98979=minutes_metrics[0],
            code_98980=minutes_metrics[1],
            code_98981=minutes_metrics[2],
            code_98977=device_metrics[0],
            code_98985=device_metrics[1],
        )

        render_device_service_contributions(device_rows, total_rows)

        if device_service.response.include_device_service_scenario:
            st.caption(
                "This planning scenario does not establish eligibility "
                "for either device-service code."
            )

def render_patient_rtm_activity2(
        result: PcaAnalysisResponse,
        device_service: PcaDeviceServiceViewModel,
):
    code_rows: list[dict[str, str | int]] = _build_table(result)

    device_rows: list[dict[str, str | int]] = extract_device_monitoring_rows(device_service)

    total_rows = extract_total_rows(device_service.response)

    metrics_results_minutes: tuple[str, str, str] = _lookup_activity_metrics_minutes(
        rows=code_rows,
    )
    metrics_results_device: tuple[str, str] = _lookup_activity_metrics_device(
        rows=device_rows,
    )

    # --- RENDER DATA

    _format_expander_pca_results_rtm_activity()
    with st.expander(
            "RTM CPT Code Contributions",
            expanded=False,
            key="pca_results_patient_rtm_expander",
    ):
        st.caption(PCA_RESULTS_TEXT_NOTES_LOOKUP["pca_results_caption_2"])

        st.write("")

        _render_activity_metrics(
            code_98979=metrics_results_minutes[0],
            code_98980=metrics_results_minutes[1],
            code_98981=metrics_results_minutes[2],

            code_98977=metrics_results_device[0],
            code_98985=metrics_results_device[1],
        )

        st.write("")
        st.write("")

        render_device_service_contributions(
            device_rows,
            total_rows,
        )

        if device_service.response.include_device_service_scenario:
            st.caption(
                "This is a planning scenario, not a determination that a product, "
                "data pattern, therapeutic purpose, or workflow qualifies for either code."
            )
