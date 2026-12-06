# src/main/compose_pca_wage_fee_comparison.py

from src.application.use_cases.pca.compare_pca_wage_and_fee_use_case import (
    ComparePcaWageAndFeeUseCase,
)
from src.interface_adapters.controllers.pca_wage_fee_comparison_controller import (
    PcaWageFeeComparisonController,
)
from src.interface_adapters.presenters.pca_wage_fee_comparison_presenter import (
    PcaWageFeeComparisonPresenter,
)


def build_pca_wage_fee_comparison_controller() -> PcaWageFeeComparisonController:
    return PcaWageFeeComparisonController(
        ComparePcaWageAndFeeUseCase(),
        PcaWageFeeComparisonPresenter(),
    )
