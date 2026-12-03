from dataclasses import replace

from src.application.use_cases.episodes.analyze_mattress.analyze_mattress_pad_episodes_dtos import (
    AnalyzeMattressPadEpisodesResult,
    ComparisonStatus,
    ZeroEventWindowRun,
)
from src.interface_adapters.presenters.data_quality.zero_events_streak_presenter import (
    ZeroSensorEventsStreakGuiPresenter,
)
from src.interface_adapters.view_models.data_quality.zero_event_streak_section_view_models import (
    SensorZeroEventStreakViewModel,
    ZeroEventScopeSectionViewModel,
    ZeroEventStreakItemViewModel,
)
from src.interface_adapters.view_models.data_quality.data_quality_view_models import (
    DiagnosticsDataQualityGuiViewModel,
)
from src.interface_adapters.view_models.data_quality.zero_events_view_models import (
    ZeroEventStreakViewModel,
)


class ZeroEventStreaksSectionPresenter:
    """Adapt mattress episode run scopes for the Data Quality section."""

    def __init__(self) -> None:
        self._scope_presenter = ZeroSensorEventsStreakGuiPresenter()

    def present(
            self,
            analyses: tuple[AnalyzeMattressPadEpisodesResult, ...],
    ) -> tuple[SensorZeroEventStreakViewModel, ...]:
        return tuple(
            self._present_sensor(analysis)
            for analysis in analyses
        )

    def attach_to_page_model(
            self,
            diagnostics_view_model: DiagnosticsDataQualityGuiViewModel,
            analyses: tuple[AnalyzeMattressPadEpisodesResult, ...],
    ) -> DiagnosticsDataQualityGuiViewModel:
        """Return a page model enriched only with the current selection's runs."""
        return replace(
            diagnostics_view_model,
            zero_event_streaks=self.present(analyses),
        )

    def _present_sensor(
            self,
            analysis: AnalyzeMattressPadEpisodesResult,
    ) -> SensorZeroEventStreakViewModel:
        scope = analysis.full_range_zero_event_run
        presented = self._scope_presenter.present(scope)

        return SensorZeroEventStreakViewModel(
            gateway_id=analysis.gateway_id,
            sensor_id=analysis.sensor_id,
            scope=ZeroEventScopeSectionViewModel(
                label=presented.label,
                search_period=presented.search_period,
                requested_window_count=presented.requested_window_count,
                is_available=scope.status is ComparisonStatus.AVAILABLE,
                unavailable_reason=presented.unavailable_message,
                longest=(
                    self._present_run(scope.longest_run, presented.longest)
                    if scope.longest_run is not None and presented.longest is not None
                    else None
                ),
                others=tuple(
                    self._present_run(source, view_model)
                    for source, view_model in zip(
                        scope.other_zero_event_runs, presented.others
                    )
                ),
            ),
        )

    def _present_run(
            self,
            run: ZeroEventWindowRun,
            base: ZeroEventStreakViewModel,
    ) -> ZeroEventStreakItemViewModel:
        # Reuse the established presenter output while keeping evidence
        # wording explicit for this section.
        if run.raw_interval_ids_covering_full_run:
            evidence_summary = (
                "At least one recorded raw interval spans the full streak."
            )
        elif run.shared_raw_interval_ids:
            evidence_summary = (
                "A recorded raw interval contributed time in every window "
                "of the streak, but its bounds do not cover the full streak."
            )
        else:
            evidence_summary = (
                "No single recorded raw interval contributed positive time "
                "to every window of the streak."
            )

        return ZeroEventStreakItemViewModel(
            window_start_dates=base.window_start_dates,
            window_count=base.window_count,
            coverage_label=base.coverage_label,
            evidence_summary=evidence_summary,
            shared_interval_ids=run.shared_raw_interval_ids,
            full_span_interval_ids=run.raw_interval_ids_covering_full_run,
        )
