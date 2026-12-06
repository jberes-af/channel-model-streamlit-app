# src/interface_adapters/controllers/pca_device_service_controller.py

from types import MappingProxyType

from src.application.use_cases.pca.model_pca_device_service_scenario import (
    ModelPcaDeviceServiceScenario,
)
from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisRequest,
    PcaAnalysisResponse,
)
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceServiceRequest,
    PcaDeviceServiceResponse,
)


class PcaDeviceServiceController:
    def __init__(self, use_case: ModelPcaDeviceServiceScenario) -> None:
        self._use_case = use_case

    def calculate(
        self,
        request: PcaAnalysisRequest,
        response: PcaAnalysisResponse,
    ) -> PcaDeviceServiceResponse:
        device_request = PcaDeviceServiceRequest(
            include_device_service_scenario=request.include_device_service_scenario,
            device_day_band_weights=request.device_day_band_weights,
            device_service_eligibility=request.device_service_eligibility,
            collection_realization=request.collection_realization,
            practitioner_device_collection_share=(
                request.practitioner_device_collection_share
            ),
            ccc_device_collection_share=request.ccc_device_collection_share,
            practitioner_management_collection_share=request.practitioner_collection_share,
            ccc_management_collection_share=request.ccc_collection_share,
            management_collection_factor=(
                request.management_service_eligibility
                * request.qualifying_live_interaction_eligibility
                * request.collection_realization
            ),
            code_prices=MappingProxyType(dict(request.device_code_prices)),
            management_trials=response.management_trial_summaries,
        )
        return self._use_case.execute(device_request)
