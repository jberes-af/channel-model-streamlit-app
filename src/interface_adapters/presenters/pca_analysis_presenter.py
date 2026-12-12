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
from src.interface_adapters.presenters.pca_device_service_presenter import (
    PcaDeviceServicePresenter,
)
from src.interface_adapters.view_models.pca_collection_splits_view_model import (
    PcaCollectionSplitsViewModel,
)


class PcaAnalysisPresenter:
    def __init__(self, output: ViewModelSink[PcaAnalysisViewModel]) -> None:
        self._output = output
        self._ccc_fee_funding_presenter = PcaCccFeeFundingPresenter()
        self._device_service_presenter = PcaDeviceServicePresenter()

    def present(
        self,
        response: PcaAnalysisResponse,
        wage_fee_comparison: PcaWageFeeComparisonViewModel,
        collection_splits: PcaCollectionSplitsViewModel | None = None,
    ) -> None:
        if response.device_service is None:
            raise ValueError("Device-service scenario results are missing.")
        self._output.set(PcaAnalysisViewModel(
            response=response,
            ccc_fee_funding=self._ccc_fee_funding_presenter.present(response),
            wage_fee_comparison=wage_fee_comparison,
            device_service=self._device_service_presenter.present(response.device_service),
            collection_splits=collection_splits,
        ))
