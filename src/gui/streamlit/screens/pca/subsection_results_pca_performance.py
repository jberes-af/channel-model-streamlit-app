# src/gui/streamlit/screens/pca/subsection_results_pca_performance.py

from collections.abc import Mapping
from decimal import Decimal, ROUND_HALF_UP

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
        .st-key-pca_results_pca_performance_expander details {
            border: none;
        }
        .st-key-pca_results_pca_performance_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_expander2() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_workload-details_expander details {
            border: none;
        }
        .st-key-pca_results_workload-details_expander details summary p {
            font-size: 1.1rem;
            font-weight: 500;
        }
        </style>
        """
    )


def _format_metric_value(
        value: str | int | float | Decimal,
        *,
        decimal_places: int,
) -> str:
    if isinstance(value, str) and value.endswith("%"):
        return value

    number = Decimal(str(value).replace(",", ""))
    quantum = Decimal("1").scaleb(-decimal_places)
    rounded = number.quantize(quantum, rounding=ROUND_HALF_UP)

    return f"{rounded:,.{decimal_places}f}"


def _render_pca_capacity_inputs_and_outputs(
        result: PcaAnalysisResponse,
        metric_sessions: str,
        metric_qualifying_patient_count: str,
        metric_qualifying_minutes: str,
        metric_pca_capacity_utilization: str,
        metric_sessions_per_patient: str,
        metric_minutes_per_session: str,
):
    st.caption(PCA_RESULTS_TEXT_NOTES_LOOKUP["pca_results_caption_3"])

    qualifying_cols = st.columns(4)
    qualifying_cols[0].metric(
        "Patients with Qualifying Activity",
        _format_metric_value(
            metric_qualifying_patient_count,
            decimal_places=1,
        ),
    )
    qualifying_cols[1].metric(
        "Qualifying Management Minutes",
        _format_metric_value(
            metric_qualifying_minutes,
            decimal_places=1,
        ),
    )

    patient_session_cols = st.columns(4)
    patient_session_cols[0].metric(
        "Patient Sessions Logged",
        _format_metric_value(
            metric_sessions,
            decimal_places=1,
        ),
    )
    patient_session_cols[1].metric(
        "Sessions per Patient",
        _format_metric_value(
            metric_sessions_per_patient,
            decimal_places=1,
        ),
    )
    patient_session_cols[2].metric(
        "Minutes per Session",
        _format_metric_value(
            metric_minutes_per_session,
            decimal_places=1,
        ),
    )

    paid_cols = st.columns(4)
    paid_cols[0].metric(
        "Paid Hours",
        _format_metric_value(
            result.paid_hours,
            decimal_places=1,
        ),
    )
    paid_cols[1].metric(
        "Paid Minutes",
        _format_metric_value(
            result.paid_minutes,
            decimal_places=0,
        ),
    )

    productivity_cols = st.columns(4)
    productivity_cols[0].metric(
        "PCA Capacity Utilization",
        _format_metric_value(
            metric_pca_capacity_utilization,
            decimal_places=1,
        ),
    )
    productivity_cols[1].metric(
        "Productive Minutes",
        _format_metric_value(
            result.productive_minutes,
            decimal_places=0,
        ),
    )
    productivity_cols[2].metric(
        "Available Patient-Session Minutes",
        _format_metric_value(
            result.available_patient_minutes,
            decimal_places=0,
        ),
    )


def _render_pca_deliverd_workload(
        count_metrics: list[dict[str, str | int]],
        time_metrics: list[dict[str, str | int]],
):
    # st.subheader("Workload Analysis")

    st.dataframe(
        count_metrics,
        hide_index=True,
        width="stretch")

    st.write("")

    st.dataframe(
        time_metrics,
        hide_index=True,
        width="stretch",
    )
    st.write("")

    st.caption(PCA_RESULTS_TEXT_NOTES_LOOKUP["pca_results_caption_1"])


def _extract_metric_value(
        rows: list[dict[str, str | int]],
        metric_name: str,
        metric_value_label: str,
) -> str:  # str | int | float | Decimal:
    row = next(
        (row
         for row in rows
         if row.get("Measure") == metric_name),
        None,
    )

    if row is None:
        return "---"

    return str(row[metric_value_label])


def _lookup_pca_metrics(
        table_count_metrics: list[dict[str, str | int]],
        table_time_metrics: list[dict[str, str | int]],
) -> tuple[str, ...]:
    metric_sessions_mean: str = _extract_metric_value(
        rows=table_count_metrics,
        metric_name="Patient sessions delivered",
        metric_value_label="Mean",
    )

    metric_qualifying_patient_count_mean: str = _extract_metric_value(
        rows=table_count_metrics,
        metric_name="Patients with qualifying management activity",
        metric_value_label="Mean",
    )

    metric_qualifying_minutes_mean: str = _extract_metric_value(
        rows=table_count_metrics,
        metric_name="Qualifying management minutes",
        metric_value_label="Mean",
    )

    metric_pca_time_capacity_utilization_mean: str = _extract_metric_value(
        rows=table_time_metrics,
        metric_name="Capacity utilization",
        metric_value_label="Mean",
    )

    metric_sessions_per_patient_mean: str = _extract_metric_value(
        rows=table_time_metrics,
        metric_name="Realized sessions per admitted patient",
        metric_value_label="Mean",
    )

    metric_minutes_per_session_mean: str = _extract_metric_value(
        rows=table_time_metrics,
        metric_name="Realized minutes per session",
        metric_value_label="Mean",
    )

    return (
        metric_sessions_mean,
        metric_qualifying_patient_count_mean,
        metric_qualifying_minutes_mean,
        metric_pca_time_capacity_utilization_mean,
        metric_sessions_per_patient_mean,
        metric_minutes_per_session_mean,
    )


def render_pca_results_pca_performance(
        result: PcaAnalysisResponse,
):
    _format_expander()

    with st.expander(
            label="PCA Performance",
            expanded=False,
            key="pca_results_pca_performance_expander",

    ):
        table_count_metrics: list[dict[str, str | int]] = (
            metric_summaries_to_tables_rows(
                dict(result.summaries),
                COUNT_METRICS,
            )
        )

        # --- EXTRACT METRICS TABLES

        table_time_metrics: list[dict[str, str | int]] = (
            metric_summaries_to_tables_rows(
                dict(result.summaries),
                TIME_METRICS,
                percent_fields={"utilization"},
            )
        )

        metrics_results: tuple[str, ...] = _lookup_pca_metrics(
            table_count_metrics=table_count_metrics,
            table_time_metrics=table_time_metrics,
        )

        # --- RENDER COMBINED CAPACITY & WORKLOAD DELIVERED METRICS

        _render_pca_capacity_inputs_and_outputs(
            result=result,
            metric_sessions=metrics_results[0],
            metric_qualifying_patient_count=metrics_results[1],
            metric_qualifying_minutes=metrics_results[2],
            metric_pca_capacity_utilization=metrics_results[3],
            metric_sessions_per_patient=metrics_results[4],
            metric_minutes_per_session=metrics_results[5],
        )

        _format_expander2()
        
        with st.expander(
                "Workload Analysis Details",
                expanded=False,
                key="pca_results_workload-details_expander",
        ):
            _render_pca_deliverd_workload(
                count_metrics=table_count_metrics,
                time_metrics=table_time_metrics,
            )
