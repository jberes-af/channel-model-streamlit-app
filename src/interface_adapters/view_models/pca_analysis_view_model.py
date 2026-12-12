# src/interface_adapters/view_models/pca_analysis_view_model.py

from dataclasses import dataclass

from src.application.use_cases.pca import PcaAnalysisResponse
from src.interface_adapters.view_models.pca_ccc_fee_funding_view_model import (
    PcaCccFeeFundingViewModel,
)
from src.interface_adapters.view_models.pca_wage_fee_view_model import (
    PcaWageFeeComparisonViewModel,
)
from src.interface_adapters.view_models.pca_device_service_view_model import (
    PcaDeviceServiceViewModel,
)
from src.interface_adapters.view_models.pca_collection_splits_view_model import (
    PcaCollectionSplitsViewModel,
)


@dataclass(frozen=True)
class PcaAnalysisViewModel:
    response: PcaAnalysisResponse
    ccc_fee_funding: PcaCccFeeFundingViewModel
    wage_fee_comparison: PcaWageFeeComparisonViewModel
    device_service: PcaDeviceServiceViewModel
    collection_splits: PcaCollectionSplitsViewModel | None = None




