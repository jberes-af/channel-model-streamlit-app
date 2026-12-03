# path_file: src/interface_adapters/presenters/timeline/mattress_timeline_helper.py

from datetime import datetime
from zoneinfo import ZoneInfo
from src.application.services.episodes.episode_diagnostics_dtos import (
    RawEpisodeDiagnostics,
    RawEpisodeDiagnosticsResponse,
)
from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
    SelectedWindowComparisons
)
from src.domain.entities.device_entities import SensorStateDefinitionEnum
from src.interface_adapters.view_models.episodes.raw_episode_timeline_view_models import (
    CandidateBoundaryBandViewModel,
    CandidateReferenceComparisonViewModel,
    EvidenceBandViewModel,
    EventMarkerViewModel,
    ReferenceBoundaryDifferenceViewModel,
    ReferenceGapComparisonViewModel,
    ReferenceGapSegmentViewModel,
    RawIntervalViewModel,
)
from src.interface_adapters.presenters.shared_presenter import to_utc


def select_window(
    response: RawEpisodeDiagnosticsResponse,
    selected_window_comparisons: SelectedWindowComparisons | None,
    timezone: ZoneInfo,
) -> tuple[RawEpisodeDiagnostics | None, tuple[CandidateBoundaryBandViewModel, ...]]:
    selected_diagnostic = None
    candidate_boundary_bands: tuple[CandidateBoundaryBandViewModel, ...] = tuple()

    if selected_window_comparisons is None:
        raise ValueError("Selected-window analysis must be precomputed.")
    selected_window_index = selected_window_comparisons.selected_window_index
    if response.diagnostics and selected_window_index is None:
        raise ValueError("A selected diagnostics window is required.")
    if not response.diagnostics and selected_window_index is not None:
        raise ValueError("An empty diagnostics response cannot select a window.")

    if selected_window_index is not None:
        selected_diagnostic = response.diagnostics[selected_window_index]
        candidate_boundary_bands = tuple(
            CandidateBoundaryBandViewModel(
                method=item.method,
                label=item.label,
                start_at_local=(
                    item.start_event.activated_at_utc.astimezone(timezone)
                    if item.start_event else None
                ),
                end_at_local=(
                    item.end_event.activated_at_utc.astimezone(timezone)
                    if item.end_event else None
                ),
                start_event_id=(
                    item.start_event.event_id if item.start_event else None
                ),
                end_event_id=(
                    item.end_event.event_id if item.end_event else None
                ),
                span_seconds=(
                    item.span_seconds
                ),
                outside_event_ids=item.outside_event_ids,
                no_candidate_reason=item.reason,
                inferred_occupied_duration_seconds=(
                    item.inferred_occupied_duration_seconds
                ),
            )
            for item in selected_window_comparisons.candidate_boundary_selections
        )

    return selected_diagnostic, candidate_boundary_bands


def map_timeline(
    response: RawEpisodeDiagnosticsResponse,
    selected_diagnostic: RawEpisodeDiagnostics | None,
    selected_window_comparisons: SelectedWindowComparisons | None,
    timezone: ZoneInfo,
) -> tuple[
    list[RawIntervalViewModel],
    list[EventMarkerViewModel],
    list[EvidenceBandViewModel],
    CandidateReferenceComparisonViewModel | None,
]:
    reference_comparison_view_model = None
    intervals: list[RawIntervalViewModel] = []
    markers: list[EventMarkerViewModel] = []
    bands: list[EvidenceBandViewModel] = []

    if selected_diagnostic is not None:
        window_start = to_utc(selected_diagnostic.window_start_at_utc)
        window_end = to_utc(selected_diagnostic.window_end_at_utc)

        for episode in sorted(
                response.episodes,
                key=lambda e: to_utc(e.start_at_utc),
        ):
            original_start = to_utc(episode.start_at_utc)
            original_end = to_utc(episode.end_at_utc)

            if original_end < original_start:
                raise ValueError("Episode ends before it starts.")

            if original_start == original_end:
                if not window_start <= original_start < window_end:
                    continue
                start = end = original_start
            else:
                start = max(original_start, window_start)
                end = min(original_end, window_end)
                if start >= end:
                    continue

            category = _category(
                episode.start_sensor_state,
                episode.end_sensor_state,
            )
            original_seconds = (
                    original_end - original_start
            ).total_seconds()

            notes: list[str] = []
            if start != original_start or end != original_end:
                notes.append("Clipped to window")
            if original_seconds == 0:
                notes.append("Zero duration")
            if episode.start_sensor_state == episode.end_sensor_state:
                notes.append("Repeated state")
            if category == "off_to_on" and original_seconds > 3600:
                notes.append("Whole gap over 60 minutes")

            intervals.append(
                RawIntervalViewModel(
                    episode_id=episode.episode_id,
                    start_event_id=episode.start_event_id,
                    end_event_id=episode.end_event_id,
                    start_at_local=start.astimezone(timezone),
                    end_at_local=end.astimezone(timezone),
                    start_state=episode.start_sensor_state.value,
                    end_state=episode.end_sensor_state.value,
                    duration_seconds=(end - start).total_seconds(),
                    original_duration_seconds=original_seconds,
                    category=category,
                    notes=tuple(notes),
                )
            )

        markers = [
            EventMarkerViewModel(
                event_id=event.event_id,
                timestamp_local=to_utc(event.activated_at_utc).astimezone(
                    timezone
                ),
                state=event.sensor_state.value,
                source_timestamp_text=event.source_timestamp_text,
                source_state_value=event.source_state_value,
                source_record_locator=event.source_record_locator,
            )
            for event in sorted(
                response.events,
                key=lambda e: to_utc(e.activated_at_utc),
            )
            if window_start <= to_utc(event.activated_at_utc) < window_end
        ]
        assert selected_window_comparisons is not None
        comparison = selected_window_comparisons.reference_comparison
        if comparison is None:
            raise ValueError("Reference comparison must be precomputed.")
        reference_comparison_view_model = CandidateReferenceComparisonViewModel(
            candidate_available=comparison.candidate_available,
            source=comparison.source,
            timing_precision_seconds=comparison.timing_precision_seconds,
            boundary_differences=tuple(
                ReferenceBoundaryDifferenceViewModel(
                    boundary=difference.boundary,
                    candidate_at_local=difference.candidate_at_utc.astimezone(timezone),
                    reference_at_local=difference.reference_at_utc.astimezone(timezone),
                    candidate_minus_reference_seconds=(
                        difference.candidate_minus_reference_seconds
                    ),
                )
                for difference in comparison.boundary_differences
            ),
            gap_comparisons=tuple(
                ReferenceGapComparisonViewModel(
                    raw_interval_id=gap.raw_interval_id,
                    start_at_local=gap.start_at_utc.astimezone(timezone),
                    end_at_local=gap.end_at_utc.astimezone(timezone),
                    duration_seconds=gap.duration_seconds,
                    observed_in_bed_seconds=gap.observed_in_bed_seconds,
                    observed_out_of_bed_seconds=(
                        gap.observed_out_of_bed_seconds
                    ),
                    no_reference_observation_seconds=(
                        gap.no_reference_observation_seconds
                    ),
                    segments=tuple(
                        ReferenceGapSegmentViewModel(
                            raw_interval_id=gap.raw_interval_id,
                            category=segment.category,
                            start_at_local=segment.start_at_utc.astimezone(timezone),
                            end_at_local=segment.end_at_utc.astimezone(timezone),
                            duration_seconds=segment.duration_seconds,
                        )
                        for segment in gap.segments
                    ),
                )
                for gap in comparison.gap_comparisons
            ),
            inferred_occupied_duration_seconds=(
                comparison.inferred_occupied_duration_seconds
            ),
        )

        for period in comparison.no_reference_observation_periods:
            _append_band(
                bands, window_start, window_end, timezone,
                period.start_at_utc,
                period.end_at_utc,
                "reference_unknown",
                "No reference observation",
            )
        for period in comparison.observed_out_of_bed_periods:
            _append_band(
                bands, window_start, window_end, timezone,
                period.start_at_utc,
                period.end_at_utc,
                "reference_out_of_bed",
                response.reference.source if response.reference else "Reference",
            )
        for period in comparison.observed_in_bed_periods:
            _append_band(
                bands, window_start, window_end, timezone,
                period.start_at_utc,
                period.end_at_utc,
                "reference",
                response.reference.source if response.reference else "Reference",
            )

        if response.availability is not None:
            availability = response.availability

            _append_band(
                bands, window_start, window_end, timezone,
                availability.coverage_start_at_utc,
                availability.coverage_end_at_utc,
                "availability_coverage",
                availability.source,
            )

            for period in availability.available_periods:
                # Restrict available bands to the declared evidence window.
                _append_band(
                bands, window_start, window_end, timezone,
                    max(
                        to_utc(period.start_at_utc),
                        to_utc(availability.coverage_start_at_utc),
                    ),
                    min(
                        to_utc(period.end_at_utc),
                        to_utc(availability.coverage_end_at_utc),
                    ),
                    "available",
                    availability.source,
                )

    return intervals, markers, bands, reference_comparison_view_model


def _append_band(
    bands: list[EvidenceBandViewModel],
    window_start: datetime,
    window_end: datetime,
    timezone: ZoneInfo,
    start: datetime,
    end: datetime,
    lane: str,
    label: str,
) -> None:
    start = max(to_utc(start), window_start)
    end = min(to_utc(end), window_end)
    if start < end:
        bands.append(
            EvidenceBandViewModel(
                start_at_local=start.astimezone(timezone),
                end_at_local=end.astimezone(timezone),
                lane=lane,
                label=label,
            )
        )


def whole_gap_minutes(response: RawEpisodeDiagnosticsResponse) -> tuple[float, ...]:
    whole_gaps = tuple()
    if response.diagnostics:
        requested_start = min(
            to_utc(d.window_start_at_utc) for d in response.diagnostics
        )
        requested_end = max(
            to_utc(d.window_end_at_utc) for d in response.diagnostics
        )
        whole_gaps = tuple(
            (to_utc(e.end_at_utc) - to_utc(e.start_at_utc)).total_seconds() / 60
            for e in response.episodes
            if (
                    _category(e.start_sensor_state, e.end_sensor_state)
                    == "off_to_on"
                    and to_utc(e.start_at_utc) < requested_end
                    and to_utc(e.end_at_utc) > requested_start
            )
        )
    return whole_gaps


def _category(start_state, end_state) -> str:
    on = SensorStateDefinitionEnum.ON
    off = SensorStateDefinitionEnum.OFF

    if (start_state, end_state) == (on, off):
        return "on_to_off"
    if (start_state, end_state) == (off, on):
        return "off_to_on"
    return "indeterminate"
