# src/interface_adapters/view_models/pca_payment_comparison_view_model.py

from dataclasses import dataclass

from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentComparisonResponse,
)


@dataclass(frozen=True)
class PcaPaymentComparisonViewModel:
    response: PcaPaymentComparisonResponse
