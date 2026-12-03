# path-file: src/interface_adapters/controllers/analysis/compare_windows_statistics_controller.py

# --- APPLICATION SERVICES

from src.application.services.calculations.time_dtos.time_comparison_definitions import (
    ComparisonWindowsDefinitions
)
from src.application.services.calculations.calculation_enums import (
    WindowIntervalMetrics
)

# --- APPLICATION USE CASES

from src.application.use_cases.episodes.analyze_mattress \
    .analyze_mattress_pad_episodes_dtos import (
    AnalyzeMattressPadEpisodesResult,
)
from src.application.use_cases.analysis.statistics.analyze_window_statistics_dtos import (
    CompareWindowStatisticsRequest,
    CompareWindowStatisticsResult,
)
from src.application.use_cases.analysis.statistics.analyze_window_statistics_use_case import (
    CompareWindowStatisticsUseCase,
)

# --- INFRASTRUCTURE


# --- INTERFACE ADAPTERS

from src.interface_adapters.view_models.episodes \
    .window_statistics_view_models import (
    SensorWindowStatisticsViewModel,
)
from src.interface_adapters.presenters.episodes.statistics_presenter import (
    WindowStatisticsPresenter,
)


class CompareWindowStatisticsController:
    def __init__(
            self,
            use_case: CompareWindowStatisticsUseCase,
            windows_statistics_presenter: WindowStatisticsPresenter,
            definitions: tuple[ComparisonWindowsDefinitions, ...],
            measures: tuple[WindowIntervalMetrics, ...],

    ) -> None:
        self._use_case = use_case
        self._statistics_presenter = windows_statistics_presenter
        self._definitions = definitions
        self._measures = measures

    def run_compare_windows_statistics_app(
            self,
            analyses: tuple[AnalyzeMattressPadEpisodesResult, ...],
    ) -> tuple[CompareWindowStatisticsResult, tuple[SensorWindowStatisticsViewModel, ...]]:
        # definitions = tuple(ComparisonWindowsDefinitions)
        # measures = tuple(WindowMeasure)

        request = CompareWindowStatisticsRequest(
            analyses=analyses,
            window_definitions=self._definitions,
            measures=self._measures,
        )

        result: CompareWindowStatisticsResult = (
            self._use_case.execute(request=request)
        )

        statistics_view_model = self._statistics_presenter.present(result)

        return result, statistics_view_model
