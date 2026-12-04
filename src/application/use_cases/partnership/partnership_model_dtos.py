# src/application/use_cases/partnership/partnership_model_dtos.py
from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping


@dataclass(frozen=True)
class WeightedBand:
    minimum: int
    maximum: int
    weight: Decimal


@dataclass(frozen=True)
class PartnershipCodePrice:
    amount: Decimal
    source: str
    status: str

@dataclass(frozen=True)
class CommercialInputs:
    initial_active_customers: Decimal
    new_activations_per_month: Decimal
    monthly_retention: Decimal
    horizon_months: int
    initial_equipment_already_deployed:bool
    practitioner_share_of_rtm_collections: Decimal
    collection_realization: Decimal
    ccc_fee_per_active_patient_month: Decimal


@dataclass(frozen=True)
class RtmActivityAndPriceInputs:
    code_prices: dict[str, PartnershipCodePrice]
    management_bands: tuple[WeightedBand, ...]
    device_day_bands: tuple[WeightedBand, ...]
    management_eligibility: Decimal
    interaction_probability: Decimal
    device_eligibility: Decimal


@dataclass(frozen=True)
class CccCostInputs:
    service_hours_per_active_patient_month: Decimal
    loaded_hourly_cost: Decimal
    other_variable_cost_per_active_patient_month: Decimal
    fixed_monthly_cost: Decimal


@dataclass(frozen=True)
class AfCostInputs:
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


@dataclass(frozen=True)
class PartnershipModelRequest:
    year: int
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
    ccc_costs: CccCostInputs | None = None


@dataclass(frozen=True)
class PartnershipCodeResult:
    code: str
    description: str
    expected_units_per_active_patient_month: Decimal
    annual_expected_units: Decimal
    unit_allowed_amount: Decimal
    annual_allowed_revenue: Decimal
    annual_expected_collections: Decimal
    source: str
    status: str


@dataclass(frozen=True)
class MonthlyPartnershipResult:
    month: int
    opening_customers: Decimal
    new_activations: Decimal
    active_customers: Decimal
    exits: Decimal
    surviving_customers: Decimal
    management_collections: Decimal
    device_collections: Decimal
    total_collections: Decimal
    practitioner_allocation: Decimal
    ccc_fee: Decimal
    af_residual_receipts: Decimal
    af_recurring_costs: Decimal
    af_operating_contribution: Decimal
    af_fixed_costs: Decimal
    af_program_contribution: Decimal
    one_time_spending: Decimal
    af_cash_flow: Decimal
    cumulative_af_cash: Decimal
    ccc_internal_costs: Decimal | None
    ccc_contribution: Decimal | None
    combined_contribution: Decimal | None


@dataclass(frozen=True)
class PractitionerShareSensitivity:
    practitioner_share_of_rtm_collections: Decimal
    af_residual_per_active_patient_month: Decimal
    af_operating_contribution_per_active_patient_month: Decimal
    operating_break_even_collections: Decimal | None
    operating_break_even_status: str


@dataclass(frozen=True)
class PartnershipModelResponse:
    year: int
    code_results: tuple[PartnershipCodeResult, ...]
    monthly_results: tuple[MonthlyPartnershipResult, ...]
    expected_management_collections_per_active_patient_month: Decimal
    expected_device_collections_per_active_patient_month: Decimal
    expected_total_collections_per_active_patient_month: Decimal
    practitioner_allocation_per_active_patient_month: Decimal
    ccc_fee_per_active_patient_month: Decimal
    af_residual_per_active_patient_month: Decimal
    af_recurring_cost_per_active_patient_month: Decimal
    af_operating_contribution_per_active_patient_month: Decimal
    combined_contribution_per_active_patient_month: Decimal | None
    total_active_patient_months: Decimal
    total_activations: Decimal
    total_exits: Decimal
    total_collections: Decimal
    total_practitioner_allocation: Decimal
    total_ccc_fee: Decimal
    total_af_recurring_costs: Decimal
    total_af_fixed_costs: Decimal
    total_upfront_spending: Decimal
    total_af_cash_flow: Decimal
    maximum_funding_need: Decimal
    ccc_revenue: Decimal
    ccc_costs: Decimal | None
    ccc_contribution: Decimal | None
    operating_break_even_collections: Decimal | None
    operating_break_even_status: str
    economic_break_even_collections: Decimal | None
    economic_break_even_status: str
    hardware_recovery_allowance_per_active_patient_month: Decimal | None
    cohort_payback_month: int | None
    cohort_payback_status: str
    program_payback_month: int | None
    program_payback_status: str
    practitioner_share_sensitivity: tuple[PractitionerShareSensitivity, ...]
