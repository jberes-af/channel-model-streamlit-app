# src/interface_adapters/presenters/data_quality/zero_events_streak_presenter.py

from datetime import date

from src.application.use_cases.episodes.analyze_mattress. \
    analyze_mattress_pad_episodes_dtos import (
    ComparisonStatus,
)
from src.application.use_cases.episodes.analyze_mattress \
    .analyze_mattress_pad_episodes_dtos import (
    ZeroEventRunScope,
    ZeroEventWindowRun,
)
from src.interface_adapters.view_models.data_quality \
    .zero_events_view_models import (
    ZeroEventStreakViewModel,
    ZeroEventScopeGuiViewModel,
)


class ZeroSensorEventsStreakGuiPresenter:
    def present(
            self,
            scope: ZeroEventRunScope,
    ) -> ZeroEventScopeGuiViewModel:
        start = scope.start_date_local
        end = scope.end_date_local
        search_period = (
            self._format_date_range(start, end)
            if start is not None and end is not None
            else "Dates unavailable"
        )

        unavailable_message = None
        if scope.status is ComparisonStatus.UNAVAILABLE:
            unavailable_message = scope.reason or "Zero-event analysis is unavailable."

        return ZeroEventScopeGuiViewModel(
            label=scope.label,
            search_period=search_period,
            requested_window_count=scope.requested_window_count,
            unavailable_message=unavailable_message,
            longest=(
                self._present_streak(scope.longest_run)
                if scope.longest_run is not None
                else None
            ),
            others=tuple(
                self._present_streak(run) for run in scope.other_zero_event_runs
            ),
        )

    def _present_streak(
            self,
            run: ZeroEventWindowRun,
    ) -> ZeroEventStreakViewModel:
        if run.one_raw_interval_covers_full_run:
            evidence = "A raw interval spans the full streak"
        elif run.shared_raw_interval_ids:
            evidence = "A raw interval overlaps every window"
        else:
            evidence = "No single raw interval overlaps every window"

        return ZeroEventStreakViewModel(
            window_start_dates=self._format_date_range(
                run.first_window_start_date_local,
                run.last_window_start_date_local,
            ),
            window_count=run.consecutive_window_count,
            coverage_label=(
                run.reporting_coverage_status.replace("_", " ").capitalize()
            ),
            interval_evidence_label=evidence,
            shared_interval_ids=run.shared_raw_interval_ids,
            full_span_interval_ids=run.raw_interval_ids_covering_full_run,
        )

    @staticmethod
    def _format_date_range(start: date, end: date) -> str:
        if start == end:
            return start.isoformat()
        return f"{start.isoformat()} to {end.isoformat()}"
