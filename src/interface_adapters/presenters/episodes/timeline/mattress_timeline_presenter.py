# path_file: src/interface_adapters/presenters/diagnostics/mattress_timeline_presenter.py

from zoneinfo import ZoneInfo
from src.application.services.episodes.episode_diagnostics_dtos import (
    RawEpisodeDiagnostics,
    RawEpisodeDiagnosticsResponse,
)
from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
    SensorDiagnosticsSummary,
    SelectedWindowComparisons,
)
from src.application.use_cases.episodes.analyze_mattress \
    .analyze_mattress_pad_episodes_dtos import (
    AnalyzeMattressPadEpisodesResult
)
from src.interface_adapters.view_models.episodes \
    .raw_episode_timeline_view_models import (
    CandidateGapViewModel,
    CandidateOccupancyViewModel,
    DiagnosticWindowViewModel,
    RawEpisodeTimelineViewModel,
)
from src.interface_adapters.presenters.shared_presenter import (
    TIMEZONE_LABEL_LOOKUP,
    to_utc
)
from src.interface_adapters.presenters.episodes.timeline.mattress_timeline_helper import (
    select_window,
    map_timeline,
    whole_gap_minutes,
)


class RawEpisodeTimelinePresenter:

    def present(
            self,
            response: RawEpisodeDiagnosticsResponse,
            *,
            selected_window_comparisons: SelectedWindowComparisons,
    ) -> RawEpisodeTimelineViewModel:

        timezone = ZoneInfo(response.timezone_name)

        if any(e.sensor_id != response.sensor_id for e in response.events):
            raise ValueError("Events must belong to the requested sensor.")

        if any(e.sensor_id != response.sensor_id for e in response.episodes):
            raise ValueError("Episodes must belong to the requested sensor.")

        if any(d.sensor_id != response.sensor_id for d in response.diagnostics):
            raise ValueError("Diagnostics must belong to the requested sensor.")

        windows = _map_windows(response, timezone)
        candidate_views = _map_candidates(response, timezone)
        selected_diagnostic, candidate_boundary_bands = select_window(
            response, selected_window_comparisons, timezone,
        )
        selected = (
            _map_window(selected_diagnostic, timezone)
            if selected_diagnostic is not None else None
        )
        intervals, markers, bands, reference_comparison_view_model = map_timeline(
            response, selected_diagnostic, selected_window_comparisons, timezone,
        )
        whole_gaps = whole_gap_minutes(response)

        vm = RawEpisodeTimelineViewModel(
            sensor_id=response.sensor_id,
            sensor_type_label=str(response.sensor_type).replace("_", " "),
            timezone_name=response.timezone_name,
            windows=windows,
            selected_window=selected,
            intervals=tuple(intervals),
            events=tuple(markers),
            evidence_bands=tuple(bands),
            whole_gap_durations_minutes=whole_gaps,
            candidate_occupancy=tuple(candidate_views),
            candidate_boundary_bands=candidate_boundary_bands,
            reference_comparison=reference_comparison_view_model,
            timezone_label=TIMEZONE_LABEL_LOOKUP.get(
                response.timezone_name, response.timezone_name
            ),
        )

        return vm


def _map_window(d: RawEpisodeDiagnostics, timezone: ZoneInfo) -> DiagnosticWindowViewModel:
    return DiagnosticWindowViewModel(
        start_at_local=d.window_start_at_utc.astimezone(timezone),
        end_at_local=d.window_end_at_utc.astimezone(timezone),
        event_count=d.event_count,
        interval_count=d.interval_count,
        on_to_off_hours=d.on_to_off.total_seconds / 3600,
        off_to_on_hours=d.off_to_on.total_seconds / 3600,
        indeterminate_hours=d.indeterminate.total_seconds / 3600,
        longest_gap_minutes=_minutes(d.off_to_on.maximum_seconds),
        median_gap_minutes=_minutes(d.off_to_on.median_seconds),
        p90_gap_minutes=_minutes(d.off_to_on.p90_seconds),
        repeated_state_count=d.on_to_on_count + d.off_to_off_count,
        duplicate_event_count=d.duplicate_event_count,
        conflicting_timestamp_count=d.conflicting_timestamp_count,
        zero_duration_count=d.zero_duration_interval_count,
        unbounded_hours=d.unbounded_seconds / 3600,
        gap_bucket_counts=(
            d.off_to_on_duration_buckets.up_to_3_minutes,
            d.off_to_on_duration_buckets.over_3_to_15_minutes,
            d.off_to_on_duration_buckets.over_15_to_60_minutes,
            d.off_to_on_duration_buckets.over_60_minutes,
        ),
        reference_source=d.reference_source,
        reference_timing_precision_seconds=(
            d.reference_timing_precision_seconds
        ),
        disagreement_minutes=_minutes(
            d.reference_disagreement_seconds
        ),
    )


def _map_windows(
        response: RawEpisodeDiagnosticsResponse,
        timezone: ZoneInfo,
) -> tuple[DiagnosticWindowViewModel, ...]:
    windows = tuple(
        _map_window(d, timezone)
        for d in sorted(
            response.diagnostics,
            key=lambda d: to_utc(d.window_start_at_utc),
        )
    )
    return windows


def _map_candidates(
        response: RawEpisodeDiagnosticsResponse,
        timezone: ZoneInfo,
) -> tuple[
    CandidateOccupancyViewModel, ...]:
    if (
            response.candidate_build_results
            and len(response.candidate_build_results) != len(response.diagnostics)
    ):
        raise ValueError(
            "Candidate results must correspond one-to-one with diagnostics."
        )

    candidate_views: list[CandidateOccupancyViewModel] = []
    for diagnostic, result in zip(
            response.diagnostics,
            response.candidate_build_results,
    ):
        candidate = result.candidate
        candidate_views.append(
            CandidateOccupancyViewModel(
                window_start_at_local=(
                    to_utc(diagnostic.window_start_at_utc).astimezone(timezone)
                ),
                candidate_id=candidate.candidate_id if candidate else None,
                no_candidate_reason=(
                    result.no_candidate_reason.value
                    if result.no_candidate_reason else None
                ),
                anchor_rule_version=(
                    candidate.anchor_rule_version if candidate else None
                ),
                span_start_at_local=(
                    candidate.span_start_at_utc.astimezone(timezone)
                    if candidate else None
                ),
                span_end_at_local=(
                    candidate.span_end_at_utc.astimezone(timezone)
                    if candidate else None
                ),
                span_seconds=candidate.span_duration_seconds if candidate else None,
                start_anchor_event_id=(
                    candidate.start_anchor_event_id if candidate else None
                ),
                end_anchor_event_id=(
                    candidate.end_anchor_event_id if candidate else None
                ),
                internal_raw_interval_ids=(
                    candidate.internal_raw_interval_ids
                    if candidate else tuple()
                ),
                boundary_context_interval_ids=(
                    candidate.boundary_context_interval_ids
                    if candidate else tuple()
                ),
                on_to_off_seconds=(
                    candidate.on_to_off_seconds if candidate else None
                ),
                off_to_on_gaps=(
                    tuple(
                        CandidateGapViewModel(
                            raw_interval_id=gap.raw_interval_id,
                            start_at_local=gap.start_at_utc.astimezone(timezone),
                            end_at_local=gap.end_at_utc.astimezone(timezone),
                            duration_seconds=gap.duration_seconds,
                        )
                        for gap in candidate.off_to_on_gaps
                    )
                    if candidate else tuple()
                ),
                off_to_on_gap_total_seconds=(
                    sum(gap.duration_seconds for gap in candidate.off_to_on_gaps)
                    if candidate else None
                ),
                longest_off_to_on_gap_seconds=(
                    max(
                        (gap.duration_seconds for gap in candidate.off_to_on_gaps),
                        default=0.0,
                    )
                    if candidate else None
                ),
                indeterminate_seconds=(
                    candidate.indeterminate_seconds if candidate else None
                ),
                unbounded_seconds=(
                    candidate.unbounded_seconds if candidate else None
                ),
                inferred_occupied_duration_seconds=(
                    candidate.inferred_occupied_duration_seconds
                    if candidate else None
                ),
                reference_source=diagnostic.reference_source,
                reference_timing_precision_seconds=(
                    diagnostic.reference_timing_precision_seconds
                ),
            )
        )
    candidate_views.sort(
        key=lambda candidate: to_utc(candidate.window_start_at_local)
    )
    return tuple(candidate_views)


def _minutes(seconds: float | None) -> float | None:
    return None if seconds is None else seconds / 60
