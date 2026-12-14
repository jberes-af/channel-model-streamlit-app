# src/gui/streamlit/screens/pca_model/pca_comparison/results_dashboard_pca_comparison.py

from decimal import Decimal

import streamlit as st

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioAllocation,
    PcaScenarioComparisonRequest,
    PcaScenarioResult,
)
from src.gui.streamlit.screens.pca_shared.utils_pca_format import (
    format_metric_card_pink_compare_gap,
    format_metric_card_green_compare_gap,
)
from src.infrastructure.visualization.plotly.pca_scenario_funding_range_renderer import (
    render_pca_scenario_funding_ranges,
)
from src.infrastructure.visualization.plotly.pca_scenario_scatter_renderer import (
    render_pca_scenario_scatter,
)
from src.interface_adapters.presenters.pca_scenario_dashboard_presenter import (
    PcaScenarioDashboardPresenter,
)
from src.interface_adapters.view_models.pca_scenario_comparison_view_model import (
    PcaScenarioComparisonViewModel,
)
from src.interface_adapters.view_models.pca_scenario_dashboard_view_model import (
    PcaScenarioDashboardRow,
    PcaScenarioDashboardViewModel,
    PcaScenarioFundingRangeChartViewModel,
    PcaScenarioFundingRangePoint,
)

REFERENCE_KEY = "pca_scenario_dashboard_reference_id"
SHORTLIST_KEY = "pca_scenario_dashboard_additional_ids"


def _format_gap_surplus_metric_card(gap_value: str) -> None:
    if "shortfall" in gap_value.lower():
        value = gap_value.replace("Shortfall", "").strip()
        format_metric_card_pink_compare_gap()
        with st.container(key="pca_model-pink-metrics-compare-median-gap"):
            st.metric(
                "Gap at That-median",
                value,
                border=True
            )
    elif "surplus" in gap_value.lower():
        value = gap_value.replace("Surplus", "").strip()
        format_metric_card_green_compare_gap()
        with st.container(key="pca_model-green-metrics-compare-median-gap-surplus"):
            st.metric(
                "Surplus at That-median",
                value=value,
                border=True,
            )
    else:
        raise ValueError(f"Unrecognized gap value: {gap_value}")


def _render_metrics(
        dashboard: PcaScenarioDashboardViewModel,
        leader: PcaScenarioDashboardRow | None,
) -> None:
    if leader is None:
        count_value = f"0 of {dashboard.evaluable_scenario_count}"
        median_value = gap_value = alerta_value = "Unavailable"

    else:
        count_value = (f"{dashboard.scenarios_meeting_fee_count} of "
                       f"{dashboard.evaluable_scenario_count}")
        result = leader.result
        median = _median(result)
        if median is None:
            median_value = gap_value = "Unavailable"
        else:
            difference = dashboard.fee_per_patient_month - median
            median_value = _money(median)
            if difference > 0:
                gap_value = f"Shortfall {_money(difference)}"
            elif difference < 0:
                gap_value = f"Surplus {_money(-difference)}"
            else:
                gap_value = "At fee ($0.00)"
        alerta_value = (_money(result.alerta_receipts_per_patient_mean)
                        if result.alerta_receipts_per_patient_mean
                           is not None else "Unavailable")

    columns = st.columns(4, gap="small")
    with columns[0]:
        st.metric(
            "Scenarios Meeting Fee",
            count_value,
            border=True,
            help=
            "Scenarios meeting fee in ≥1 trial. A scenario counts if at least one evaluable "
            "trial meets the submitted CCC fee.",
        )
    with columns[1]:
        st.metric(
            "Highest Median CCC Funding",
            median_value,
            border=True,
            help="Highest median CCC funding / patient-month",
        )

    with columns[2]:
        _format_gap_surplus_metric_card(gap_value)
        """
        st.metric(
            "Gap / Surplus at That-median",
            gap_value_formatted,
            border=True,
        )
        """
    with columns[3]:
        st.metric(
            "Alerta Family Receipts",
            alerta_value,
            border=True,
            help="Mean Alerta Family receipts per patient-month",
        )

    if leader is not None:
        result = leader.result
        st.caption(
            "Highest median funding scenario: "
            f"{result.session_count_mode} sessions/month mode, "
            f"{result.session_duration_mode:g} minutes/session mode, device "
            f"{result.device_monitoring.lower()}; management allocation "
            f"P/CCC/AF {_shares(result.management_allocation)} of total management "
            "collections" +
            (f"; device allocation P/CCC/AF {_shares(result.device_allocation)} "
             "of total device-service collections" if result.
             device_allocation is not None else "") + ".")


def _normalize_controls(
        dashboard: PcaScenarioDashboardViewModel,
) -> None:
    valid_ids = {row.scenario_id for row in dashboard.rows}
    reference = st.session_state.get(REFERENCE_KEY, "")
    if reference not in valid_ids and reference != "":
        st.session_state[REFERENCE_KEY] = ""
    if REFERENCE_KEY not in st.session_state:
        st.session_state[REFERENCE_KEY] = ""
    selected = st.session_state.get(SHORTLIST_KEY, [])
    st.session_state[SHORTLIST_KEY] = (
        [
            scenario_id
            for scenario_id in selected
            if scenario_id in valid_ids
        ][:2]
    )


def _shortlist_rows(
        dashboard: PcaScenarioDashboardViewModel,
        reference_id: str | None,
) -> tuple[PcaScenarioDashboardRow, ...]:
    rows = list(_automatic_shortlist_rows(dashboard, reference_id))
    seen = {row.scenario_id for row in rows}
    for scenario_id in st.session_state.get(SHORTLIST_KEY, []):
        row = _find_row(dashboard, scenario_id)
        if (row is not None and row.scenario_id not in seen
                and _has_full_range(row.result)):
            rows.append(row)
            seen.add(row.scenario_id)
    return tuple(rows)


def _automatic_shortlist_rows(
        dashboard: PcaScenarioDashboardViewModel,
        reference_id: str | None,
) -> tuple[PcaScenarioDashboardRow, ...]:
    rows: list[PcaScenarioDashboardRow] = []
    seen: set[str] = set()

    def add(row: PcaScenarioDashboardRow | None) -> None:
        if (
                row is not None
                and row.scenario_id not in seen
                and _has_full_range(row.result)
        ):
            rows.append(row)
            seen.add(row.scenario_id)

    add(_find_row(dashboard, reference_id))
    leader = _find_row(dashboard, dashboard.highest_median_scenario_id)
    add(leader)
    if leader is not None and leader.result.device_monitoring == "On":
        matching_off = next(
            (row for row in dashboard.rows
             if (
                     row.result.device_monitoring == "Off"
                     and row.result.session_count_mode == leader.result.session_count_mode
                     and row.result.session_duration_mode == leader.result.session_duration_mode
                     and row.result.management_allocation == leader.result.management_allocation)
             ),
            None
        )
        add(matching_off)
    return tuple(rows)


def _range_point(
        row: PcaScenarioDashboardRow,
        reference_median: Decimal | None,
) -> PcaScenarioFundingRangePoint:
    summary = row.result.ccc_funding_per_patient_summary
    median = summary.median
    return PcaScenarioFundingRangePoint(
        scenario_id=row.scenario_id,
        label=_short_label(row.result),
        detail_label=row.label,
        p10=summary.p10,
        median=median,
        p90=summary.p90,
        difference_from_reference=(
            median - reference_median
            if reference_median is not None else None
        ),
    )


def _find_row(
        dashboard: PcaScenarioDashboardViewModel,
        scenario_id: str | None,
) -> PcaScenarioDashboardRow | None:
    if scenario_id is None:
        return None
    return next(
        (row
         for row in dashboard.rows
         if row.scenario_id == scenario_id
         ),
        None,
    )


def _median(
        result: PcaScenarioResult,
) -> Decimal | None:
    summary = result.ccc_funding_per_patient_summary
    return summary.median if summary is not None else None


def _has_full_range(
        result: PcaScenarioResult,
) -> bool:
    summary = result.ccc_funding_per_patient_summary
    return summary is not None


def _shares(
        allocation: PcaScenarioAllocation,
) -> str:
    return (f"{allocation.practitioner_share:.0%}/"
            f"{allocation.ccc_share:.0%}/"
            f"{allocation.alerta_share:.0%}")


def _short_label(
        result: PcaScenarioResult,
) -> str:
    label = (f"{result.session_count_mode} sess × "
             f"{result.session_duration_mode:g} min · "
             f"{result.device_monitoring} · M "
             f"{result.management_allocation.practitioner_share:.0%}/"
             f"{result.management_allocation.ccc_share:.0%}")
    if result.device_allocation is not None:
        label += (
            f" · D {result.device_allocation.practitioner_share:.0%}/"
            f"{result.device_allocation.ccc_share:.0%}")
    return label


def _money(value: Decimal) -> str:
    return f"${value:,.2f}"


def _render_full_sweep_scatter_chart(
        dashboard: PcaScenarioDashboardViewModel,
):
    reference_id = st.selectbox(
        label="Reference Scenario",
        options=["", *(row.scenario_id for row in dashboard.rows)],
        key=REFERENCE_KEY,

        format_func=lambda value:
        ("No reference scenario"
         if not value else _find_row(dashboard, value).label),

        help=
        "Selecting a reference only changes the charts; "
        "it does not run the pca_comparison.",
    )

    if any(
            row.result.ccc_funding_per_patient_summary is not None
            and row.result.alerta_receipts_per_patient_mean is not None
            for row in dashboard.rows
    ):
        st.plotly_chart(
            render_pca_scenario_scatter(dashboard, reference_id or None),
            key="pca_scenario_dashboard_full_sweep_scatter",
            width="stretch",
            config={"displayModeBar": False},
        )

    else:
        st.info(
            "No scenarios have both CCC funding and "
            "Alerta Family receipts available to plot."
        )

    shortlisted = _shortlist_rows(
        dashboard,
        reference_id or None
    )
    automatic_rows = _automatic_shortlist_rows(
        dashboard,
        reference_id or None
    )
    automatic_ids = {row.scenario_id
                     for row in automatic_rows
                     }

    selected_additional = (
        [
            scenario_id
            for scenario_id in st.session_state.get(SHORTLIST_KEY, [])
            if scenario_id not in automatic_ids
        ][:2]
    )

    st.session_state[SHORTLIST_KEY] = selected_additional
    st.caption(
        "The shortlist includes the selected reference, "
        "highest median funding "
        "scenario, its matching device-off scenario when available, "
        "and up to two "
        "additional selections. Ranges are simulation percentiles.")

    return automatic_ids, reference_id


def _render_short_list_ccc_funding_scatter_plot(
        dashboard,
        automatic_ids,
        reference_id
):
    st.multiselect(
        "Add up to two scenarios to the shortlist",
        options=[
            row.scenario_id for row in dashboard.rows
            if row.scenario_id not in automatic_ids
               and _has_full_range(row.result)
        ],
        key=SHORTLIST_KEY,
        max_selections=2,
        format_func=lambda value: _find_row(dashboard, value).label,
        help=
        "Additional scenarios are deduplicated against "
        "the reference and automatic entries.",
    )

    shortlisted = _shortlist_rows(
        dashboard,
        reference_id or None
    )

    if not shortlisted:
        st.info(
            "No selected scenarios have a complete CCC "
            "funding percentile range."
        )
        return

    reference = _find_row(
        dashboard,
        reference_id or None
    )
    reference_median = (
        _median(reference.result) if reference else None
    )

    chart_vm = PcaScenarioFundingRangeChartViewModel(
        fee_per_patient_month=dashboard.fee_per_patient_month,
        points=tuple(
            _range_point(row, reference_median) for row in shortlisted),
    )

    st.plotly_chart(
        render_pca_scenario_funding_ranges(chart_vm),
        key="pca_scenario_dashboard_shortlist_funding_ranges",
        width="stretch",
        config={"displayModeBar": False},
    )


# --- PRIMARY METHOD


def render_pca_scenario_dashboard(
        comparison: PcaScenarioComparisonViewModel,
        submitted_request: PcaScenarioComparisonRequest,
) -> None:
    dashboard = PcaScenarioDashboardPresenter().present(
        comparison, submitted_request)
    if not dashboard.rows:
        st.info(
            "This published pca_comparison contains no scenarios to summarize."
        )
        return

    _normalize_controls(dashboard)
    leader = _find_row(
        dashboard,
        dashboard.highest_median_scenario_id
    )

    _render_metrics(dashboard, leader)

    if dashboard.excluded_scenario_count:
        st.caption(
            f"Excluded from evaluation: "
            f"{dashboard.excluded_scenario_count} "
            f"scenario(s) had no evaluable trials.")

    if leader is None:
        st.info(
            "No scenarios have evaluable patient-level funding results.")
        return

    with st.expander(
            label="**Reference Scenarios Comparisons**",
            expanded=False,
    ):

        col1, col2 = st.columns(2)

        with col1:
            automatic_ids, reference_id = _render_full_sweep_scatter_chart(
                dashboard)

        with col2:
            _render_short_list_ccc_funding_scatter_plot(
                dashboard,
                automatic_ids,
                reference_id,
            )
