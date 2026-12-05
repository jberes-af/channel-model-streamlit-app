# src/interface_adapters/controllers/pca_service_fee_controller.py

from src.application.use_cases.pca.assess_pca_service_fee_use_case import (
    AssessPcaServiceFeeUseCase,
    validate_pca_service_fee_request,
)
from src.application.use_cases.pca.pca_analysis_dtos import PcaAnalysisResponse
from src.application.use_cases.pca.pca_service_fee_dtos import (
    PcaServiceFeeAssessmentRequest,
)
from src.interface_adapters.controllers.pca_service_fee_inputs import (
    PcaServiceFeeAssumptions,
)
from src.interface_adapters.presenters.pca_service_fee_presenter import (
    PcaServiceFeePresenter,
)


class PcaServiceFeeController:
    def __init__(
        self,
        use_case: AssessPcaServiceFeeUseCase,
        presenter: PcaServiceFeePresenter,
    ) -> None:
        self._use_case = use_case
        self._presenter = presenter

    def prepare_request(
        self,
        source: PcaAnalysisResponse,
        source_simulation_id: int,
        assumptions: PcaServiceFeeAssumptions,
    ) -> PcaServiceFeeAssessmentRequest:
        request = PcaServiceFeeAssessmentRequest(
            source_simulation_id=source_simulation_id,
            source_simulation_random_seed=source.random_seed,
            source_simulation_requested_trial_count=source.requested_trial_count,
            source_simulation_valid_trial_count=source.valid_trial_count,
            source_simulation_incomplete_trial_count=source.incomplete_trial_count,
            source_simulation_fee_benchmark=source.bundled_fee_per_patient_month,
            source_trials=source.service_fee_trials,
            pca_hourly_wage=assumptions.pca_hourly_wage,
            labor_burden_fraction=assumptions.labor_burden_fraction,
            other_ccc_variable_cost_per_patient=(
                assumptions.other_ccc_variable_cost_per_patient
            ),
            other_ccc_fixed_monthly_cost=assumptions.other_ccc_fixed_monthly_cost,
            ccc_target_margin=assumptions.ccc_target_margin,
            proposed_ccc_fee_per_patient=assumptions.proposed_ccc_fee_per_patient,
            alerta_delivery_cost_per_patient=(
                assumptions.alerta_delivery_cost_per_patient
            ),
            alerta_required_contribution_per_patient=(
                assumptions.alerta_required_contribution_per_patient
            ),
        )
        validate_pca_service_fee_request(request)
        return request

    def assess(self, request: PcaServiceFeeAssessmentRequest) -> None:
        self._presenter.present(self._use_case.execute(request))
