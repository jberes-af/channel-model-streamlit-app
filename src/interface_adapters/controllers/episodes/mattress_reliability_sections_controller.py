"""Prepare reliability sections shared by Overview and Episodes."""

from src.application.services.episodes.prepare_mattress_metric_reliability_overview import (
    assess_mattress_metric_reliability_for_overview,
    format_mattress_metric_reliability_overview_results,
)
from src.application.use_cases.episodes.analyze_mattress.analyze_mattress_pad_episodes_dtos import (
    AnalyzeMattressPadEpisodesResult,
)
from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
    SensorDiagnosticsSummary,
)
from src.interface_adapters.controllers.episodes.mattress_reliability_sections_controller_dtos import (
    MattressReliabilitySectionsControllerResult,
)
from src.interface_adapters.presenters.episodes.reporting_window_breakdown_presenter import (
    ReportingWindowBreakdownPresenter,
)


class MattressReliabilitySectionsController:
    """Adapt one validated assessment for the Overview and Episodes sections."""

    def __init__(
        self,
        reporting_window_breakdown_presenter: ReportingWindowBreakdownPresenter,
    ) -> None:
        self._reporting_window_breakdown_presenter = (
            reporting_window_breakdown_presenter
        )

    def prepare(
        self,
        *,
        diagnostic_summaries: tuple[SensorDiagnosticsSummary, ...],
        mattress_episode_analyses: tuple[AnalyzeMattressPadEpisodesResult, ...],
    ) -> MattressReliabilitySectionsControllerResult:
        assessments = assess_mattress_metric_reliability_for_overview(
            analyses=mattress_episode_analyses,
            diagnostics_summaries=diagnostic_summaries,
        )
        overview_summaries = format_mattress_metric_reliability_overview_results(
            assessments
        )
        episodes_breakdowns = self._reporting_window_breakdown_presenter.present(
            diagnostics_summaries=diagnostic_summaries,
            reliability_assessments=assessments,
        )
        return MattressReliabilitySectionsControllerResult(
            overview_summaries=overview_summaries,
            episodes_breakdowns=episodes_breakdowns,
        )
