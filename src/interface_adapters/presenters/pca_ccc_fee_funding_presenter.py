# src/interface_adapters/presenters/pca_ccc_fee_funding_presenter.py

from src.application.use_cases.pca.pca_analysis_dtos import PcaAnalysisResponse
from src.application.use_cases.pca.ccc_fee_funding_analysis import (
    CccFeeFundingAnalysisService,
)
from src.interface_adapters.view_models.pca_ccc_fee_funding_view_model import (
    CccFeeFundingChartPointViewModel,
    CccFeeFundingChartViewModel,
    PcaCccFeeFundingViewModel,
)


class PcaCccFeeFundingPresenter:
    def __init__(self) -> None:
        self._analysis_service = CccFeeFundingAnalysisService()

    def present(self, response: PcaAnalysisResponse) -> PcaCccFeeFundingViewModel:
        analysis = self._analysis_service.analyze(
            trials=response.ccc_fee_funding_trials,
            fee_per_patient_month=response.bundled_fee_per_patient_month,
            incomplete_trial_count=response.incomplete_trial_count,
        )
        chart_points = tuple(
            CccFeeFundingChartPointViewModel(
                allocation_percent=point.allocation_fraction * 100,
                p10_receipts_per_patient=point.p10_receipts_per_patient,
                median_receipts_per_patient=point.median_receipts_per_patient,
                p90_receipts_per_patient=point.p90_receipts_per_patient,
            )
            for point in analysis.curve
        )
        chart = CccFeeFundingChartViewModel(
            fee_per_patient_month=analysis.fee_per_patient_month,
            points=chart_points,
            median_line_intersection_percent=(
                analysis.median_line_intersection_fraction * 100
                if analysis.median_line_intersection_fraction is not None
                else None
            ),
        )
        return PcaCccFeeFundingViewModel(analysis=analysis, chart=chart)
