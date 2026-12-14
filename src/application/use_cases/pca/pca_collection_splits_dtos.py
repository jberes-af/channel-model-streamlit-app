# src/application/use_cases/pca_model/pca_collection_splits_dtos.py

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping

from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceTrialResult,
    PcaManagementTrialSummary,
)


@dataclass(frozen=True)
class PcaCollectionSplitsRequest:
    source_simulation_id: int
    random_seed: int
    requested_trial_count: int
    valid_trial_count: int
    incomplete_trial_count: int
    include_device_service_scenario: bool
    fixed_ccc_fee_per_patient_month: Decimal
    management_trials: tuple[PcaManagementTrialSummary, ...]
    device_trials: tuple[PcaDeviceTrialResult, ...]


@dataclass(frozen=True)
class PcaCollectionSplitsPerPatient:
    management_collections: Decimal
    device_collections: Decimal
    combined_collections: Decimal
    practitioner_receipts: Decimal
    post_practitioner_pool: Decimal
    ccc_management_percentage_receipts: Decimal
    ccc_device_percentage_receipts: Decimal
    fixed_ccc_fee: Decimal
    ccc_variable_receipts: Decimal
    ccc_total_payment: Decimal
    alerta_percentage_receipts: Decimal
    alerta_available_collections: Decimal
    fixed_fee_as_post_practitioner_pool_percentage: Decimal | None


@dataclass(frozen=True)
class PcaCollectionSplitsTrialResult:
    trial_id: int
    patients_admitted: int
    management_collections: Decimal
    device_collections: Decimal
    combined_collections: Decimal
    practitioner_management_receipts: Decimal
    practitioner_device_receipts: Decimal
    practitioner_receipts: Decimal
    post_practitioner_pool: Decimal
    ccc_management_percentage_receipts: Decimal
    ccc_device_percentage_receipts: Decimal
    ccc_variable_receipts: Decimal
    fixed_ccc_fee_payment: Decimal
    ccc_total_payment: Decimal
    alerta_percentage_receipts: Decimal
    alerta_available_collections: Decimal
    reconciliation_difference: Decimal
    per_patient: PcaCollectionSplitsPerPatient | None


@dataclass(frozen=True)
class PcaCollectionSplitsResponse:
    source_simulation_id: int
    random_seed: int
    requested_trial_count: int
    valid_trial_count: int
    incomplete_trial_count: int
    zero_patient_trial_count: int
    include_device_service_scenario: bool
    fixed_ccc_fee_per_patient_month: Decimal
    trials: tuple[PcaCollectionSplitsTrialResult, ...]
    per_patient_summaries: Mapping[str, SimulationMetricSummary]
    fixed_fee_pool_ratio_summary: SimulationMetricSummary | None
    fixed_fee_pool_ratio_excluded_trial_count: int
    fee_semantics: str = "bundled_fee_per_patient_month"
