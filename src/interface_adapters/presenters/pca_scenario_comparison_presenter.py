# src/interface_adapters/presenters/pca_scenario_comparison_presenter.py

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonResponse,
)
from src.interface_adapters.view_models.pca_scenario_comparison_view_model import (
    PcaScenarioComparisonViewModel,
)


class PcaScenarioComparisonPresenter:
    def present(
        self, response: PcaScenarioComparisonResponse
    ) -> PcaScenarioComparisonViewModel:
        return PcaScenarioComparisonViewModel(response=response)
