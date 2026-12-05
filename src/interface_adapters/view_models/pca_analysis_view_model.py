# src/interface_adapters/view_models/pca_analysis_view_model.py

from dataclasses import dataclass

from src.application.use_cases.pca import PcaAnalysisResponse
from src.interface_adapters.view_models.pca_ccc_fee_funding_view_model import (
    PcaCccFeeFundingViewModel,
)


@dataclass(frozen=True)
class PcaAnalysisViewModel:
    response: PcaAnalysisResponse
    ccc_fee_funding: PcaCccFeeFundingViewModel




