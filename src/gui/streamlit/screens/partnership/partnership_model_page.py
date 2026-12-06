# src/gui/streamlit/screens/partnership/partnership_model_page.py

import streamlit as st

# --- APPLICATION

from src.application.use_cases.partnership.partnership_model_dtos import (
    PartnershipModelRequest,
)

from src.application.use_cases.partnership.calculate_partnership_model_service import (
    validate_request,
)

# --- GUI

from src.gui.streamlit.screens.partnership.section_partner_inputs import (
    PartnershipAssumptionsFormData,
    render_partner_inputs_section,
)
from src.gui.streamlit.screens.partnership.results.section_partner_results import (
    render_results_section,
)
from src.gui.streamlit.screens.partnership.section_partner_references import (
    render_sources_and_limitations_section
)
from src.gui.streamlit.state.session_view_model_holder import (
    SessionViewModelHolder
)
from src.interface_adapters.controllers.partnership_model_controller import (
    PartnershipModelController,
)
from src.interface_adapters.view_models.partnership_model_view_models import (
    PartnershipModelViewModel,
)
from src.gui.streamlit.screens.session_state_keys import (
    PARTNERSHIP_MODEL_LAST_REQUEST_KEY
)


class PartnershipModelPage:

    def __init__(
            self,
            controller: PartnershipModelController,
            view_model_holder: SessionViewModelHolder[PartnershipModelViewModel],
    ):
        self.controller = controller
        self.view_model_holder = view_model_holder

    def render(self) -> None:
        st.title(":material/handshake: Partnership Model")
        st.caption("AF–CCC RTM economic allocation scenario")

        assumptions: PartnershipAssumptionsFormData = (
            render_partner_inputs_section()
        )

        request: PartnershipModelRequest | None
        errors: list[str]

        request, errors = self._build_run_model_use_case_request(
            assumptions=assumptions,
        )

        for err in errors:
            st.error(err)

        old_request = st.session_state.get(PARTNERSHIP_MODEL_LAST_REQUEST_KEY)

        stale = (old_request != request)

        clicked, stale = self._render_button_run_model(
            stale=stale,
            request=request,
            errors=errors,
        )

        vm = self.view_model_holder.get()

        if vm is not None and stale:
            st.warning(
                "Showing the last successful result; assumptions have changed.")

        render_results_section(vm)

        st.write("")

        render_sources_and_limitations_section()

    @staticmethod
    def _build_run_model_use_case_request(
            assumptions: PartnershipAssumptionsFormData,
    ) -> tuple[PartnershipModelRequest | None, list[str]]:
        request = PartnershipModelRequest(
            year=2026,
            initial_active_customers=assumptions.initial_active_customers,
            new_activations_per_month=assumptions.new_activations_per_month,
            monthly_retention=assumptions.monthly_retention,
            horizon_months=assumptions.horizon_months,
            initial_equipment_already_deployed=(
                assumptions.initial_equipment_already_deployed
            ),
            practitioner_share_of_rtm_collections=(
                assumptions.practitioner_share_of_rtm_collections
            ),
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

        try:
            validate_request(request)
        except ValueError as exc:
            return None, [str(exc)]

        return request, []

    def _render_button_run_model(
            self,
            stale: bool,
            request: PartnershipModelRequest | None,
            errors: list[str]
    ) -> tuple[bool, bool]:

        st.write("")
        st.write("")

        st.html(
            """
            <style>
            .st-key-pm_run_model button p {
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
            key="pm_run_model",
        )

        if clicked and request is not None and not errors:
            try:
                self.controller.calculate(request)
                st.session_state[PARTNERSHIP_MODEL_LAST_REQUEST_KEY] = request
                stale = False
            except (ValueError, ArithmeticError) as exc:
                st.error(str(exc))
                stale = True

        st.write("")
        st.write("")

        return clicked, stale
