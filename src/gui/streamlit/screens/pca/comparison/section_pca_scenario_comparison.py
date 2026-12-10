# src/gui/streamlit/screens/pca/comparison/section_pca_scenario_comparison.py

from __future__ import annotations

import csv
from decimal import Decimal
from io import StringIO

import pandas as pd
import streamlit as st

from src.application.use_cases.pca.pca_analysis_dtos import PcaAnalysisRequest
from src.gui.streamlit.screens.pca.comparison.pca_scenario_dashboard import (
    render_pca_scenario_dashboard,
)
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonRequest,
    PcaScenarioResult,
)
from src.interface_adapters.controllers.pca_scenario_comparison_controller import (
    PcaScenarioComparisonController,
)
from src.interface_adapters.view_models.pca_scenario_comparison_view_model import (
    PcaScenarioComparisonViewModel,
)

REQUEST_KEY = "pca_scenario_comparison_last_request"
RESULT_KEY = "pca_scenario_comparison_last_result"
DRAFT_REQUEST_KEY = "pca_scenario_comparison_draft_request"
SUBMITTED_BASE_REVISION_KEY = "pca_scenario_comparison_submitted_base_revision"
MODE_COUNT_KEY = "pca_scenario_count_modes"
MODE_DURATION_KEY = "pca_scenario_duration_modes"
DEVICE_MODE_KEY = "pca_scenario_device_modes"
MANAGEMENT_SPLIT_KEY = "pca_scenario_management_splits"
DEVICE_SPLIT_KEY = "pca_scenario_device_splits"
DRAFT_COUNT_KEY = "pca_scenario_draft_count_modes"
DRAFT_DURATION_KEY = "pca_scenario_draft_duration_modes"
DRAFT_DEVICE_MODE_KEY = "pca_scenario_draft_device_modes"
DRAFT_MANAGEMENT_SPLIT_KEY = "pca_scenario_draft_management_splits"
DRAFT_DEVICE_SPLIT_KEY = "pca_scenario_draft_device_splits"


def render_pca_scenario_comparison(
    controller: PcaScenarioComparisonController,
    base_request: PcaAnalysisRequest | None,
    *,
    base_revision: int = 0,
) -> None:
    if base_request is None:
        st.info("A valid base PCA request is required to prepare a comparison.")
        _render_saved_result(None, base_revision)
        return

    settings = controller.settings
    default_count_modes = tuple(
        value for value in settings.session_count_modes
        if base_request.minimum_sessions_per_patient_month
        <= value <= base_request.maximum_sessions_per_patient_month
    )
    default_duration_modes = tuple(
        value for value in settings.session_duration_modes
        if base_request.minimum_minutes_per_session
        <= value <= base_request.maximum_minutes_per_session
    )
    _initialize_selection(MODE_COUNT_KEY, DRAFT_COUNT_KEY, default_count_modes)
    _initialize_selection(MODE_DURATION_KEY, DRAFT_DURATION_KEY, default_duration_modes)
    _initialize_selection(
        DEVICE_MODE_KEY, DRAFT_DEVICE_MODE_KEY, settings.default_device_modes
    )
    _initialize_selection(
        MANAGEMENT_SPLIT_KEY,
        DRAFT_MANAGEMENT_SPLIT_KEY,
        settings.management_allocations_pct,
    )
    _initialize_selection(
        DEVICE_SPLIT_KEY,
        DRAFT_DEVICE_SPLIT_KEY,
        settings.device_allocations_pct,
    )
    selected_count_modes = st.multiselect(
        "Mode for patient sessions per month",
        options=settings.session_count_modes,
        key=MODE_COUNT_KEY,
        on_change=_store_selection,
        args=(MODE_COUNT_KEY, DRAFT_COUNT_KEY),
    )
    selected_duration_modes = st.multiselect(
        "Mode for minutes per session",
        options=settings.session_duration_modes,
        key=MODE_DURATION_KEY,
        on_change=_store_selection,
        args=(MODE_DURATION_KEY, DRAFT_DURATION_KEY),
        format_func=lambda value: f"{value:g} minutes",
    )
    selected_device_modes = st.multiselect(
        "Device monitoring scenario",
        options=settings.device_mode_candidates,
        key=DEVICE_MODE_KEY,
        on_change=_store_selection,
        args=(DEVICE_MODE_KEY, DRAFT_DEVICE_MODE_KEY),
        format_func=lambda value: {
            "off": "Off",
            "on": "On",
            "both": "Off and on",
        }[value],
    )
    first, second = st.columns(2, gap="small")
    with first:
        selected_management = st.multiselect(
            "Management allocation candidates",
            options=settings.management_allocations_pct,
            key=MANAGEMENT_SPLIT_KEY,
            on_change=_store_selection,
            args=(MANAGEMENT_SPLIT_KEY, DRAFT_MANAGEMENT_SPLIT_KEY),
            format_func=_allocation_label,
            help="Practitioner and CCC shares of total management collections; Alerta Family receives the remainder.",
        )
    with second:
        selected_device = st.multiselect(
            "Device allocation candidates",
            options=settings.device_allocations_pct,
            key=DEVICE_SPLIT_KEY,
            on_change=_store_selection,
            args=(DEVICE_SPLIT_KEY, DRAFT_DEVICE_SPLIT_KEY),
            format_func=_allocation_label,
            help="Practitioner and CCC shares of total device-service collections; Alerta Family receives the remainder.",
        )

    scenario_weights = (
        base_request.device_day_band_weights
        if base_request.include_device_service_scenario
        else settings.device_day_band_weights
    )
    scenario_eligibility = (
        base_request.device_service_eligibility
        if base_request.include_device_service_scenario
        else settings.device_service_eligibility
    )
    st.caption(
        "Allocation pairs are candidate shares of each component’s total collections. "
        "Device-on variants use the submitted device assumptions when monitoring is "
        "included in the selected base request; otherwise they use the configured "
        "provisional scenario: weights "
        f"{', '.join(str(value) for value in scenario_weights)} and eligibility "
        f"{scenario_eligibility:.0%}."
    )

    comparison_request: PcaScenarioComparisonRequest | None = None
    error: str | None = None
    try:
        comparison_request = controller.prepare_request(
            base_request,
            session_count_modes=tuple(selected_count_modes),
            session_duration_modes=tuple(selected_duration_modes),
            device_mode_candidates=tuple(selected_device_modes),
            management_allocations_pct=tuple(selected_management),
            device_allocations_pct=tuple(selected_device),
            device_day_band_weights=scenario_weights,
            device_service_eligibility=scenario_eligibility,
        )
        scenario_count = controller.count_scenarios(comparison_request)
        if scenario_count > settings.maximum_scenarios:
            error = (
                f"The selected grid contains {scenario_count} scenarios; "
                f"the configured maximum is {settings.maximum_scenarios}. "
                "Reduce the selected candidates before running."
            )
    except (ValueError, ArithmeticError) as exc:
        scenario_count = 0
        error = str(exc)
    st.session_state[DRAFT_REQUEST_KEY] = comparison_request

    if comparison_request is not None:
        st.caption(
            f"{scenario_count} scenarios · {settings.trials_per_scenario} trials each · "
            f"maximum {settings.maximum_scenarios}. Fee basis: admitted patients per trial."
        )
    if error:
        st.error(error)

    clicked = st.button(
        "Run Scenario Comparison",
        type="primary",
        disabled=(comparison_request is None or bool(error) or scenario_count == 0),
        key="pca_run_scenario_comparison",
    )
    if clicked and comparison_request is not None:
        try:
            result = controller.compare(comparison_request)
        except (ValueError, ArithmeticError) as exc:
            st.error(str(exc))
        else:
            st.session_state[REQUEST_KEY] = comparison_request
            st.session_state[RESULT_KEY] = result
            st.session_state[SUBMITTED_BASE_REVISION_KEY] = base_revision

    _render_saved_result(comparison_request, base_revision)


def _render_saved_result(
    current_request: PcaScenarioComparisonRequest | None,
    current_base_revision: int,
) -> None:
    saved: PcaScenarioComparisonViewModel | None = st.session_state.get(RESULT_KEY)
    saved_request = st.session_state.get(REQUEST_KEY)
    if saved is None:
        return
    if (
        saved_request != current_request
        or st.session_state.get(SUBMITTED_BASE_REVISION_KEY) != current_base_revision
    ):
        st.warning("Scenario comparison is stale. Run it again to use current assumptions.")
    if saved_request is not None:
        render_pca_scenario_dashboard(saved, saved_request)
    response = saved.response
    st.markdown("**Funding ranking**")
    st.caption(
        f"Seed {response.random_seed}; {response.trials_per_scenario} trials per scenario. "
        f"Fee: ${response.fee_per_patient_month:,.2f} per admitted patient-month. "
        "Coverage is the share of valid, positive-patient trials where assigned CCC "
        "management plus device receipts meet the fee."
    )
    st.caption(
        "A higher CCC allocation can improve fee coverage without increasing total "
        "collections. Total modeled collections and Alerta Family receipts are shown below."
    )
    records = [_scenario_record(item) for item in response.scenarios]
    st.dataframe(pd.DataFrame(records), hide_index=True, width="stretch")
    csv_buffer = StringIO()
    if records:
        writer = csv.DictWriter(csv_buffer, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    st.download_button(
        "Download scenario comparison CSV",
        data=csv_buffer.getvalue(),
        file_name="pca_scenario_comparison.csv",
        mime="text/csv",
        key="pca_scenario_comparison_csv",
        disabled=not records,
    )


def _scenario_record(result: PcaScenarioResult) -> dict[str, object]:
    summary = result.ccc_funding_per_patient_summary
    surplus = result.funding_surplus_per_patient_summary
    return {
        "Session count mode": result.session_count_mode,
        "Session duration mode (minutes)": str(result.session_duration_mode),
        "Device monitoring": result.device_monitoring,
        "Management practitioner share (%)": _percent(result.management_allocation.practitioner_share),
        "Management CCC share (%)": _percent(result.management_allocation.ccc_share),
        "Management Alerta share (%)": _percent(result.management_allocation.alerta_share),
        "Device practitioner share (%)": _percent(result.device_allocation.practitioner_share) if result.device_allocation else 0,
        "Device CCC share (%)": _percent(result.device_allocation.ccc_share) if result.device_allocation else 0,
        "Device Alerta share (%)": _percent(result.device_allocation.alerta_share) if result.device_allocation else 0,
        "Mean patients served per PCA-month": _decimal(result.mean_patients_served),
        "Valid trials": result.valid_trial_count,
        "Incomplete trials": result.incomplete_trial_count,
        "Zero-patient trials excluded": result.zero_patient_trial_count,
        "Evaluable trials": result.evaluable_trial_count,
        "Fee coverage frequency (%)": _percent(result.fee_coverage_fraction),
        "CCC funding per patient P10 ($)": _decimal(summary.p10 if summary else None),
        "CCC funding per patient median ($)": _decimal(summary.median if summary else None),
        "CCC funding per patient P90 ($)": _decimal(summary.p90 if summary else None),
        "Funding surplus or gap per patient mean ($)": _decimal(result.mean_funding_surplus_per_patient),
        "Funding surplus or gap per patient P10 ($)": _decimal(surplus.p10 if surplus else None),
        "Funding surplus or gap per patient P90 ($)": _decimal(surplus.p90 if surplus else None),
        "CCC management receipts per patient mean ($)": _decimal(result.ccc_management_receipts_per_patient_mean),
        "CCC device receipts per patient mean ($)": _decimal(result.ccc_device_receipts_per_patient_mean),
        "Management collections per patient mean ($)": _decimal(result.management_collections_per_patient_mean),
        "Device collections per patient mean ($)": _decimal(result.device_collections_per_patient_mean),
        "Combined collections per patient mean ($)": _decimal(result.combined_collections_per_patient_mean),
        "Combined collections per trial mean ($)": _decimal(result.combined_collections_mean),
        "Alerta receipts per patient mean ($)": _decimal(result.alerta_receipts_per_patient_mean),
    }


def _allocation_label(value: tuple[int, int]) -> str:
    practitioner, ccc = value
    return f"P {practitioner}% · CCC {ccc}% · AF {100 - practitioner - ccc}%"


def _initialize_selection(
    widget_key: str,
    draft_key: str,
    defaults: tuple[object, ...],
) -> None:
    state = st.session_state
    state.setdefault(draft_key, tuple(defaults))
    if widget_key not in state:
        state[widget_key] = list(state[draft_key])


def _store_selection(widget_key: str, draft_key: str) -> None:
    st.session_state[draft_key] = tuple(st.session_state[widget_key])


def _percent(value: Decimal | None) -> Decimal | None:
    return value * Decimal(100) if value is not None else None


def _decimal(value: Decimal | None) -> Decimal | None:
    return value
