"""Streamlit section for per-window raw interval and candidate-gap counts."""

import pandas as pd
import streamlit as st

from src.interface_adapters.view_models.episodes.reporting_window_breakdown_view_models import (
    SensorReportingWindowBreakdownViewModel,
)


def render_reporting_window_breakdown_section(
    model: SensorReportingWindowBreakdownViewModel,
) -> None:
    with st.expander(
        f"Reporting-window interval counts · {model.gateway_id} / {model.sensor_id}",
        expanded=False,
        key=f"reporting_window_interval_breakdown_{model.gateway_id}_{model.sensor_id}",
    ):
        _render_whole_window(model)
        _render_candidate_gaps(model)


def _render_whole_window(model: SensorReportingWindowBreakdownViewModel) -> None:
    st.markdown("##### Whole reporting window")
    date_range = _date_range(
        model.whole_window_first_date,
        model.whole_window_last_date,
    )
    st.caption(f"{date_range} · {model.timezone_name}")
    st.caption(
        "Counts are for whole reporting windows. A raw interval crossing a "
        "window boundary may contribute to both rows. Indeterminate is "
        "exclusive: same-state OFF→OFF and ON→ON intervals have their own columns."
    )
    if not model.whole_window_rows:
        st.info("No reporting-window interval rows are available.")
        return
    records = [
        {
            "Reporting window start date (local)": row.reporting_date_label,
            "Total intervals": row.total_intervals,
            "ON→OFF": row.on_to_off_count,
            "OFF→ON": row.off_to_on_count,
            "OFF→OFF": row.off_to_off_count,
            "ON→ON": row.on_to_on_count,
            "Indeterminate": row.indeterminate_count,
        }
        for row in model.whole_window_rows
    ]
    st.dataframe(pd.DataFrame(records), hide_index=True, width="stretch")
    st.caption("0 is a measured zero. — means the corresponding diagnostic count was unavailable.")


def _render_candidate_gaps(model: SensorReportingWindowBreakdownViewModel) -> None:
    st.markdown("##### Recorded OFF→ON gaps within candidate spans")
    date_range = _date_range(model.gap_first_date, model.gap_last_date)
    denominator = (
        f"{model.gap_assessed_window_count} assessed windows of "
        f"{model.gap_selected_window_count} selected windows"
    )
    total = "—" if model.gap_total_count is None else str(model.gap_total_count)
    st.caption(
        f"{date_range} · {denominator} · Total recorded OFF→ON gaps: {total}."
    )
    if model.gap_partial_history:
        st.caption(
            f"Partial history: {model.gap_selected_window_count} of "
            f"{model.gap_target_window_count} requested windows are available."
        )
    if not model.gap_rows:
        st.info("No candidate-span gap rows are available for this period.")
        return
    records = [
        {
            "Reporting window start date (local)": row.reporting_date_label,
            "Recorded OFF→ON gaps within the candidate span": row.gap_count,
            "Assessment status": row.assessment_status,
        }
        for row in model.gap_rows
    ]
    st.dataframe(pd.DataFrame(records), hide_index=True, width="stretch")


def _date_range(first, last) -> str:
    if first is None or last is None:
        return "No reporting dates available"
    if first == last:
        return f"{first:%b} {first.day}, {first.year}"
    if first.year == last.year and first.month == last.month:
        return f"{first:%b} {first.day}–{last.day}, {last.year}"
    return f"{first:%b} {first.day}, {first.year}–{last:%b} {last.day}, {last.year}"
