# src/application/use_cases/pca_model/pca_wage_fee_dtos.py

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping

from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary
from src.application.use_cases.pca.pca_service_fee_dtos import PcaServiceFeeTrialSource
from src.application.use_cases.pca.pca_device_service_dtos import PcaDeviceTrialResult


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
    device_trial_results: tuple[PcaDeviceTrialResult, ...]


@dataclass(frozen=True)
class PcaWageFeeTrialComparison:
    trial_id: int
    patients_admitted: int
    paid_pca_hours: Decimal
    expected_management_collections: Decimal
    management_practitioner_receipts: Decimal
    management_ccc_receipts: Decimal
    management_alerta_receipts: Decimal
    device_reference_amount: Decimal
    device_expected_collections: Decimal
    device_practitioner_receipts: Decimal
    device_ccc_receipts: Decimal
    device_alerta_receipts: Decimal
    combined_reference_amount: Decimal
    combined_expected_collections: Decimal
    combined_practitioner_receipts: Decimal
    combined_ccc_receipts: Decimal
    combined_alerta_receipts: Decimal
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
    management_post_practitioner_pool: Decimal
    management_pool_per_patient: Decimal | None
    device_post_practitioner_pool: Decimal
    device_pool_per_patient: Decimal | None
    combined_post_practitioner_pool: Decimal
    combined_pool_per_patient: Decimal | None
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
