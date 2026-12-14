# src/main/compose_pca_scenario_comparison.py

from dataclasses import dataclass

from src.application.use_cases.pca.compare_pca_scenarios_use_case import (
    ComparePcaScenariosUseCase,
)
from src.application.use_cases.pca.compare_pca_payment_arrangements_use_case import (
    ComparePcaPaymentArrangementsUseCase,
)
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonSettings,
)
from src.interface_adapters.controllers.pca_scenario_comparison_controller import (
    PcaScenarioComparisonController,
)
from src.interface_adapters.presenters.pca_scenario_comparison_presenter import (
    PcaScenarioComparisonPresenter,
)


@dataclass(frozen=True)
class PcaScenarioComparisonDependencies:
    controller: PcaScenarioComparisonController


def build_pca_scenario_comparison_dependencies(
    settings: PcaScenarioComparisonSettings,
) -> PcaScenarioComparisonDependencies:
    return PcaScenarioComparisonDependencies(
        controller=PcaScenarioComparisonController(
            ComparePcaScenariosUseCase(
                payment_arrangements=ComparePcaPaymentArrangementsUseCase()
            ),
            PcaScenarioComparisonPresenter(),
            settings,
        )
    )
