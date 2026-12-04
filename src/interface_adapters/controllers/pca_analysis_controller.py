# src/interface_adapters/controllers/pca_analysis_controller.py

from src.application.use_cases.pca.pca_analysis_use_case import (
    RunPcaAnalysisUseCase,
)
from src.application.use_cases.pca import PcaAnalysisRequest
from src.interface_adapters.presenters.pca_analysis_presenter import PcaAnalysisPresenter


class PcaAnalysisController:
    def __init__(self, use_case: RunPcaAnalysisUseCase, presenter: PcaAnalysisPresenter) -> None:
        self._use_case = use_case
        self._presenter = presenter

    def calculate(self, request: PcaAnalysisRequest) -> None:
        self._presenter.present(self._use_case.execute(request))
