# src/interface_adapters/presenters/pca_analysis_presenter.py

from src.application.use_cases.pca import PcaAnalysisResponse
from src.interface_adapters.presenters.pca_ccc_fee_funding_presenter import (
    PcaCccFeeFundingPresenter,
)
from src.interface_adapters.ports.view_model_sink import ViewModelSink
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel
from src.interface_adapters.view_models.pca_wage_fee_view_model import (
    PcaWageFeeComparisonViewModel,
)


class PcaAnalysisPresenter:
    def __init__(self, output: ViewModelSink[PcaAnalysisViewModel]) -> None:
        self._output = output
        self._ccc_fee_funding_presenter = PcaCccFeeFundingPresenter()

    def present(
        self,
        response: PcaAnalysisResponse,
        wage_fee_comparison: PcaWageFeeComparisonViewModel,
    ) -> None:
        self._output.set(PcaAnalysisViewModel(
            response=response,
            ccc_fee_funding=self._ccc_fee_funding_presenter.present(response),
            wage_fee_comparison=wage_fee_comparison,
        ))
