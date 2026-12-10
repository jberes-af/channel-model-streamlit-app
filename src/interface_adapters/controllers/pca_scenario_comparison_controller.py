# src/interface_adapters/controllers/pca_scenario_comparison_controller.py

from decimal import Decimal

from src.application.use_cases.pca.compare_pca_scenarios_use_case import (
    ComparePcaScenariosUseCase,
)
from src.application.use_cases.pca.pca_analysis_dtos import PcaAnalysisRequest
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioAllocation,
    PcaScenarioComparisonRequest,
    PcaScenarioComparisonSettings,
)
from src.interface_adapters.presenters.pca_scenario_comparison_presenter import (
    PcaScenarioComparisonPresenter,
)
from src.interface_adapters.view_models.pca_scenario_comparison_view_model import (
    PcaScenarioComparisonViewModel,
)


class PcaScenarioComparisonController:
    def __init__(
        self,
        use_case: ComparePcaScenariosUseCase,
        presenter: PcaScenarioComparisonPresenter,
        settings: PcaScenarioComparisonSettings,
    ) -> None:
        self._use_case = use_case
        self._presenter = presenter
        self.settings = settings

    def prepare_request(
        self,
        base_request: PcaAnalysisRequest,
        *,
        session_count_modes: tuple[int, ...],
        session_duration_modes: tuple[Decimal, ...],
        device_mode_candidates: tuple[str, ...],
        management_allocations_pct: tuple[tuple[int, int], ...],
        device_allocations_pct: tuple[tuple[int, int], ...],
        device_day_band_weights: tuple[Decimal, Decimal, Decimal],
        device_service_eligibility: Decimal,
    ) -> PcaScenarioComparisonRequest:
        settings = self.settings
        if any(value not in settings.session_count_modes for value in session_count_modes):
            raise ValueError("Session-count candidates must come from configured options.")
        if any(value not in settings.session_duration_modes for value in session_duration_modes):
            raise ValueError("Session-duration candidates must come from configured options.")
        if any(value not in settings.device_mode_candidates for value in device_mode_candidates):
            raise ValueError("Device-mode candidates must come from configured options.")
        if any(value not in settings.management_allocations_pct for value in management_allocations_pct):
            raise ValueError("Management allocations must come from configured options.")
        if any(value not in settings.device_allocations_pct for value in device_allocations_pct):
            raise ValueError("Device allocations must come from configured options.")
        return PcaScenarioComparisonRequest(
            base_request=base_request,
            session_count_modes=session_count_modes,
            session_duration_modes=session_duration_modes,
            device_mode_candidates=device_mode_candidates,
            management_allocations=tuple(
                _allocation_from_percentages(value)
                for value in management_allocations_pct
            ),
            device_allocations=tuple(
                _allocation_from_percentages(value)
                for value in device_allocations_pct
            ),
            device_day_band_weights=device_day_band_weights,
            device_service_eligibility=device_service_eligibility,
            trials_per_scenario=settings.trials_per_scenario,
            maximum_scenarios=settings.maximum_scenarios,
        )

    def count_scenarios(self, request: PcaScenarioComparisonRequest) -> int:
        return self._use_case.count_scenarios(request)

    def compare(
        self, request: PcaScenarioComparisonRequest
    ) -> PcaScenarioComparisonViewModel:
        return self._presenter.present(self._use_case.execute(request))


def _allocation_from_percentages(
    values: tuple[int, int],
) -> PcaScenarioAllocation:
    practitioner, ccc = values
    return PcaScenarioAllocation(
        practitioner_share=Decimal(practitioner) / Decimal(100),
        ccc_share=Decimal(ccc) / Decimal(100),
    )
