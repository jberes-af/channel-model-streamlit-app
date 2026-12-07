# src/gui/streamlit/screens/partnership/section_partner_inputs.py

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal

import streamlit as st

from src.application.use_cases.partnership.partnership_model_dtos import (
    CommercialInputs,
    RtmActivityAndPriceInputs,
    AfCostInputs,
    CccCostInputs,
    PartnershipCodePrice,
    WeightedBand,
)
from src.gui.streamlit.screens.screens_shared import (
    CODE_SOURCE,
    CODE_STATUS,
    decimal_from_widget,
    percentage_number_input,
    percent_slider_input,
    render_weighted_bands,
)
from src.infrastructure.config.app_config import CPT_CODE_PRICES


@dataclass(frozen=True)
class PartnershipAssumptionsFormData:
    initial_active_customers: Decimal
    new_activations_per_month: Decimal
    monthly_retention: Decimal
    horizon_months: int
    initial_equipment_already_deployed: bool
    practitioner_share_of_rtm_collections: Decimal
    collection_realization: Decimal
    ccc_fee_per_active_patient_month: Decimal
    management_bands: tuple[WeightedBand, ...]
    device_day_bands: tuple[WeightedBand, ...]
    management_eligibility: Decimal
    interaction_probability: Decimal
    device_eligibility: Decimal
    code_prices: Mapping[str, PartnershipCodePrice]
    af_cloud_cost: Decimal
    af_connectivity_cost: Decimal
    af_analytics_cost: Decimal
    af_technical_support_cost: Decimal
    af_maintenance_allowance: Decimal
    af_fixed_monthly_overhead: Decimal
    hardware_cost_per_activation: Decimal
    shipping_cost_per_activation: Decimal
    provisioning_cost_per_activation: Decimal
    activation_cost_per_activation: Decimal
    installation_cost_per_activation: Decimal
    recovery_months: int
    ccc_costs: CccCostInputs | None


def _render_commercial_assumptions() -> CommercialInputs:
    st.html(
        """
        <style>
        .st-key-commercial_assumptions_expander details {
            border: none;
        }
        .st-key-commercial_assumptions_expander details summary p {
            font-size: 1.10rem;
            font-weight: 400;
        }
        </style>
        """
    )

    with st.expander(
            label="Commercial Assumptions",
            expanded=False,
            key="commercial_assumptions_expander"
    ):
        # commercial_columns = st.columns(4)
        # with commercial_columns[0]:
        with st.expander(
                label="Practitioner Share",
                expanded=False,
        ):
            practitioner_share_of_rtm_collections: Decimal = percent_slider_input(
                label="Practitioner Share of RTM Collections (%)",
                default_percent=50,
                min_value=0.,
                max_value=100.,
                key="pm_practitioner_pct"
            )

        with st.expander(
                label="CCC Bundled Fee",
                expanded=False,
        ):
            # with commercial_columns[1]:
            ccc_fee = decimal_from_widget(
                st.number_input(
                    "CCC Fee (from AF) ($/active patient-month)",
                    min_value=0.0,
                    value=50.0,
                    step=1.0,
                    key="pm_fee",
                )
            )

        with st.expander(
                label="Collection Realization",
                expanded=False,
        ):
            # with commercial_columns[2]:
            collection_realization = percentage_number_input(
                "Collection Realization (%)",
                100,
                "pm_collection_pct"
            )
            # with commercial_columns[3]:
            horizon_months = int(
                st.number_input("Horizon (months)",
                                1,
                                60,
                                12,
                                key="pm_horizon")
            )

            # volume_columns = st.columns(3)
            # with volume_columns[0]:
            initial_active_customers = decimal_from_widget(
                st.number_input(
                    "Initial active customers",
                    min_value=0.0,
                    value=1000.0,
                    step=10.0,
                    key="pm_initial",
                )
            )
            # with volume_columns[1]:
            new_activations_per_month = decimal_from_widget(
                st.number_input(
                    "New Activations per Month",
                    min_value=0.0,
                    value=0.0,
                    step=10.0,
                    key="pm_activations",
                )
            )
            # with volume_columns[2]:
            # monthly_retention = percentage_number_input(
            # "Monthly Customer Retention (%)", 100, "pm_retention"
            # )

            monthly_retention: Decimal = percent_slider_input(
                label="Monthly Customer Retention (%)",
                default_percent=100,
                min_value=0.,
                max_value=100.,
                key="pm_retention"
            )

            initial_equipment_already_deployed = st.checkbox(
                "Initial Customers Already Have Deployed Equipment",
                value=False,
                key="pm_deployed",
            )

        return CommercialInputs(
            initial_active_customers=initial_active_customers,
            new_activations_per_month=new_activations_per_month,
            monthly_retention=monthly_retention,
            horizon_months=horizon_months,
            initial_equipment_already_deployed=initial_equipment_already_deployed,
            practitioner_share_of_rtm_collections=(
                practitioner_share_of_rtm_collections
            ),
            collection_realization=collection_realization,
            ccc_fee_per_active_patient_month=ccc_fee,
        )


def _render_rtm_assumptions() -> RtmActivityAndPriceInputs:
    st.html(
        """
        <style>
        .st-key-rtm_assumptions_expander details {
            border: none;
        }
        .st-key-rtm_assumptions_expander details summary p {
            font-size: 1.10rem;
            font-weight: 400;
        }
        </style>
        """
    )

    with st.expander(
            label="RTM Activity & CPT Service Prices",
            expanded=False,
            key="rtm_assumptions_expander"
    ):
        # st.subheader("RTM activity and 2026 reference prices")

        with st.expander(
                label="Management Minute Distribution",
                expanded=False,
        ):
            management_bands = render_weighted_bands(
                "Management Minute Distribution",
                (
                    WeightedBand(0, 9, Decimal(".05")),
                    WeightedBand(10, 19, Decimal(".25")),
                    WeightedBand(20, 39, Decimal(".50")),
                    WeightedBand(40, 59, Decimal(".20")),
                    WeightedBand(60, 79, Decimal(0)),
                    WeightedBand(80, 99, Decimal(0)),
                ),
                "pm_mw",
            )

        with st.expander(
                label="Device days per 30-day period",
                expanded=False,
        ):
            device_day_bands = render_weighted_bands(
                "Device days per modeled 30-day period",
                (
                    WeightedBand(0, 1, Decimal(".07")),
                    WeightedBand(2, 15, Decimal(".43")),
                    WeightedBand(16, 30, Decimal(".50")),
                ),
                "pm_dw",
                unit_of_time="Days"
            )

        with st.expander(
                label="Eligibility",
                expanded=False,
        ):
            # eligibility_columns = st.columns(3)
            # with eligibility_columns[0]:
            management_eligibility = percentage_number_input(
                "Management Billable Eligibility (%)",
                100,
                "pm_mgmt_elig"
            )
            # with eligibility_columns[1]:
            interaction_probability = percentage_number_input(
                "Qualifying Interaction Probability (%)",
                85,
                "pm_interaction"
            )
            # with eligibility_columns[2]:
            device_eligibility = percentage_number_input(
                "Device Monitoring Eligibility (%)",
                100,
                "pm_device_elig"
            )

        with st.expander(
                label="CPT Code Prices",
                expanded=False,
        ):
            code_labels = ("98985", "98977", "98979", "98980", "98981")
            # price_columns = st.columns(len(code_labels))
            code_prices: dict[str, PartnershipCodePrice] = {}
            for index, code in enumerate(code_labels):
                # with price_columns[index]:
                amount = decimal_from_widget(
                    st.number_input(
                        f"{code} ($)",
                        min_value=0.0,
                        value=float(CPT_CODE_PRICES[code]),
                        step=0.01,
                        key=f"pm_price_{code}",
                    )
                )
                code_prices[code] = PartnershipCodePrice(
                    amount,
                    CODE_SOURCE,
                    CODE_STATUS,
                )

    return RtmActivityAndPriceInputs(
        management_bands=management_bands,
        device_day_bands=device_day_bands,
        management_eligibility=management_eligibility,
        interaction_probability=interaction_probability,
        device_eligibility=device_eligibility,
        code_prices=code_prices,
    )


def _render_af_costs() -> AfCostInputs:
    st.html(
        """
        <style>
        .st-key-af_cost_assumptions_expander details {
            border: none;
        }
        .st-key-af_cost_assumptions_expander details summary p {
            font-size: 1.10rem;
            font-weight: 400;
        }
        </style>
        """
    )

    with st.expander(
            "AF Costs",
            expanded=False,
            key="af_cost_assumptions_expander"):
        st.subheader("AF costs")
        st.caption(
            "Recurring components are per active patient-month. Enter only incremental "
            "costs; avoid overlap between support and maintenance."
        )

        with st.expander(
                label="Recurring Costs",
                expanded=False,
        ):

            recurring_definitions = (
                ("Cloud", "cloud", "cloud"),
                ("Connectivity", "connectivity", "connectivity"),
                ("Analytics", "analytics", "analytics"),
                ("Technical support", "technical_support", "support"),
                ("Maintenance / replacement", "maintenance_allowance", "maintenance"),
            )
            # recurring_columns = st.columns(len(recurring_definitions))
            recurring_costs: dict[str, Decimal] = {}
            for index, (label, name, key_name) in enumerate(recurring_definitions):
                # with recurring_columns[index]:
                recurring_costs[name] = decimal_from_widget(
                    st.number_input(
                        f"{label} ($/active month)",
                        min_value=0.0,
                        value=0.0,
                        step=1.0,
                        key=f"pm_af_{key_name}",
                    )
                )

        with st.expander(
                label="Activation Costs",
                expanded=False,
        ):

            activation_definitions = (
                ("Hardware", "hardware", "hardware"),
                ("Shipping", "shipping", "shipping"),
                ("Provisioning / setup", "provisioning", "provisioning"),
                ("Activation", "activation", "activation"),
                ("Installation", "installation", "installation"),
                ("Fixed monthly overhead ($/month)", "fixed_monthly_overhead", "fixed"),
            )
            # activation_columns = st.columns(len(activation_definitions))
            activation_costs: dict[str, Decimal] = {}
            for index, (label, name, key_name) in enumerate(activation_definitions):
                # with activation_columns[index]:
                activation_costs[name] = decimal_from_widget(
                    st.number_input(
                        f"{label} ($)",
                        min_value=0.0,
                        value=0.0,
                        step=10.0,
                        key=f"pm_h_{key_name}",
                    )
                )

        with st.expander(
                label="Hardware Recovery",
                expanded=False,
        ):

            recovery_months = int(
                st.number_input(
                    "Hardware recovery period (months; 0 disables)",
                    0,
                    120,
                    12,
                    key="pm_recovery",
                )
            )

        return AfCostInputs(
            af_cloud_cost=recurring_costs["cloud"],
            af_connectivity_cost=recurring_costs["connectivity"],
            af_analytics_cost=recurring_costs["analytics"],
            af_technical_support_cost=recurring_costs["technical_support"],
            af_maintenance_allowance=recurring_costs["maintenance_allowance"],
            af_fixed_monthly_overhead=activation_costs["fixed_monthly_overhead"],
            hardware_cost_per_activation=activation_costs["hardware"],
            shipping_cost_per_activation=activation_costs["shipping"],
            provisioning_cost_per_activation=activation_costs["provisioning"],
            activation_cost_per_activation=activation_costs["activation"],
            installation_cost_per_activation=activation_costs["installation"],
            recovery_months=recovery_months,
        )


def _render_ccc_costs() -> CccCostInputs | None:
    st.html(
        """
        <style>
        .st-key-ccc_cost_assumptions_expander details {
            border: none;
        }
        .st-key-ccc_cost_assumptions_expander details summary p {
            font-size: 1.10rem;
            font-weight: 400;
        }
        </style>
        """
    )

    with st.expander(
            label="CCC Internal Costs",
            expanded=False,
            key="ccc_cost_assumptions_expander",
    ):
        include_ccc_costs = st.checkbox(
            "Include CCC costs and contribution estimates",
            key="pm_include_ccc",
        )
        if include_ccc_costs:
            # ccc_columns = st.columns(4)
            # with ccc_columns[0]:
            service_hours = decimal_from_widget(
                st.number_input(
                    "Service hours / active month",
                    min_value=0.0,
                    max_value=10.0,
                    value=0.0,
                    key="pm_ccc_hours",
                )
            )
            # with ccc_columns[1]:
            loaded_hourly_cost = decimal_from_widget(
                st.number_input(
                    "Loaded hourly cost ($)",
                    min_value=0.0,
                    max_value=1000.0,
                    value=0.0,
                    key="pm_ccc_hourly",
                )
            )
            # with ccc_columns[2]:
            other_ccc_cost = decimal_from_widget(
                st.number_input(
                    "Other variable cost ($/active month)",
                    min_value=0.0,
                    max_value=10000.0,
                    value=0.0,
                    key="pm_ccc_other",
                )
            )
            # with ccc_columns[3]:
            ccc_fixed_cost = decimal_from_widget(
                st.number_input(
                    "Fixed program cost ($/month)",
                    min_value=0.0,
                    max_value=1000000.0,
                    value=0.0,
                    key="pm_ccc_fixed",
                )
            )
            ccc_costs = CccCostInputs(
                service_hours_per_active_patient_month=service_hours,
                loaded_hourly_cost=loaded_hourly_cost,
                other_variable_cost_per_active_patient_month=other_ccc_cost,
                fixed_monthly_cost=ccc_fixed_cost,
            )
        else:
            ccc_costs = None

    return ccc_costs


def render_partner_inputs_section() -> PartnershipAssumptionsFormData:
    st.subheader(":material/arrow_circle_right: Model Assumptions")

    # st.markdown("### Model Assumptions")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        sales: CommercialInputs = _render_commercial_assumptions()

    with col2:
        rtm: RtmActivityAndPriceInputs = _render_rtm_assumptions()

    with col3:
        af: AfCostInputs = _render_af_costs()

    with col4:
        ccc: CccCostInputs | None = _render_ccc_costs()

    return PartnershipAssumptionsFormData(
        initial_active_customers=sales.initial_active_customers,
        new_activations_per_month=sales.new_activations_per_month,
        monthly_retention=sales.monthly_retention,
        horizon_months=sales.horizon_months,
        initial_equipment_already_deployed=sales.initial_equipment_already_deployed,
        practitioner_share_of_rtm_collections=(
            sales.practitioner_share_of_rtm_collections
        ),
        collection_realization=sales.collection_realization,
        ccc_fee_per_active_patient_month=(
            sales.ccc_fee_per_active_patient_month
        ),
        management_bands=rtm.management_bands,
        device_day_bands=rtm.device_day_bands,
        management_eligibility=rtm.management_eligibility,
        interaction_probability=rtm.interaction_probability,
        device_eligibility=rtm.device_eligibility,
        code_prices=rtm.code_prices,
        af_cloud_cost=af.af_cloud_cost,
        af_connectivity_cost=af.af_connectivity_cost,
        af_analytics_cost=af.af_analytics_cost,
        af_technical_support_cost=af.af_technical_support_cost,
        af_maintenance_allowance=af.af_maintenance_allowance,
        af_fixed_monthly_overhead=af.af_fixed_monthly_overhead,
        hardware_cost_per_activation=af.hardware_cost_per_activation,
        shipping_cost_per_activation=af.shipping_cost_per_activation,
        provisioning_cost_per_activation=af.provisioning_cost_per_activation,
        activation_cost_per_activation=af.activation_cost_per_activation,
        installation_cost_per_activation=af.installation_cost_per_activation,
        recovery_months=af.recovery_months,
        ccc_costs=ccc,
    )
