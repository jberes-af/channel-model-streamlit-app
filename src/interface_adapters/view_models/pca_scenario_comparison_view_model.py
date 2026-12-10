# src/interface_adapters/view_models/pca_scenario_comparison_view_model.py

from dataclasses import dataclass

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonResponse,
)


@dataclass(frozen=True)
class PcaScenarioComparisonViewModel:
    response: PcaScenarioComparisonResponse
