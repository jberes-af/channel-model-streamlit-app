# src/application/use_cases/pca/pca_wage_fee_dtos.py

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping

from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary
from src.application.use_cases.pca.pca_service_fee_dtos import PcaServiceFeeTrialSource


@dataclass(frozen=True)
class PcaWageFeeComparisonRequest:
    source_simulation_id: int
    random_seed: int
    requested_trial_count: int
    valid_trial_count: int
    incomplete_trial_count: int
    pca_hourly_wage: Decimal
    proposed_ccc_fee_per_patient_month: Decimal
    trials: tuple[PcaServiceFeeTrialSource, ...]


@dataclass(frozen=True)
class PcaWageFeeTrialComparison:
    trial_id: int
    patients_admitted: int
    paid_pca_hours: Decimal
    expected_management_collections: Decimal
    practitioner_share: Decimal
    zero_workload_admitted_patients: int
    wage_expense: Decimal
    wage_cost_per_patient: Decimal | None
    proposed_fee_receipts: Decimal
    fee_minus_wage_cost_per_patient: Decimal | None
    ccc_receipts_per_paid_hour: Decimal | None
    receipts_after_wages: Decimal
    post_practitioner_pool: Decimal
    pool_per_patient: Decimal | None
    collections_remaining_after_fee: Decimal
    collections_remaining_after_fee_per_patient: Decimal | None
    fee_covered_by_post_practitioner_pool: bool | None


@dataclass(frozen=True)
class PcaWageFeeComparisonResponse:
    source_simulation_id: int
    random_seed: int
    requested_trial_count: int
    valid_trial_count: int
    incomplete_trial_count: int
    wage: Decimal
    proposed_fee: Decimal
    trial_comparisons: tuple[PcaWageFeeTrialComparison, ...]
    summaries: Mapping[str, SimulationMetricSummary]
    eligible_trial_counts: Mapping[str, int]
    undefined_denominator_counts: Mapping[str, int]
    zero_patient_trial_count: int
    zero_workload_admitted_patient_total: int
    collection_fee_covered_trial_count: int
    collection_fee_coverage_eligible_trial_count: int
    collection_fee_coverage_fraction: Decimal | None
