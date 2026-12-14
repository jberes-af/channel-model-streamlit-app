# src/interface_adapters/controllers/pca_analysis_controller.py

from dataclasses import replace
from decimal import Decimal
from types import MappingProxyType
from typing import Mapping

from src.application.use_cases.pca.pca_analysis_dtos import PcaAnalysisRequest
from src.application.use_cases.pca.pca_analysis_use_case import RunPcaAnalysisUseCase
from src.application.use_cases.pca.pca_analysis_use_case import validate_request
from src.interface_adapters.controllers.pca_analysis_inputs import PcaAnalysisInputs
from src.interface_adapters.controllers.pca_analysis_inputs import PCA_DEFAULT_INPUTS
from src.interface_adapters.presenters.pca_analysis_presenter import PcaAnalysisPresenter
from src.interface_adapters.controllers.pca_wage_fee_comparison_controller import (
    PcaWageFeeComparisonController,
)
from src.interface_adapters.controllers.pca_device_service_controller import (
    PcaDeviceServiceController,
)
from src.interface_adapters.controllers.pca_collection_splits_controller import (
    PcaCollectionSplitsController,
)


class PcaAnalysisController:
    def __init__(
            self,
            use_case: RunPcaAnalysisUseCase,
            presenter: PcaAnalysisPresenter,
            management_code_prices: Mapping[str, Decimal],
            device_code_prices: Mapping[str, Decimal],
            device_service_controller: PcaDeviceServiceController,
            wage_fee_comparison_controller: PcaWageFeeComparisonController,
            collection_splits_controller: PcaCollectionSplitsController,
    ) -> None:
        self._use_case = use_case
        self._presenter = presenter
        self._management_code_prices = MappingProxyType(dict(management_code_prices))
        self._device_code_prices = MappingProxyType(dict(device_code_prices))
        self._device_service_controller = device_service_controller
        self._wage_fee_comparison_controller = wage_fee_comparison_controller
        self._collection_splits_controller = collection_splits_controller

    def prepare_request(
            self,
            inputs: PcaAnalysisInputs,
    ) -> PcaAnalysisRequest:
        count_distribution = inputs.session_count_distribution
        count_values = (
            count_distribution.minimum,
            count_distribution.mode,
            count_distribution.maximum,
        )
        if any(not value.is_finite() or value != value.to_integral_value()
               for value in count_values):
            raise ValueError("Session-count minimum, mode, and maximum must be integers.")

        duration_distribution = inputs.session_duration_distribution
        return PcaAnalysisRequest(
            weekly_paid_hours=inputs.weekly_paid_hours,
            weeks_per_month=inputs.weeks_per_month,
            productive_time_fraction=inputs.productive_time_fraction,
            coordination_time_fraction=inputs.coordination_time_fraction,
            minimum_sessions_per_patient_month=int(count_distribution.minimum),
            mode_sessions_per_patient_month=int(count_distribution.mode),
            maximum_sessions_per_patient_month=int(count_distribution.maximum),
            minimum_minutes_per_session=duration_distribution.minimum,
            mode_minutes_per_session=duration_distribution.mode,
            maximum_minutes_per_session=duration_distribution.maximum,
            random_seed=inputs.random_seed,
            simulation_trials=inputs.simulation_trials,
            bundled_fee_per_patient_month=inputs.bundled_fee_per_patient_month,
            pca_hourly_wage=inputs.pca_hourly_wage,
            practitioner_collection_share=inputs.practitioner_minutes_collection_share,
            ccc_collection_share=inputs.ccc_minutes_collection_share,
            qualifying_management_time_share=inputs.qualifying_management_time_share,
            management_service_eligibility=inputs.management_service_eligibility,
            qualifying_live_interaction_eligibility=(
                inputs.qualifying_live_interaction_eligibility
            ),
            collection_realization=inputs.collection_realization,
            management_code_prices=MappingProxyType(
                dict(self._management_code_prices)
            ),
            include_device_service_scenario=inputs.include_device_service_scenario,
            device_day_band_weights=inputs.device_day_band_weights,
            device_service_eligibility=inputs.device_service_eligibility,
            practitioner_device_collection_share=(
                inputs.practitioner_device_collection_share
            ),
            ccc_device_collection_share=inputs.ccc_device_collection_share,
            device_code_prices=MappingProxyType(dict(self._device_code_prices)),
        )

    def prepare_default_request(self) -> PcaAnalysisRequest:
        """Build and validate the same request represented by GUI defaults."""
        request = self.prepare_request(PCA_DEFAULT_INPUTS)
        validate_request(request)
        return request

    def calculate(
            self, request: PcaAnalysisRequest, source_simulation_id: int
    ) -> None:
        response = self._use_case.execute(request)
        device_service = self._device_service_controller.calculate(request, response)
        response = replace(response, device_service=device_service)
        comparison = self._wage_fee_comparison_controller.compare(
            source_simulation_id=source_simulation_id,
            request=request,
            response=response,
        )
        collection_splits = self._collection_splits_controller.calculate(
            source_simulation_id=source_simulation_id,
            request=request,
            response=response,
        )
        # The combined result is stored only after both computations succeed.
        self._presenter.present(response, comparison, collection_splits)
