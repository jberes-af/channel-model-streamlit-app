# src/application/use_cases/pca_model/pca_device_service_dtos.py

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING, Mapping

if TYPE_CHECKING:
    from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary


@dataclass(frozen=True)
class PcaManagementTrialSummary:
    trial_id: int
    patients_admitted: int
    code_units: Mapping[str, Decimal]
    code_reference_amounts: Mapping[str, Decimal]
    reference_amount: Decimal
    expected_collections: Decimal
    delivered_sessions: int | None = None
    total_patient_session_minutes: Decimal | None = None
    available_patient_session_minutes: Decimal | None = None


@dataclass(frozen=True)
class PcaDeviceServiceRequest:
    include_device_service_scenario: bool
    device_day_band_weights: tuple[Decimal, Decimal, Decimal]
    device_service_eligibility: Decimal
    collection_realization: Decimal
    practitioner_device_collection_share: Decimal
    ccc_device_collection_share: Decimal
    practitioner_management_collection_share: Decimal
    ccc_management_collection_share: Decimal
    management_collection_factor: Decimal
    code_prices: Mapping[str, Decimal]
    management_trials: tuple[PcaManagementTrialSummary, ...]


@dataclass(frozen=True)
class PcaDeviceTrialResult:
    trial_id: int
    patients_admitted: int
    management_code_units: Mapping[str, Decimal]
    management_code_reference_amounts: Mapping[str, Decimal]
    management_code_collections: Mapping[str, Decimal]
    management_reference_amount: Decimal
    management_expected_collections: Decimal
    management_practitioner_receipts: Decimal
    management_ccc_receipts: Decimal
    management_alerta_receipts: Decimal
    management_post_practitioner_pool: Decimal
    management_post_practitioner_pool_per_patient: Decimal | None
    device_code_units: Mapping[str, Decimal]
    device_code_reference_amounts: Mapping[str, Decimal]
    device_code_collections: Mapping[str, Decimal]
    device_reference_amount: Decimal
    device_eligible_reference_amount: Decimal
    device_expected_collections: Decimal
    device_practitioner_receipts: Decimal
    device_ccc_receipts: Decimal
    device_alerta_receipts: Decimal
    device_post_practitioner_pool: Decimal
    device_post_practitioner_pool_per_patient: Decimal | None
    combined_reference_amount: Decimal
    combined_expected_collections: Decimal
    combined_practitioner_receipts: Decimal
    combined_ccc_receipts: Decimal
    combined_alerta_receipts: Decimal
    combined_post_practitioner_pool: Decimal
    combined_post_practitioner_pool_per_patient: Decimal | None


@dataclass(frozen=True)
class PcaDeviceServiceResponse:
    include_device_service_scenario: bool
    device_day_band_weights: tuple[Decimal, Decimal, Decimal]
    device_service_eligibility: Decimal
    practitioner_device_collection_share: Decimal
    ccc_device_collection_share: Decimal
    alerta_device_collection_share: Decimal
    trials: tuple[PcaDeviceTrialResult, ...]
    summaries: Mapping[str, SimulationMetricSummary]
    code_unit_summaries: Mapping[str, SimulationMetricSummary]
    code_reference_summaries: Mapping[str, SimulationMetricSummary]
    code_collection_summaries: Mapping[str, SimulationMetricSummary]
