# src/application/use_cases/pca_model/pca_service_fee_dtos.py

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping


@dataclass(frozen=True)
class PcaServiceFeeMetricSummary:
    mean: Decimal
    median: Decimal
    p10: Decimal
    p90: Decimal
    minimum: Decimal
    maximum: Decimal
    sample_count: int


@dataclass(frozen=True)
class PcaServiceFeeTrialSource:
    trial_id: int
    patients_admitted: int
    paid_pca_hours: Decimal
    expected_management_collections: Decimal
    practitioner_share: Decimal
    zero_workload_admitted_patients: int


@dataclass(frozen=True)
class PcaServiceFeeAssessmentRequest:
    source_simulation_id: int
    source_simulation_random_seed: int
    source_simulation_requested_trial_count: int
    source_simulation_valid_trial_count: int
    source_simulation_incomplete_trial_count: int
    source_simulation_fee_benchmark: Decimal
    source_trials: tuple[PcaServiceFeeTrialSource, ...]
    pca_hourly_wage: Decimal
    labor_burden_fraction: Decimal | None
    other_ccc_variable_cost_per_patient: Decimal | None
    other_ccc_fixed_monthly_cost: Decimal | None
    ccc_target_margin: Decimal
    proposed_ccc_fee_per_patient: Decimal
    alerta_delivery_cost_per_patient: Decimal | None
    alerta_required_contribution_per_patient: Decimal | None


@dataclass(frozen=True)
class PcaServiceFeeTrialAssessment:
    trial_id: int
    patients_admitted: int
    paid_pca_hours: Decimal
    expected_management_collections: Decimal
    practitioner_share: Decimal
    post_practitioner_pool: Decimal
    wage_expense: Decimal
    wage_only_cost_per_patient: Decimal | None
    proposed_fee_minus_wage_only_cost_per_patient: Decimal | None
    ccc_total_cost: Decimal | None
    ccc_cost_per_patient: Decimal | None
    cost_supported_fee: Decimal | None
    proposed_fee_minus_cost_supported_fee: Decimal | None
    proposed_fee_receipts: Decimal
    proposed_fee_receipts_per_paid_hour: Decimal | None
    receipts_after_wages: Decimal
    ccc_contribution: Decimal | None
    ccc_contribution_margin: Decimal | None
    post_practitioner_pool_per_patient: Decimal | None
    alerta_affordable_fee: Decimal | None
    proposed_fee_minus_alerta_affordable_fee: Decimal | None
    alerta_residual_after_proposed_fee: Decimal | None
    fee_covers_ccc_costs: bool | None
    proposed_fee_meets_ccc_target_margin: bool | None
    proposed_fee_leaves_alerta_contribution: bool | None
    cost_supported_fee_within_alerta_ceiling: bool | None
    status: str


@dataclass(frozen=True)
class PcaServiceFeeAssessmentResponse:
    source_simulation_id: int
    valid_source_trial_count: int
    incomplete_source_trial_count: int
    request: PcaServiceFeeAssessmentRequest
    trial_assessments: tuple[PcaServiceFeeTrialAssessment, ...]
    metric_summaries: Mapping[str, PcaServiceFeeMetricSummary]
    eligible_trial_counts: Mapping[str, int]
    undefined_denominator_counts: Mapping[str, int]
    unavailable_assumption_counts: Mapping[str, int]
    ccc_cost_coverage_percentage: Decimal | None
    ccc_target_margin_percentage: Decimal | None
    alerta_contribution_percentage: Decimal | None
    cost_supported_fee_within_alerta_ceiling_percentage: Decimal | None
    both_parties_requirements_percentage: Decimal | None
    both_parties_eligible_trial_count: int
