# src/main/compose_pca_analysis.py

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping

from src.application.use_cases.pca.pca_analysis_use_case import RunPcaAnalysisUseCase
from src.interface_adapters.controllers.pca_analysis_controller import PcaAnalysisController
from src.interface_adapters.ports.view_model_sink import ViewModelSink
from src.interface_adapters.presenters.pca_analysis_presenter import PcaAnalysisPresenter
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel
from src.main.compose_pca_wage_fee_comparison import (
    build_pca_wage_fee_comparison_controller,
)
from src.main.compose_pca_device_service import (
    build_pca_device_service_controller,
)
from src.main.compose_pca_collection_splits import (
    build_pca_collection_splits_controller,
)


@dataclass(frozen=True)
class PcaAnalysisDependencies:
    controller: PcaAnalysisController


def build_pca_analysis_dependencies(
    output: ViewModelSink[PcaAnalysisViewModel],
    management_code_prices: Mapping[str, Decimal],
    device_code_prices: Mapping[str, Decimal],
) -> PcaAnalysisDependencies:
    controller = PcaAnalysisController(
        RunPcaAnalysisUseCase(),
        PcaAnalysisPresenter(output),
        management_code_prices,
        device_code_prices,
        build_pca_device_service_controller(),
        build_pca_wage_fee_comparison_controller(),
        build_pca_collection_splits_controller(),
    )
    return PcaAnalysisDependencies(controller=controller)
