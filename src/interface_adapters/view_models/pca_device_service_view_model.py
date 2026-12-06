# src/interface_adapters/view_models/pca_device_service_view_model.py

from dataclasses import dataclass
from decimal import Decimal

from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceServiceResponse,
)


@dataclass(frozen=True)
class PcaDeviceCodeSummaryViewModel:
    code: str
    expected_units: SimulationMetricSummary | None
    reference_amount: SimulationMetricSummary | None
    expected_collections: SimulationMetricSummary | None


@dataclass(frozen=True)
class PcaDeviceServiceViewModel:
    response: PcaDeviceServiceResponse
    code_rows: tuple[PcaDeviceCodeSummaryViewModel, ...]
    combined_pool_per_patient_mean: Decimal | None
