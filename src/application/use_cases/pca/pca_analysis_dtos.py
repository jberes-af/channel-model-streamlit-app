# src/application/use_cases/pca_model/pca_analysis_dtos.py

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping

from src.application.use_cases.pca.ccc_fee_funding_dtos import CccFeeFundingTrial
from src.application.use_cases.pca.pca_service_fee_dtos import PcaServiceFeeTrialSource
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceServiceResponse,
    PcaManagementTrialSummary,
)


@dataclass(frozen=True)
class PcaAnalysisRequest:
    weekly_paid_hours: Decimal
    weeks_per_month: Decimal
    productive_time_fraction: Decimal
    coordination_time_fraction: Decimal
    minimum_sessions_per_patient_month: int
    mode_sessions_per_patient_month: int
    maximum_sessions_per_patient_month: int
    minimum_minutes_per_session: Decimal
    mode_minutes_per_session: Decimal
    maximum_minutes_per_session: Decimal
    random_seed: int
    simulation_trials: int
    bundled_fee_per_patient_month: Decimal
    pca_hourly_wage: Decimal
    practitioner_collection_share: Decimal
    ccc_collection_share: Decimal
    qualifying_management_time_share: Decimal
    management_service_eligibility: Decimal
    qualifying_live_interaction_eligibility: Decimal
    collection_realization: Decimal
    management_code_prices: Mapping[str, Decimal]
    include_device_service_scenario: bool
    device_day_band_weights: tuple[Decimal, Decimal, Decimal]
    device_service_eligibility: Decimal
    practitioner_device_collection_share: Decimal
    ccc_device_collection_share: Decimal
    device_code_prices: Mapping[str, Decimal]


@dataclass(frozen=True)
class SimulationMetricSummary:
    mean: Decimal
    median: Decimal
    p10: Decimal
    p90: Decimal
    minimum: Decimal
    maximum: Decimal
    sample_count: int


@dataclass(frozen=True)
class PatientMonthDetail:
    patient_id: int
    session_count: int
    session_minutes: tuple[Decimal, ...]
    total_session_minutes: Decimal
    qualifying_management_minutes: int
    code_units: Mapping[str, Decimal]
    reference_reimbursement: Decimal
    expected_management_collections: Decimal


@dataclass(frozen=True)
class PcaAnalysisResponse:
    paid_hours: Decimal
    paid_minutes: Decimal
    productive_minutes: Decimal
    coordination_minutes: Decimal
    available_patient_minutes: Decimal
    valid_trial_count: int
    incomplete_trial_count: int
    requested_trial_count: int
    random_seed: int
    simulation_status: str
    zero_workload_assumption: bool
    summaries: Mapping[str, SimulationMetricSummary]
    code_unit_summaries: Mapping[str, SimulationMetricSummary]
    code_reference_summaries: Mapping[str, SimulationMetricSummary]
    practitioner_collection_share: Decimal
    ccc_collection_share: Decimal
    alerta_collection_share: Decimal
    bundled_fee_per_patient_month: Decimal
    selected_trial_number: int | None
    selected_trial_patients: tuple[PatientMonthDetail, ...]
    selected_trial_detail_truncated: bool
    ccc_fee_funding_trials: tuple[CccFeeFundingTrial, ...]
    service_fee_trials: tuple[PcaServiceFeeTrialSource, ...]
    management_trial_summaries: tuple[PcaManagementTrialSummary, ...]
    device_service: PcaDeviceServiceResponse | None = None
