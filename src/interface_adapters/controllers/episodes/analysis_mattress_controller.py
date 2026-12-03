# path-file: src/interface_adapters/controllers/episodes/analysis_mattress_controller.py

from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
    SensorDiagnosticsSummary,
)
from src.application.services.episodes.compare_window_evidence import (
    CompareSelectedWindowEvidenceService,
)
from src.application.use_cases.episodes.analyze_mattress \
    .analyze_mattress_pad_episodes_dtos import (
    FixedBaselineConfig,
    AnalyzeMattressPadEpisodesRequest,
    AnalyzeMattressPadEpisodesResult,
)
from src.application.use_cases.episodes.analyze_mattress \
    .analyze_mattress_pad_episodes_use_case import (
    AnalyzeMattressPadEpisodesUseCase,
)
from src.interface_adapters.controllers.shared.episodes_controller_dtos import (
    MattressEpisodesControllerResult,
)
from src.interface_adapters.presenters.episodes.timeline.mattress_timeline_presenter import (
    RawEpisodeTimelinePresenter
)
from src.interface_adapters.view_models.episodes.raw_episode_timeline_view_models import (
    RawEpisodeTimelineViewModel
)


class MattressSensorEpisodesAnalysisController:

    def __init__(
            self,
            use_case: AnalyzeMattressPadEpisodesUseCase,
            episode_timeline_presenter: RawEpisodeTimelinePresenter,
            selected_window_evidence_service: CompareSelectedWindowEvidenceService,
    ):
        self._use_case = use_case
        self._episode_timeline_presenter = episode_timeline_presenter
        self._selected_window_evidence_service = selected_window_evidence_service

    def run_analyze_mattress_episodes_app(
            self,
            fixed_baseline_config: FixedBaselineConfig | None,
            sensor_ids: tuple[str, ...],
            diagnostic_summaries: tuple[SensorDiagnosticsSummary, ...],
    ) -> MattressEpisodesControllerResult:
        diagnostics_by_sensor = {
            summary.sensor_id: summary for summary in diagnostic_summaries
        }
        if len(diagnostics_by_sensor) != len(diagnostic_summaries):
            raise ValueError("Expected one diagnostics summary per sensor ID.")

        analyses: list[AnalyzeMattressPadEpisodesResult] = []
        timelines: list[RawEpisodeTimelineViewModel] = []

        for sensor_id in sensor_ids:
            summary = diagnostics_by_sensor.get(sensor_id)
            if summary is None:
                raise ValueError(f"Missing diagnostics summary for {sensor_id!r}.")

            response = summary.diagnostics_response
            request = AnalyzeMattressPadEpisodesRequest(
                sensor_id=summary.sensor_id,
                gateway_id=summary.gateway_id,
                timezone_name=summary.timezone_name,
                reporting_windows=summary.reporting_windows,
                raw_episode_diagnostics=summary.raw_episode_diagnostics,
                raw_episodes=response.episodes,
                candidate_build_results=summary.candidate_build_results,
                fixed_baseline=fixed_baseline_config,
            )
            analyses.append(self._use_case.execute(request=request))

            selected = summary.selected_window_comparisons
            if selected is None:
                selected = self._selected_window_evidence_service.compare(response)

            if selected.selected_window_index is not None:
                timelines.append(
                    self._episode_timeline_presenter.present(
                        response=response,
                        selected_window_comparisons=selected,
                    )
                )

        return MattressEpisodesControllerResult(
            mattress_pad_episode_analyses=tuple(analyses),
            episode_timelines_view_model=tuple(timelines),
        )
