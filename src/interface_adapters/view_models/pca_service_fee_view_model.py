# src/interface_adapters/view_models/pca_service_fee_view_model.py

from dataclasses import dataclass
from decimal import Decimal

from src.application.use_cases.pca.pca_service_fee_dtos import (
    PcaServiceFeeAssessmentResponse,
)


@dataclass(frozen=True)
class PcaServiceFeeViewModel:
    response: PcaServiceFeeAssessmentResponse
    cost_supported_fees: tuple[Decimal, ...]
    alerta_affordable_fees: tuple[Decimal, ...]
