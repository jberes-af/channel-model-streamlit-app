# src/interface_adapters/presenters/pca_payment_comparison_presenter.py

from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentComparisonResponse,
)
from src.interface_adapters.view_models.pca_payment_comparison_view_model import (
    PcaPaymentComparisonViewModel,
)


class PcaPaymentComparisonPresenter:
    def present(
        self, response: PcaPaymentComparisonResponse
    ) -> PcaPaymentComparisonViewModel:
        return PcaPaymentComparisonViewModel(response=response)
