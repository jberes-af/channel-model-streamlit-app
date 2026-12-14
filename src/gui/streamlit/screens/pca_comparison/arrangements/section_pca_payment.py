# src/gui/streamlit/screens/pca_model/arrangements/section_pca_payment.py

from dataclasses import dataclass

import streamlit as st

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonRequest,
)
from src.gui.streamlit.screens.pca_comparison.arrangements.format_pca_payment_csv import (
    pca_payment_arrangements_csv,
)
from src.gui.streamlit.screens.pca_comparison.arrangements.subsection_pca_payment_scatter import (
    render_pca_payment_arrangement_scatter,
)
from src.gui.streamlit.screens.pca_comparison.arrangements.utils_arrangements import (
    _money,
    _workload_minute_summaries_available,
    _selection_state,
    _option_label,
    _device_practitioner_filter_value,
    _compatible_device_practitioner_options,
    _threshold_match_count,
    _arrangement_label,
    _record,
    EXPANDER_KEY,
    MODE_FILTER_KEY,
    DEVICE_FILTER_KEY,
    MANAGEMENT_PRACTITIONER_FILTER_KEY,
    DEVICE_PRACTITIONER_FILTER_KEY,
    MIN_CCC_AFTER_WAGES_KEY,
    MIN_ALERTA_AVAILABLE_KEY,
    ARRANGEMENT_KEY,
)
from src.infrastructure.visualization.plotly.pca_payment_arrangements_renderer import (
    PcaPaymentArrangementsRenderer,
)
from src.interface_adapters.view_models.pca_payment_comparison_view_model import (
    PcaPaymentComparisonViewModel,
)


@dataclass(frozen=True)
class PreparedArrangementView:
    """Filtered published rows used only to render this section.

    This is GUI presentation state, not an application-use-case request.
    """

    visible_candidates: tuple
    visible_arrangements: tuple
    all_arrangements: tuple
    selected_modes: frozenset
    selected_devices: frozenset
    selected_management_p: frozenset
    selected_device_p: frozenset
    minimum_ccc: float | None
    minimum_alerta: float | None
    submitted_request: PcaScenarioComparisonRequest
    published_base_source: str | None


def _render_assumption_caption(
        response,
        submitted_request: PcaScenarioComparisonRequest,
) -> None:
    base = submitted_request.base_request
    weights = submitted_request.device_day_band_weights
    st.caption(
        f"Published run seed {base.random_seed}; "
        f"{submitted_request.trials_per_scenario} trials per workload. "
        f"Fixed-fee candidates: "
        f"{', '.join(_money(value) for value in response.fixed_fee_candidates)} "
        f"per admitted patient-month; benchmark: {_money(response.benchmark_fee)} "
        "with zero CCC percentage shares."
    )
    st.caption(
        f"Base snapshot: {base.weekly_paid_hours:g} paid hours/week × "
        f"{base.weeks_per_month:g} weeks/month; PCA wage "
        f"{_money(base.pca_hourly_wage)}/hour; seed {base.random_seed}; "
        f"management eligibility {base.management_service_eligibility:.0%}, "
        f"live interaction {base.qualifying_live_interaction_eligibility:.0%}, "
        f"collection realization {base.collection_realization:.0%}. "
        f"Device-on assumptions: weights {', '.join(f'{x:.0%}' for x in weights)}, "
        f"eligibility {submitted_request.device_service_eligibility:.0%}."
    )
    st.caption(
        f"{response.candidate_arrangement_count} candidate arrangements; "
        f"{response.unique_benchmark_count} unique benchmarks; "
        f"{response.total_distinct_arrangement_count} distinct arrangements. "
        f"Each {_money(response.benchmark_fee)} benchmark preserves the paired workload and practitioner "
        "shares, with CCC management/device shares set to zero. All allocation "
        "shares are percentages of the corresponding component's total collections."
    )
    st.caption(
        "Rows use explicit workload, device, allocation, and fee ordering. "
        "No arrangement is universally preferred; judge the trade-offs against "
        "your own acceptance criteria."
    )


def _render_threshold_controls() -> tuple[float | None, float | None]:
    first, second = st.columns(2, gap="small")
    with first:
        minimum_ccc = st.number_input(
            "Minimum CCC amount after PCA wages ($/patient-month)",
            value=None,
            placeholder="Not set",
            step=1.0,
            format="%.2f",
            key=MIN_CCC_AFTER_WAGES_KEY,
        )
    with second:
        minimum_alerta = st.number_input(
            "Minimum Alerta available collections ($/patient-month)",
            value=None,
            placeholder="Not set",
            step=1.0,
            format="%.2f",
            key=MIN_ALERTA_AVAILABLE_KEY,
        )
    return minimum_ccc, minimum_alerta


def _sort_arrangements(arrangements):
    return sorted(
        arrangements,
        key=lambda item: (
            item.session_count_mode,
            item.session_duration_mode,
            0 if item.device_monitoring == "Off" else 1,
            item.management_practitioner_share,
            item.management_ccc_share,
            item.device_practitioner_share,
            item.device_ccc_share,
            item.fixed_fee,
            0 if item.is_benchmark else 1,
        ),
    )


def _render_selected_metrics(item) -> None:
    ccc = item.ccc_total_payment_per_patient_summary
    after_wages = item.ccc_after_wages_per_patient_summary
    alerta = item.alerta_available_per_patient_summary
    variable = item.ccc_variable_receipts_per_patient_mean
    st.markdown("##### Selected Arrangement (mean per admitted patient-month)")
    cards = st.columns(4, gap="small")
    cards[0].metric("Fixed CCC Fee", _money(item.fixed_fee), border=True)
    cards[1].metric("CCC variable receipts", _money(variable), border=True)
    cards[2].metric("CCC total payment", _money(ccc.mean if ccc else None), border=True)
    cards[3].metric(
        "Alerta Available Collections",
        _money(alerta.mean if alerta else None),
        border=True,
        help="Negative values are funding shortfalls before Alerta costs.",
    )
    details = st.columns(2)
    details[0].metric("PCA wage cost", _money(item.pca_wage_cost_per_patient_mean))
    details[1].metric(
        "CCC After PCA Wages",
        _money(after_wages.mean if after_wages else None),
        border=True,
        help="Remaining amounts must cover CCC's other costs and profit.",
    )
    st.caption(
        "CCC after PCA wages is not profit; it must cover other costs and profit. "
        "Negative Alerta values are funding shortfalls."
    )


def _render_selected_assumptions(
        item,
        submitted_request: PcaScenarioComparisonRequest,
        published_base_source: str | None,
) -> None:
    base = submitted_request.base_request
    device = (
        "Off; device service excluded"
        if item.device_monitoring == "Off"
        else (
            f"On; day weights "
            f"{', '.join(f'{value:.0%}' for value in submitted_request.device_day_band_weights)}; "
            f"eligibility {submitted_request.device_service_eligibility:.0%}"
        )
    )
    rows = [
        {
            "Assumption": "Published source",
            "Value": published_base_source or "Source label not retained for this saved result",
        },
        {
            "Assumption": "Effective sessions per patient-month",
            "Value": (
                f"{base.minimum_sessions_per_patient_month} / "
                f"{item.session_count_mode} / "
                f"{base.maximum_sessions_per_patient_month}; continuous triangle, "
                "rounded half-up to integer"
            ),
        },
        {
            "Assumption": "Effective minutes per session",
            "Value": (
                f"{base.minimum_minutes_per_session:g} / "
                f"{item.session_duration_mode:g} / "
                f"{base.maximum_minutes_per_session:g}; continuous triangle, "
                "quantized to 0.001 minute"
            ),
        },
        {
            "Assumption": "PCA paid-time assumptions",
            "Value": (
                f"{base.weekly_paid_hours:g} hours/week × {base.weeks_per_month:g} weeks; "
                f"productive {base.productive_time_fraction:.0%}, "
                f"coordination {base.coordination_time_fraction:.0%} of paid time"
            ),
        },
        {
            "Assumption": "Management assumptions",
            "Value": (
                f"qualifying time {base.qualifying_management_time_share:.0%}; "
                f"management eligibility {base.management_service_eligibility:.0%}; "
                f"live interaction {base.qualifying_live_interaction_eligibility:.0%}; "
                f"collection realization {base.collection_realization:.0%}; "
                f"shares P/CCC/Alerta "
                f"{item.management_practitioner_share:.0%}/"
                f"{item.management_ccc_share:.0%}/"
                f"{item.management_alerta_share:.0%}"
            ),
        },
        {
            "Assumption": "Device assumptions and allocation",
            "Value": (
                device if item.device_monitoring == "Off" else (
                    f"{device}; shares P/CCC/Alerta "
                    f"{item.device_practitioner_share:.0%}/"
                    f"{item.device_ccc_share:.0%}/"
                    f"{item.device_alerta_share:.0%}"
                )
            ),
        },
        {
            "Assumption": "Reimbursement reference prices",
            "Value": (
                "Management "
                + ", ".join(
                    f"{code} ${price:,.2f}"
                    for code, price in sorted(base.management_code_prices.items())
                )
                + ("; device " + ", ".join(
                    f"{code} ${price:,.2f}"
                    for code, price in sorted(base.device_code_prices.items())
                ) if item.device_monitoring == "On" else "")
            ),
        },
        {
            "Assumption": "Seed / trials / wage / candidate fee",
            "Value": (
                f"{base.random_seed} / {submitted_request.trials_per_scenario} / "
                f"${base.pca_hourly_wage:,.2f} per paid hour / ${item.fixed_fee:,.2f}"
            ),
        },
        {
            "Assumption": "Patient denominator",
            "Value": "Patients admitted in each valid trial",
        },
        {
            "Assumption": "Observed means in this published workload",
            "Value": (
                f"{item.mean_sessions_per_patient_month:,.2f} sessions/patient; "
                f"{item.mean_minutes_per_session:,.2f} minutes/session; "
                f"{item.mean_patient_session_minutes_per_patient_month:,.2f} "
                "patient-session minutes/patient-month"
                if item.mean_sessions_per_patient_month is not None
                and item.mean_minutes_per_session is not None
                and item.mean_patient_session_minutes_per_patient_month is not None
                else "Not available in this saved result"
            ),
        },
    ]
    st.dataframe(rows, hide_index=True, width="stretch")


def _render_set_inputs(
        submitted_request,
        response,
        published_base_source: str | None,
) -> PreparedArrangementView | None:
    st.caption(
        "Patient-session minutes come from simulated session durations. "
        "Per-patient values average each valid positive-patient trial's "
        "minutes-per-patient ratio."
    )
    _render_assumption_caption(response, submitted_request)
    all_arrangements = response.arrangements
    candidates = tuple(item for item in all_arrangements if not item.is_benchmark)
    if not candidates:
        st.info("No payment arrangements are available in this published run.")
        return

    workload_options = tuple(dict.fromkeys(
        (item.session_count_mode, item.session_duration_mode)
        for item in candidates
    ))
    device_options = tuple(dict.fromkeys(item.device_monitoring for item in candidates))
    management_p_options = tuple(dict.fromkeys(
        item.management_practitioner_share for item in candidates
    ))
    for key, options in (
            (MODE_FILTER_KEY, workload_options),
            (DEVICE_FILTER_KEY, device_options),
            (MANAGEMENT_PRACTITIONER_FILTER_KEY, management_p_options),
    ):
        _selection_state(key, options)

    device_p_options = _compatible_device_practitioner_options(
        candidates,
        workload_modes=set(st.session_state[MODE_FILTER_KEY]),
        device_modes=set(st.session_state[DEVICE_FILTER_KEY]),
        management_practitioner_shares=set(
            st.session_state[MANAGEMENT_PRACTITIONER_FILTER_KEY]
        ),
    )
    removed_device_shares = _selection_state(
        DEVICE_PRACTITIONER_FILTER_KEY, device_p_options
    )
    if removed_device_shares:
        removed_labels = ", ".join(
            _option_label(value) for value in removed_device_shares
        )
        st.info(
            f"Removed unavailable device practitioner filter(s): {removed_labels}. "
            "Those allocations are not present for the selected workload, device "
            "status, and management practitioner filters. To add a missing "
            "allocation, select it in Comparison Parameters and rerun the sweep."
        )

    col_a, col_b = st.columns(2, gap="small")
    with col_a:
        st.multiselect(
            "Workload modes",
            options=workload_options,
            key=MODE_FILTER_KEY,
            format_func=_option_label,
        )
        st.multiselect(
            "Management practitioner allocation",
            options=management_p_options,
            key=MANAGEMENT_PRACTITIONER_FILTER_KEY,
            format_func=_option_label,
        )
    with col_b:
        st.multiselect(
            "Device monitoring",
            options=device_options,
            key=DEVICE_FILTER_KEY,
        )
        st.multiselect(
            "Device practitioner allocation",
            options=device_p_options,
            key=DEVICE_PRACTITIONER_FILTER_KEY,
            format_func=_option_label,
        )

    minimum_ccc, minimum_alerta = _render_threshold_controls()
    selected_modes = set(st.session_state[MODE_FILTER_KEY])
    selected_devices = set(st.session_state[DEVICE_FILTER_KEY])
    selected_management_p = set(st.session_state[MANAGEMENT_PRACTITIONER_FILTER_KEY])
    selected_device_p = set(st.session_state[DEVICE_PRACTITIONER_FILTER_KEY])
    base_filtered_candidates = []
    for item in candidates:
        if (
                (item.session_count_mode, item.session_duration_mode) not in selected_modes
                or item.device_monitoring not in selected_devices
                or item.management_practitioner_share not in selected_management_p
        ):
            continue
        base_filtered_candidates.append(item)

    allocation_filtered_candidates = [
        item for item in base_filtered_candidates
        if _device_practitioner_filter_value(item) in selected_device_p
    ]
    visible_candidates = []
    for item in allocation_filtered_candidates:
        passing, evaluable = _threshold_match_count(
            item, minimum_ccc, minimum_alerta
        )
        if (minimum_ccc is not None or minimum_alerta is not None) and passing == 0:
            continue
        visible_candidates.append(item)
    benchmark_ids = {item.benchmark_id for item in visible_candidates}
    visible_benchmarks = [
        item for item in all_arrangements
        if item.is_benchmark and item.arrangement_id in benchmark_ids
    ]
    visible = tuple(_sort_arrangements((*visible_candidates, *visible_benchmarks)))
    st.caption(
        f"Showing {len(visible_candidates)} candidate arrangement(s) and "
        f"{len(visible_benchmarks)} paired benchmark(s). Threshold filters "
        "retain arrangements with at least one evaluable trial meeting the "
        "entered threshold(s)."
    )
    if not visible:
        if not base_filtered_candidates:
            st.info(
                "The requested workload, device status, or management allocation "
                "is absent from the published grid. Select the missing candidate "
                "in Comparison Parameters and rerun the sweep."
            )
        elif not allocation_filtered_candidates:
            if removed_device_shares:
                st.info(
                    "No published arrangement uses the removed device practitioner "
                    "allocation under the current filters. Select that allocation "
                    "in Comparison Parameters and rerun the sweep."
                )
            else:
                st.info(
                    "Published arrangements exist, but the device practitioner "
                    "filter excludes them. Select an available allocation or clear "
                    "that filter."
                )
        else:
            st.info(
                "Published arrangements exist, but the optional financial "
                "thresholds exclude them. Clear or lower the threshold filters."
            )
        return

    return PreparedArrangementView(
        visible_candidates=tuple(visible_candidates),
        visible_arrangements=visible,
        all_arrangements=tuple(all_arrangements),
        selected_modes=frozenset(selected_modes),
        selected_devices=frozenset(selected_devices),
        selected_management_p=frozenset(selected_management_p),
        selected_device_p=frozenset(selected_device_p),
        minimum_ccc=minimum_ccc,
        minimum_alerta=minimum_alerta,
        submitted_request=submitted_request,
        published_base_source=published_base_source,
    )


def _render_subsection_arrangements(
        request: PreparedArrangementView
):
    arrangement_options = tuple(
        item.arrangement_id for item in request.visible_arrangements
    )
    current_arrangement = st.session_state.get(ARRANGEMENT_KEY)
    if current_arrangement not in arrangement_options:
        st.session_state[ARRANGEMENT_KEY] = arrangement_options[0]
    items_by_id = {
        item.arrangement_id: item for item in request.visible_arrangements
    }
    selected_id = st.selectbox(
        "Arrangement detail",
        options=arrangement_options,
        key=ARRANGEMENT_KEY,
        format_func=lambda value: _arrangement_label(items_by_id[value]),
    )
    selected = items_by_id[selected_id]
    st.caption(
        "The displayed workload modes replace only the mode; minimum and maximum "
        "remain those in the published base request."
    )
    _render_selected_assumptions(
        selected,
        request.submitted_request,
        request.published_base_source,
    )
    _render_selected_metrics(selected)

    chart_candidates = list(request.visible_candidates)
    chart_candidate_ids = {item.arrangement_id for item in chart_candidates}
    for item in request.all_arrangements:
        if not item.is_candidate_benchmark or item.arrangement_id in chart_candidate_ids:
            continue
        if (
                (item.session_count_mode, item.session_duration_mode) not in request.selected_modes
                or item.device_monitoring not in request.selected_devices
                or item.management_practitioner_share not in request.selected_management_p
                or _device_practitioner_filter_value(item) not in request.selected_device_p
        ):
            continue
        passing, _ = _threshold_match_count(item, request.minimum_ccc, request.minimum_alerta)
        if (request.minimum_ccc is not None or request.minimum_alerta is not None) and passing == 0:
            continue
        chart_candidates.append(item)
        chart_candidate_ids.add(item.arrangement_id)

    with st.expander(
            "Receipts for CCC + Alerta Family",
            expanded=False,
    ):

        render_pca_payment_arrangement_scatter(
            tuple(chart_candidates),
            tuple(item for item in request.all_arrangements if item.is_benchmark),
            request.submitted_request,
        )

        if request.minimum_ccc is not None or request.minimum_alerta is not None:
            passing, evaluable = _threshold_match_count(
                selected, request.minimum_ccc, request.minimum_alerta
            )
            st.info(
                f"Selected arrangement: {passing} of {evaluable} evaluable trials "
                "meet all entered thresholds simultaneously."
            )

    with st.expander(
            "Alerta Family Receipts",
            expanded=False,
    ):

        st.plotly_chart(
            PcaPaymentArrangementsRenderer().render(request.visible_arrangements),
            key="pca_payment_arrangements_scatter",
            width="stretch",
            config={"displayModeBar": False},
        )

        rows = [_record(item) for item in request.visible_arrangements]
        st.dataframe(
            rows,
            hide_index=True,
            width="stretch",
            column_config={
                "Mean patient-session minutes / patient-month":
                    st.column_config.NumberColumn(format="%,.1f"),
                "Mean patients served / PCA-month":
                    st.column_config.NumberColumn(format="%,.1f"),
                "Mean total patient-session minutes / PCA-month":
                    st.column_config.NumberColumn(format="%,.1f"),
            },
        )
        st.download_button(
            "Download payment arrangement CSV",
            data=pca_payment_arrangements_csv(request.visible_arrangements),
            file_name="pca_fixed_fee_collection_share_comparison.csv",
            mime="text/csv",
            key="pca_payment_arrangements_csv_download",
            disabled=not request.visible_arrangements,
        )


def render_pca_payment_arrangements_section(
        view_model: PcaPaymentComparisonViewModel | None,
        submitted_request: PcaScenarioComparisonRequest | None,
        published_base_source: str | None = None,
) -> None:
    with st.expander(
            "Fixed Fee + Collection Share Comparison",
            expanded=False,
            key=EXPANDER_KEY,
    ):
        if view_model is None or submitted_request is None:
            st.info("Run Scenario Comparison to publish fixed-fee arrangements.")
            return

        response = view_model.response
        if not _workload_minute_summaries_available(response):
            st.info(
                "These saved results do not contain actual patient-session minute "
                "summaries. Run Scenario Comparison again to populate them."
            )
            return
            return

        prepared_view = _render_set_inputs(
            submitted_request,
            response,
            published_base_source,
        )
        if prepared_view is None:
            return

        _render_subsection_arrangements(
            request=prepared_view
        )
