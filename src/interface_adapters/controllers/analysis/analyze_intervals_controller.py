# path-file: src/interface_adapters/controllers/analysis/analyze_intervals_controller.py

# --- APPLICATION SERVICES

from src.application.services.calculations.time_dtos.time_comparison_definitions import (
    ComparisonWindowsDefinitions
)

# --- APPLICATION USE CASES

from src.application.use_cases.episodes.analyze_mattress \
    .analyze_mattress_pad_episodes_dtos import (
    AnalyzeMattressPadEpisodesResult,
)
from src.application.use_cases.analysis.window_intervals.analyze_window_intervals_dtos import (
    AnalyzeWindowIntervalsRequest,
    AnalyzeWindowIntervalsResult,
)

from src.application.use_cases.analysis.window_intervals.analyze_window_intervals_use_case import (
    AnalyzeWindowIntervalsUseCase,
)

# --- INFRASTRUCTURE

# --- INTERFACE ADAPTERS

from src.interface_adapters.presenters.episodes.rolling_intervals_chart_presenter import (
    MeasureRollingChartPresenter
)
from src.interface_adapters.view_models.episodes.episodes_gui_view_model import (
    EpisodeIntervalsChartsViewModel,
)


class AnalyzeWindowIntervalsController:
    def __init__(
            self,
            use_case: AnalyzeWindowIntervalsUseCase,
            rolling_chart_presenter: MeasureRollingChartPresenter,
            definitions: tuple[ComparisonWindowsDefinitions, ...],

    ) -> None:
        self._use_case = use_case
        self._rolling_chart_presenter = rolling_chart_presenter
        self._definitions = definitions

    def run_analyze_window_intervals_app(
            self,
            analyses: tuple[AnalyzeMattressPadEpisodesResult, ...],
    ) -> tuple[
        AnalyzeWindowIntervalsResult | None,
        tuple[EpisodeIntervalsChartsViewModel, ...],
    ]:
        request = AnalyzeWindowIntervalsRequest(
            analyses=analyses,
            window_definitions=self._definitions,
        )

        result: AnalyzeWindowIntervalsResult = (
            self._use_case.execute(request=request)
        )

        if result is None:
            return None, ()

        gui_view_model: tuple[EpisodeIntervalsChartsViewModel, ...] = (
            self._rolling_chart_presenter.present(result=result)
        )

        return result, gui_view_model
