# src/interface_adapters/controllers/pca_collection_splits_controller.py

from src.application.use_cases.pca.calculate_pca_collection_splits_use_case import (
    CalculatePcaCollectionSplitsUseCase,
)
from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisRequest,
    PcaAnalysisResponse,
)
from src.application.use_cases.pca.pca_collection_splits_dtos import (
    PcaCollectionSplitsRequest,
)
from src.interface_adapters.presenters.pca_collection_splits_presenter import (
    PcaCollectionSplitsPresenter,
)
from src.interface_adapters.view_models.pca_collection_splits_view_model import (
    PcaCollectionSplitsViewModel,
)

class PcaCollectionSplitsController:
    def __init__(
        self,
        use_case: CalculatePcaCollectionSplitsUseCase,
        presenter: PcaCollectionSplitsPresenter,
    ) -> None:
        self._use_case = use_case
        self._presenter = presenter

    def calculate(
        self,
        *,
        source_simulation_id: int,
        request: PcaAnalysisRequest,
        response: PcaAnalysisResponse,
    ) -> PcaCollectionSplitsViewModel:
        device_response = response.device_service
        if device_response is None:
            raise ValueError("Device-service results are required for collection splits.")
        if (
            device_response.include_device_service_scenario
            != request.include_device_service_scenario
        ):
            raise ValueError("Device-service results do not match the submitted request.")
        calculation_request = PcaCollectionSplitsRequest(
            source_simulation_id=source_simulation_id,
            random_seed=response.random_seed,
            requested_trial_count=response.requested_trial_count,
            valid_trial_count=response.valid_trial_count,
            incomplete_trial_count=response.incomplete_trial_count,
            include_device_service_scenario=(
                request.include_device_service_scenario
            ),
            fixed_ccc_fee_per_patient_month=(
                request.bundled_fee_per_patient_month
            ),
            management_trials=response.management_trial_summaries,
            device_trials=device_response.trials,
        )
        result = self._use_case.execute(calculation_request)
        return self._presenter.present(result)
