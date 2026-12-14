# src/application/use_cases/pca_model/pca_payment_arrangement_dtos.py

from dataclasses import dataclass
from decimal import Decimal

from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceTrialResult,
    PcaManagementTrialSummary,
)


@dataclass(frozen=True)
class PcaPaymentScenarioSource:
    scenario_id: str
    benchmark_id: str
    session_count_mode: int
    session_duration_mode: Decimal
    device_monitoring: str
    management_practitioner_share: Decimal
    management_ccc_share: Decimal
    device_practitioner_share: Decimal
    device_ccc_share: Decimal
    include_device: bool
    device_day_band_weights: tuple[Decimal, Decimal, Decimal]
    device_service_eligibility: Decimal
    source_simulation_id: int
    random_seed: int
    requested_trial_count: int
    incomplete_trial_count: int
    paid_hours: Decimal
    hourly_wage: Decimal
    management_trials: tuple[PcaManagementTrialSummary, ...]
    device_trials: tuple[PcaDeviceTrialResult, ...]


@dataclass(frozen=True)
class PcaPaymentComparisonRequest:
    fixed_fee_candidates: tuple[Decimal, ...]
    benchmark_fee: Decimal
    candidate_sources: tuple[PcaPaymentScenarioSource, ...]
    benchmark_sources: tuple[PcaPaymentScenarioSource, ...]


@dataclass(frozen=True)
class PcaPaymentTrialMeasure:
    trial_id: int
    patients_admitted: int
    management_collections: Decimal
    device_collections: Decimal
    practitioner_receipts: Decimal
    post_practitioner_pool: Decimal
    ccc_management_receipts: Decimal
    ccc_device_receipts: Decimal
    ccc_variable_receipts: Decimal
    fixed_fee_payment: Decimal
    ccc_total_payment: Decimal
    alerta_available_collections: Decimal
    pca_wage_expense: Decimal
    ccc_management_receipts_per_patient: Decimal | None
    ccc_device_receipts_per_patient: Decimal | None
    ccc_total_payment_per_patient: Decimal | None
    pca_wage_cost_per_patient: Decimal | None
    ccc_after_wages_per_patient: Decimal | None
    alerta_available_per_patient: Decimal | None
    ccc_covers_pca_wages: bool | None
    alerta_nonnegative: bool | None
    delivered_sessions: int | None = None
    total_patient_session_minutes: Decimal | None = None
    available_patient_session_minutes: Decimal | None = None


@dataclass(frozen=True)
class PcaPaymentArrangementResult:
    arrangement_id: str
    benchmark_id: str
    is_benchmark: bool
    is_candidate_benchmark: bool
    session_count_mode: int
    session_duration_mode: Decimal
    device_monitoring: str
    management_practitioner_share: Decimal
    management_ccc_share: Decimal
    management_alerta_share: Decimal
    device_practitioner_share: Decimal
    device_ccc_share: Decimal
    device_alerta_share: Decimal
    fixed_fee: Decimal
    valid_trial_count: int
    incomplete_trial_count: int
    zero_patient_trial_count: int
    evaluable_trial_count: int
    mean_patients_served: Decimal | None
    ccc_management_receipts_per_patient_mean: Decimal | None
    ccc_device_receipts_per_patient_mean: Decimal | None
    ccc_variable_receipts_per_patient_mean: Decimal | None
    ccc_total_payment_per_patient_summary: SimulationMetricSummary | None
    pca_wage_cost_per_patient_mean: Decimal | None
    ccc_after_wages_per_patient_summary: SimulationMetricSummary | None
    alerta_available_per_patient_summary: SimulationMetricSummary | None
    mean_ccc_payment_change_vs_benchmark: Decimal | None
    mean_alerta_change_vs_benchmark: Decimal | None
    wage_coverage_fraction: Decimal | None
    alerta_nonnegative_fraction: Decimal | None
    trial_measures: tuple[PcaPaymentTrialMeasure, ...]
    mean_patient_session_minutes_per_patient_month: Decimal | None = None
    mean_total_patient_session_minutes_per_pca_month: Decimal | None = None
    mean_sessions_per_patient_month: Decimal | None = None
    mean_minutes_per_session: Decimal | None = None


@dataclass(frozen=True)
class PcaPaymentComparisonResponse:
    benchmark_fee: Decimal
    fixed_fee_candidates: tuple[Decimal, ...]
    candidate_arrangement_count: int
    unique_benchmark_count: int
    total_distinct_arrangement_count: int
    arrangements: tuple[PcaPaymentArrangementResult, ...]
    workload_minutes_available: bool = True
