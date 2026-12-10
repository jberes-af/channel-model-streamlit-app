# src/gui/streamlit/screens/pca/comparison/pca_scenario_comparison_page.py

import streamlit as st
from decimal import Decimal

from src.application.use_cases.pca.pca_analysis_dtos import PcaAnalysisRequest
from src.application.use_cases.pca.pca_analysis_use_case import validate_request
from src.gui.streamlit.screens.pca.comparison.section_pca_scenario_comparison import (
    DRAFT_COUNT_KEY,
    DRAFT_DURATION_KEY,
    MODE_COUNT_KEY,
    MODE_DURATION_KEY,
    render_pca_scenario_comparison,
)
from src.gui.streamlit.screens.session_state_keys import (
    PCA_ANALYSIS_LAST_REQUEST_KEY,
)
from src.interface_adapters.controllers.pca_analysis_controller import (
    PcaAnalysisController,
)
from src.interface_adapters.controllers.pca_scenario_comparison_controller import (
    PcaScenarioComparisonController,
)

BASE_REQUEST_KEY = "pca_scenario_comparison_base_request"
BASE_SOURCE_KEY = "pca_scenario_comparison_base_source"
BASE_REVISION_KEY = "pca_scenario_comparison_base_revision"


class PcaScenarioComparisonPage:
    def __init__(
        self,
        pca_controller: PcaAnalysisController,
        comparison_controller: PcaScenarioComparisonController,
    ) -> None:
        self._pca_controller = pca_controller
        self._comparison_controller = comparison_controller

    def render(self) -> None:
        st.title("PCA Scenario Comparison")
        default_request = self._pca_controller.prepare_default_request()
        st.session_state.setdefault(BASE_REQUEST_KEY, default_request)
        st.session_state.setdefault(BASE_SOURCE_KEY, "Configured PCA defaults")
        st.session_state.setdefault(BASE_REVISION_KEY, 0)

        last_submitted: PcaAnalysisRequest | None = st.session_state.get(
            PCA_ANALYSIS_LAST_REQUEST_KEY
        )
        default_col, submitted_col = st.columns(2, gap="small")
        with default_col:
            if st.button(
                "Use configured PCA defaults",
                key="pca_scenario_use_configured_defaults",
            ):
                st.session_state[BASE_REQUEST_KEY] = default_request
                st.session_state[BASE_SOURCE_KEY] = "Configured PCA defaults"
                st.session_state[BASE_REVISION_KEY] += 1
                self._normalize_mode_candidates(default_request)
        with submitted_col:
            if last_submitted is not None and st.button(
                "Use last submitted PCA assumptions",
                key="pca_scenario_use_last_submitted",
                help="Copies the last successfully submitted PCA request, not the current PCA widget draft.",
            ):
                validate_request(last_submitted)
                st.session_state[BASE_REQUEST_KEY] = last_submitted
                st.session_state[BASE_SOURCE_KEY] = (
                    "Last successfully submitted PCA request"
                )
                st.session_state[BASE_REVISION_KEY] += 1
                self._normalize_mode_candidates(last_submitted)

        active_request: PcaAnalysisRequest = st.session_state[BASE_REQUEST_KEY]
        source = st.session_state[BASE_SOURCE_KEY]
        st.markdown("**Active base assumptions**")
        st.caption(
            f"Source: {source}. This is a persistent snapshot for this page. "
            "Changing PCA page widgets does not silently replace it."
        )
        st.dataframe(
            _base_assumption_rows(active_request),
            hide_index=True,
            width="stretch",
        )
        render_pca_scenario_comparison(
            self._comparison_controller,
            active_request,
            base_revision=st.session_state[BASE_REVISION_KEY],
        )

    def _normalize_mode_candidates(self, request: PcaAnalysisRequest) -> None:
        settings = self._comparison_controller.settings
        _keep_valid_options(
            MODE_COUNT_KEY,
            DRAFT_COUNT_KEY,
            settings.session_count_modes,
            request.minimum_sessions_per_patient_month,
            request.maximum_sessions_per_patient_month,
        )
        _keep_valid_options(
            MODE_DURATION_KEY,
            DRAFT_DURATION_KEY,
            settings.session_duration_modes,
            request.minimum_minutes_per_session,
            request.maximum_minutes_per_session,
        )


def _keep_valid_options(
    key: str,
    draft_key: str,
    options: tuple[int | Decimal, ...],
    minimum: int | Decimal,
    maximum: int | Decimal,
) -> None:
    valid_options = tuple(
        value for value in options if minimum <= value <= maximum
    )
    selected = st.session_state.get(draft_key, st.session_state.get(key, valid_options))
    normalized = tuple(value for value in selected if value in valid_options)
    normalized = normalized or valid_options
    st.session_state[draft_key] = normalized
    st.session_state[key] = list(normalized)


def _base_assumption_rows(request: PcaAnalysisRequest) -> list[dict[str, str]]:
    paid_hours = request.weekly_paid_hours * request.weeks_per_month
    paid_minutes = paid_hours * 60
    productive_minutes = paid_minutes * request.productive_time_fraction
    coordination_minutes = paid_minutes * request.coordination_time_fraction
    available_minutes = productive_minutes - coordination_minutes
    return [
        {"Assumption": "PCA time budget", "Value": f"{request.weekly_paid_hours:g} hours/week × {request.weeks_per_month:g} weeks = {paid_hours:g} paid hours / modeled month"},
        {"Assumption": "Available patient-session time", "Value": f"{available_minutes:g} minutes ({paid_minutes:g} paid minutes)"},
        {"Assumption": "Productive / coordination time", "Value": f"{request.productive_time_fraction:.0%} / {request.coordination_time_fraction:.0%} of paid time"},
        {"Assumption": "Sessions per patient-month", "Value": f"{request.minimum_sessions_per_patient_month}–{request.maximum_sessions_per_patient_month} (mode {request.mode_sessions_per_patient_month})"},
        {"Assumption": "Minutes per session", "Value": f"{request.minimum_minutes_per_session:g}–{request.maximum_minutes_per_session:g} (mode {request.mode_minutes_per_session:g})"},
        {"Assumption": "Seed / primary trial count", "Value": f"{request.random_seed} / {request.simulation_trials}"},
        {"Assumption": "Proposed CCC fee / PCA wage", "Value": f"${request.bundled_fee_per_patient_month:,.2f} / ${request.pca_hourly_wage:,.2f} per hour"},
        {"Assumption": "Management allocation (Practitioner / CCC / AF)", "Value": _share_text(request.practitioner_collection_share, request.ccc_collection_share)},
        {"Assumption": "Management eligibility / live interaction / collection realization", "Value": f"{request.management_service_eligibility:.0%} / {request.qualifying_live_interaction_eligibility:.0%} / {request.collection_realization:.0%}"},
        {"Assumption": "Qualifying management-time share", "Value": f"{request.qualifying_management_time_share:.0%} of patient-session time"},
        {"Assumption": "Device scenario", "Value": _device_text(request)},
    ]


def _share_text(practitioner: Decimal, ccc: Decimal) -> str:
    alerta = 1 - practitioner - ccc
    return f"{practitioner:.0%} / {ccc:.0%} / {alerta:.0%} of management collections"


def _device_text(request: PcaAnalysisRequest) -> str:
    if not request.include_device_service_scenario:
        return "Excluded in base request; comparison device-on variants use configured assumptions"
    weights = ", ".join(f"{weight:.0%}" for weight in request.device_day_band_weights)
    alerta = 1 - request.practitioner_device_collection_share - request.ccc_device_collection_share
    return (
        f"Included; 0–1 / 2–15 / 16–30 day weights {weights}; "
        f"eligibility {request.device_service_eligibility:.0%}; "
        "Practitioner / CCC / AF shares "
        f"{request.practitioner_device_collection_share:.0%} / "
        f"{request.ccc_device_collection_share:.0%} / {alerta:.0%}"
    )
