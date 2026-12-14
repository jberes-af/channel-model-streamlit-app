# src/gui/streamlit/screens/pca_model/pca_comparison/page_pca_comparison.py

import streamlit as st
from decimal import Decimal

# --- APPLICATION

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisRequest
)
from src.application.use_cases.pca.pca_analysis_use_case import (
    validate_request
)

# --- GUI

from src.gui.streamlit.state.session_view_model_holder import (
    SessionViewModelHolder,
)
from src.gui.streamlit.screens.pca_comparison.input_section_parameters_pca_comparison import (
    DRAFT_COUNT_KEY,
    DRAFT_DURATION_KEY,
    MODE_COUNT_KEY,
    MODE_DURATION_KEY,
    render_pca_scenario_comparison,
    PreparedComparison,
)
from src.gui.streamlit.screens.session_state_keys import (
    PCA_ANALYSIS_LAST_REQUEST_KEY,
)
from src.gui.streamlit.screens.pca_shared.utils_pca_format import (
    _format_expander_pca_comparison_base_assumptions,
    _format_expander_pca_comparison_input_parameters,
    _format_expander_pca_comparison_model_inputs_config,
)
from src.gui.streamlit.screens.pca_comparison.run_pca_comparison_run_comparison import (
    render_run_comparison_button,
    render_saved_result,
)
from src.gui.streamlit.screens.pca_comparison.input_section_parameters_pca_comparison import (
    REQUEST_KEY as PUBLISHED_COMPARISON_REQUEST_KEY,
    RESULT_KEY as PUBLISHED_COMPARISON_RESULT_KEY,
    SUBMITTED_BASE_SOURCE_KEY,
)
from src.gui.streamlit.screens.pca_comparison.results_section_pca_run_scenario_validation import (
    render_pca_run_scenario_validation_section,
)
from src.gui.streamlit.screens.pca_comparison.arrangements.section_pca_payment import (
    render_pca_payment_arrangements_section,
)

# --- INTERFACE ADAPTERS

from src.interface_adapters.presenters.pca_run_scenario_validation_presenter import (
    PcaRunScenarioValidationPresenter,
)
from src.interface_adapters.view_models.pca_analysis_view_model import (
    PcaAnalysisViewModel,
)
from src.interface_adapters.controllers.pca_analysis_controller import (
    PcaAnalysisController, )
from src.interface_adapters.controllers.pca_scenario_comparison_controller import (
    PcaScenarioComparisonController,
)

BASE_REQUEST_KEY = "pca_scenario_comparison_base_request"
BASE_SOURCE_KEY = "pca_scenario_comparison_base_source"
BASE_REVISION_KEY = "pca_scenario_comparison_base_revision"
BASE_SOURCE_SELECTION_KEY = "pca_scenario_comparison_base_source_selection"
CONFIGURED_SOURCE_OPTION = "configured"
LAST_SUBMITTED_SOURCE_OPTION = "last_submitted"


def _keep_valid_options(
        key: str,
        draft_key: str,
        options: tuple[int | Decimal, ...],
        minimum: int | Decimal,
        maximum: int | Decimal,
) -> None:
    valid_options = tuple(value for value in options
                          if minimum <= value <= maximum)
    selected = st.session_state.get(
        draft_key, st.session_state.get(key, valid_options))
    normalized = tuple(value for value in selected
                       if value in valid_options)
    normalized = normalized or valid_options
    st.session_state[draft_key] = normalized
    st.session_state[key] = list(normalized)


def _base_assumption_rows(
        request: PcaAnalysisRequest) -> list[dict[str, str]]:
    paid_hours = request.weekly_paid_hours * request.weeks_per_month
    paid_minutes = paid_hours * 60
    productive_minutes = paid_minutes * request.productive_time_fraction
    coordination_minutes = paid_minutes * request.coordination_time_fraction
    available_minutes = productive_minutes - coordination_minutes
    return [
        {
            "Assumption":
                "PCA time budget",
            "Value":
                f"{request.weekly_paid_hours:g} hours/week "
                f"× {request.weeks_per_month:g} weeks "
                f"= {paid_hours:g} paid hours / modeled month"
        },
        {
            "Assumption":
                "Available patient-session time",
            "Value":
                f"{available_minutes:g} minutes ({paid_minutes:g} paid minutes)"
        },
        {
            "Assumption":
                "Productive / coordination time",
            "Value":
                f"{request.productive_time_fraction:.0%} "
                f"/ {request.coordination_time_fraction:.0%} of paid time"
        },
        {
            "Assumption":
                "Sessions per patient-month",
            "Value":
                f"{request.minimum_sessions_per_patient_month}"
                f"–{request.maximum_sessions_per_patient_month} "
                f"(mode {request.mode_sessions_per_patient_month})"
        },
        {
            "Assumption":
                "Minutes per session",
            "Value":
                f"{request.minimum_minutes_per_session:g}"
                f"–{request.maximum_minutes_per_session:g} "
                f"(mode {request.mode_minutes_per_session:g})"
        },
        {
            "Assumption": "Seed / primary trial count",
            "Value": f"{request.random_seed} "
                     f"/ {request.simulation_trials}"
        },
        {
            "Assumption":
                "Proposed CCC fee / PCA wage",
            "Value":
                f"${request.bundled_fee_per_patient_month:,.2f} "
                f"/ ${request.pca_hourly_wage:,.2f} per hour"
        },
        {
            "Assumption":
                "Management allocation (Practitioner / CCC / AF)",
            "Value":
                _share_text(request.practitioner_collection_share,
                            request.ccc_collection_share)
        },
        {
            "Assumption":
                "Management eligibility / live interaction / collection realization",
            "Value":
                f"{request.management_service_eligibility:.0%} "
                f"/ {request.qualifying_live_interaction_eligibility:.0%} "
                f"/ {request.collection_realization:.0%}"
        },
        {
            "Assumption":
                "Qualifying management-time share",
            "Value":
                f"{request.qualifying_management_time_share:.0%} "
                f"of patient-session time"
        },
        {
            "Assumption": "Device scenario",
            "Value": _device_text(request)
        },
    ]


def _share_text(practitioner: Decimal, ccc: Decimal) -> str:
    alerta = 1 - practitioner - ccc
    return (f"{practitioner:.0%} / {ccc:.0%} / {alerta:.0%} "
            f"of management collections")


def _device_text(request: PcaAnalysisRequest) -> str:
    if not request.include_device_service_scenario:
        return ("Excluded in base request; "
                "pca_comparison device-on variants use "
                "configured assumptions")

    weights = ", ".join(f"{weight:.0%}"
                        for weight in request.device_day_band_weights)
    alerta = (1 - request.practitioner_device_collection_share -
              request.ccc_device_collection_share)

    return (f"Included; 0–1 / 2–15 / 16–30 day weights {weights}; "
            f"eligibility {request.device_service_eligibility:.0%}; "
            "Practitioner / CCC / AF shares "
            f"{request.practitioner_device_collection_share:.0%} / "
            f"{request.ccc_device_collection_share:.0%} / {alerta:.0%}")


class PcaScenarioComparisonPage:

    def __init__(
            self,
            pca_controller: PcaAnalysisController,
            comparison_controller: PcaScenarioComparisonController,
            pca_view_model_holder: SessionViewModelHolder[PcaAnalysisViewModel],
    ) -> None:
        self._pca_controller = pca_controller
        self._comparison_controller = comparison_controller
        self._pca_view_model_holder = pca_view_model_holder

    def render(self) -> None:
        st.title("PCA Scenario Comparison")

        # --- INPUTS

        st.markdown("### Inputs")

        active_request, source = self._render_base_source_selector()

        self._render_base_assumptions_section(source, active_request)

        prepared = self._render_input_parameters_section(active_request)

        # --- RUN COMPARISON ALGORITHM

        render_run_comparison_button(
            comparison_request=prepared.comparison_request,
            error=prepared.error,
            scenario_count=prepared.scenario_count,
            controller=self._comparison_controller,
            base_revision=prepared.base_revision,
            base_source=source,
        )

        # --- OUTPUTS

        render_saved_result(
            current_request=prepared.comparison_request,
            current_base_revision=prepared.base_revision,
        )
        saved_comparison = st.session_state.get(PUBLISHED_COMPARISON_RESULT_KEY)

        saved_request = st.session_state.get(PUBLISHED_COMPARISON_REQUEST_KEY)

        render_pca_payment_arrangements_section(
            getattr(saved_comparison, "payment_comparison", None),
            saved_request,
            st.session_state.get(SUBMITTED_BASE_SOURCE_KEY),
        )

        self._render_validation_check()

    def _render_validation_check(self) -> None:
        pca_request = st.session_state.get(PCA_ANALYSIS_LAST_REQUEST_KEY)
        pca_view_model = self._pca_view_model_holder.get()
        comparison_request = st.session_state.get(
            PUBLISHED_COMPARISON_REQUEST_KEY
        )
        comparison_view_model = st.session_state.get(
            PUBLISHED_COMPARISON_RESULT_KEY
        )
        validation_view_model = PcaRunScenarioValidationPresenter().present(
            pca_request=pca_request,
            pca_view_model=pca_view_model,
            comparison_request=comparison_request,
            comparison_view_model=comparison_view_model,
        )
        render_pca_run_scenario_validation_section(validation_view_model)

    def _render_base_source_selector(
            self,
    ) -> tuple[PcaAnalysisRequest, str]:
        default_request = self._pca_controller.prepare_default_request()

        st.session_state.setdefault(BASE_REQUEST_KEY, default_request)
        st.session_state.setdefault(
            BASE_SOURCE_KEY,
            "Configured PCA Defaults",
        )
        st.session_state.setdefault(BASE_REVISION_KEY, 0)
        st.session_state.setdefault(
            BASE_SOURCE_SELECTION_KEY,
            CONFIGURED_SOURCE_OPTION,
        )

        last_submitted: PcaAnalysisRequest | None = st.session_state.get(
            PCA_ANALYSIS_LAST_REQUEST_KEY
        )

        options = [CONFIGURED_SOURCE_OPTION]
        if last_submitted is not None:
            options.append(LAST_SUBMITTED_SOURCE_OPTION)

        if st.session_state[BASE_SOURCE_SELECTION_KEY] not in options:
            st.session_state[BASE_SOURCE_SELECTION_KEY] = CONFIGURED_SOURCE_OPTION
            self._apply_base_source_selection(
                default_request,
                last_submitted,
            )

        _format_expander_pca_comparison_model_inputs_config()

        with st.expander(
                "PCA Model Inputs Configuration",
                expanded=True,
                key="pca_model-compare-inputs-config-expander",
        ):
            st.markdown("##### Select Configuration")

            st.radio(
                "Configuration source",
                options=options,
                format_func=self._format_base_source_option,
                horizontal=False,
                key=BASE_SOURCE_SELECTION_KEY,
                on_change=self._apply_base_source_selection,
                args=(default_request, last_submitted),
                label_visibility="collapsed",
            )

        active_request: PcaAnalysisRequest = st.session_state[BASE_REQUEST_KEY]
        source: str = st.session_state[BASE_SOURCE_KEY]
        return active_request, source

    @staticmethod
    def _render_base_assumptions_section(
            # self,
            source,
            active_request: PcaAnalysisRequest,
    ):

        _format_expander_pca_comparison_base_assumptions()
        with st.expander(
                "Active Base Assumptions",
                expanded=False,
                key="pca_model-compare-base-assumptions-expander",
        ):
            # st.markdown("**Active Base Assumptions**")
            st.caption(
                f"Source: {source}. This is a persistent snapshot for this page. "
                "Changing PCA page widgets does not silently replace it.")
            st.dataframe(
                _base_assumption_rows(active_request),
                hide_index=True,
                width="stretch",
            )

    def _render_input_parameters_section(
            self,
            active_request: PcaAnalysisRequest,
    ) -> PreparedComparison:
        _format_expander_pca_comparison_input_parameters()
        with st.expander(
                "Comparison Parameters",
                expanded=False,
                key="pca_model-compare-input-parameters-expander",
        ):
            return render_pca_scenario_comparison(
                self._comparison_controller,
                active_request,
                base_revision=st.session_state[BASE_REVISION_KEY],
            )

    def _normalize_mode_candidates(
            self,
            request: PcaAnalysisRequest,
    ) -> None:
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

    @staticmethod
    def _format_base_source_option(option: str) -> str:

        labels = {
            CONFIGURED_SOURCE_OPTION: "Use Defaults",
            LAST_SUBMITTED_SOURCE_OPTION: "Use Last Submitted Run",
        }
        return labels[option]

    def _apply_base_source_selection(
            self,
            default_request: PcaAnalysisRequest,
            last_submitted: PcaAnalysisRequest | None,
    ) -> None:
        selected_source = st.session_state[BASE_SOURCE_SELECTION_KEY]

        if selected_source == CONFIGURED_SOURCE_OPTION:
            request = default_request
            source = "Configured PCA defaults"
        elif last_submitted is not None:
            validate_request(last_submitted)
            request = last_submitted
            source = "Last successfully submitted PCA request"
        else:
            return

        previous_request = st.session_state[BASE_REQUEST_KEY]
        previous_source = st.session_state[BASE_SOURCE_KEY]
        st.session_state[BASE_REQUEST_KEY] = request
        st.session_state[BASE_SOURCE_KEY] = source

        if previous_request != request or previous_source != source:
            st.session_state[BASE_REVISION_KEY] += 1
            self._normalize_mode_candidates(request)
