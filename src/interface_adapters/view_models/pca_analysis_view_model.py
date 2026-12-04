# src/interface_adapters/view_models/pca_analysis_view_model.py

from dataclasses import dataclass

from src.application.use_cases.pca import PcaAnalysisResponse


@dataclass(frozen=True)
class PcaAnalysisViewModel:
    response: PcaAnalysisResponse




