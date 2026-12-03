# src/gui/streamlit/screens/partnership/partnership_model_page.py

import streamlit as st

# --- APPLICATION

from src.application.use_cases.partnership.partnership_model_dtos import (
    PartnershipModelRequest,
)

# --- GUI

from src.gui.streamlit.screens.partnership.section_assumptions import (
    PartnershipAssumptionsFormData,
    render_assumptions_section,
)
from src.gui.streamlit.screens.partnership.results.section_results import (
    render_results_section,
)
from src.gui.streamlit.screens.partnership.section_sources import (
    render_sources_and_limitations_section
)
from src.gui.streamlit.state.session_view_model_holder import (
    SessionViewModelHolder
)
from src.interface_adapters.controllers.partnership_model_controller import (
    PartnershipModelController,
)
from src.gui.streamlit.screens.session_state_keys import (
    PARTNERSHIP_MODEL_LAST_REQUEST_KEY
)


class PartnershipModelPage:

    def __init__(
            self,
            controller: PartnershipModelController,
            view_model_holder: SessionViewModelHolder,
    ):
        self.controller = controller
        self.view_model_holder = view_model_holder

    def render(self) -> None:
        st.title("Partnership Model")
        st.caption("AF–CCC RTM economic allocation scenario")

        assumptions: PartnershipAssumptionsFormData = (
            render_assumptions_section()
        )

        request: PartnershipModelRequest | None = None
        errors: list[str] = []
        try:
            if any(
                    band.weight < 0
                    for band in assumptions.management_bands + assumptions.device_day_bands
            ):
                raise ValueError(
                    "Band weights exceed 100%; reduce editable weights."
                )
            request = PartnershipModelRequest(
                year=2026,
                initial_active_customers=assumptions.initial_active_customers,
                new_activations_per_month=assumptions.new_activations_per_month,
                monthly_retention=assumptions.monthly_retention,
                horizon_months=assumptions.horizon_months,
                initial_equipment_already_deployed=(
                    assumptions.initial_equipment_already_deployed
                ),
                practitioner_retention=assumptions.practitioner_retention,
                collection_realization=assumptions.collection_realization,
                ccc_fee_per_active_patient_month=(
                    assumptions.ccc_fee_per_active_patient_month
                ),
                management_bands=assumptions.management_bands,
                device_day_bands=assumptions.device_day_bands,
                management_eligibility=assumptions.management_eligibility,
                interaction_probability=assumptions.interaction_probability,
                device_eligibility=assumptions.device_eligibility,
                code_prices=assumptions.code_prices,
                af_cloud_cost=assumptions.af_cloud_cost,
                af_connectivity_cost=assumptions.af_connectivity_cost,
                af_analytics_cost=assumptions.af_analytics_cost,
                af_technical_support_cost=assumptions.af_technical_support_cost,
                af_maintenance_allowance=assumptions.af_maintenance_allowance,
                af_fixed_monthly_overhead=assumptions.af_fixed_monthly_overhead,
                hardware_cost_per_activation=assumptions.hardware_cost_per_activation,
                shipping_cost_per_activation=assumptions.shipping_cost_per_activation,
                provisioning_cost_per_activation=assumptions.provisioning_cost_per_activation,
                activation_cost_per_activation=assumptions.activation_cost_per_activation,
                installation_cost_per_activation=assumptions.installation_cost_per_activation,
                recovery_months=assumptions.recovery_months,
                ccc_costs=assumptions.ccc_costs,
            )

        except Exception as exc:
            errors.append(str(exc))

        if request is not None:

            from src.application.use_cases.partnership. \
                calculate_partnership_model_service import (
                validate_request
            )

            try:
                validate_request(request)

            except ValueError as exc:
                errors.append(str(exc))

        for err in errors:
            st.error(err)

        old_request = st.session_state.get(PARTNERSHIP_MODEL_LAST_REQUEST_KEY)

        stale = (old_request != request)

        st.write("")

        clicked, stale = self._render_button_run_model(
            stale=stale,
            request=request,
            errors=errors,
        )

        vm = self.view_model_holder.get()

        if vm is not None and stale:
            st.warning("Showing the last successful result; draft assumptions have changed.")

        render_results_section(vm)

        st.write("")

        render_sources_and_limitations_section()

    def _render_button_run_model(
            self,
            stale: bool,
            request: PartnershipModelRequest,
            errors: list[str],
    ) -> tuple[bool, bool]:

        st.html(
            """
            <style>
            .st-key-pm_run button p {
                font-size: 1.25rem;
                font-weight: 600;
            }
            </style>
            """
        )
        clicked: bool = st.button(
            "Run Model",
            type="primary",
            disabled=request is None or bool(errors),
            key="pm_run",
        )

        if clicked:
            try:
                self.controller.calculate(request)
                st.session_state[PARTNERSHIP_MODEL_LAST_REQUEST_KEY] = request
                stale = False
            except (ValueError, ArithmeticError) as exc:
                st.error(str(exc))
                stale = True

        return clicked, stale
