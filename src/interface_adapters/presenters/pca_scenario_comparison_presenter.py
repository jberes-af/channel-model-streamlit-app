# src/interface_adapters/presenters/pca_scenario_comparison_presenter.py

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonResponse,
)
from src.interface_adapters.view_models.pca_scenario_comparison_view_model import (
    PcaScenarioComparisonViewModel,
)
from src.interface_adapters.presenters.pca_payment_comparison_presenter import (
    PcaPaymentComparisonPresenter,
)


class PcaScenarioComparisonPresenter:
    def __init__(self) -> None:
        self._payment_presenter = PcaPaymentComparisonPresenter()

    def present(
        self, response: PcaScenarioComparisonResponse
    ) -> PcaScenarioComparisonViewModel:
        payment_view_model = (
            self._payment_presenter.present(response.payment_comparison)
            if response.payment_comparison is not None else None
        )
        return PcaScenarioComparisonViewModel(
            response=response,
            payment_comparison=payment_view_model,
        )
