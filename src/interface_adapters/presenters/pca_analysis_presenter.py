# src/interface_adapters/presenters/pca_analysis_presenter.py

from src.application.use_cases.pca import PcaAnalysisResponse
from src.interface_adapters.ports.view_model_sink import ViewModelSink
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel


class PcaAnalysisPresenter:
    def __init__(self, output: ViewModelSink[PcaAnalysisViewModel]) -> None:
        self._output = output

    def present(self, response: PcaAnalysisResponse) -> None:
        self._output.set(PcaAnalysisViewModel(response=response))
