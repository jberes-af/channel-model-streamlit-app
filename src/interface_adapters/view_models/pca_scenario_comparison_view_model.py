# src/interface_adapters/view_models/pca_scenario_comparison_view_model.py

from dataclasses import dataclass

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonResponse,
)
from src.interface_adapters.view_models.pca_payment_comparison_view_model import (
    PcaPaymentComparisonViewModel,
)


@dataclass(frozen=True)
class PcaScenarioComparisonViewModel:
    response: PcaScenarioComparisonResponse
    payment_comparison: PcaPaymentComparisonViewModel | None = None
