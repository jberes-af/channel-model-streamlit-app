# src/interface_adapters/controllers/pca_wage_fee_comparison_controller.py

from src.application.use_cases.pca.pca_analysis_dtos import PcaAnalysisRequest, PcaAnalysisResponse
from src.application.use_cases.pca.compare_pca_wage_and_fee_use_case import (
    ComparePcaWageAndFeeUseCase,
)
from src.application.use_cases.pca.pca_wage_fee_dtos import PcaWageFeeComparisonRequest
from src.interface_adapters.presenters.pca_wage_fee_comparison_presenter import (
    PcaWageFeeComparisonPresenter,
)
from src.interface_adapters.view_models.pca_wage_fee_view_model import (
    PcaWageFeeComparisonViewModel,
)


class PcaWageFeeComparisonController:
    def __init__(
        self,
        use_case: ComparePcaWageAndFeeUseCase,
        presenter: PcaWageFeeComparisonPresenter,
    ) -> None:
        self._use_case = use_case
        self._presenter = presenter

    def compare(
        self,
        *,
        source_simulation_id: int,
        request: PcaAnalysisRequest,
        response: PcaAnalysisResponse,
    ) -> PcaWageFeeComparisonViewModel:
        if response.device_service is None:
            raise ValueError("Device-service results must be prepared before fee pca_comparison.")
        comparison_request = PcaWageFeeComparisonRequest(
            source_simulation_id=source_simulation_id,
            random_seed=response.random_seed,
            requested_trial_count=response.requested_trial_count,
            valid_trial_count=response.valid_trial_count,
            incomplete_trial_count=response.incomplete_trial_count,
            pca_hourly_wage=request.pca_hourly_wage,
            proposed_ccc_fee_per_patient_month=request.bundled_fee_per_patient_month,
            trials=response.service_fee_trials,
            device_trial_results=response.device_service.trials,
        )
        return self._presenter.present(self._use_case.execute(comparison_request))
