# path-file: src/interface_adapters/view_models/episodes/raw_episode_timeline_view_models.py

from dataclasses import dataclass
from datetime import datetime

from src.application.use_cases.episodes.analyze_mattress \
    .analyze_mattress_pad_episodes_dtos import (
    AnalyzeMattressPadEpisodesResult,
)

# --- INTERFACE ADAPTERS

from src.interface_adapters.view_models.common.card_view_models import (
    MetricCardViewModel
)
from src.interface_adapters.view_models.common.charts_view_model import (
    ScatterLineChartViewModel,
)
from src.interface_adapters.view_models.episodes \
    .window_statistics_view_models import (
    SensorWindowStatisticsViewModel,
)


@dataclass(frozen=True)
class DiagnosticWindowViewModel:
    start_at_local: datetime
    end_at_local: datetime

    event_count: int
    interval_count: int

    on_to_off_hours: float
    off_to_on_hours: float
    indeterminate_hours: float
    longest_gap_minutes: float | None
    median_gap_minutes: float | None
    p90_gap_minutes: float | None

    repeated_state_count: int
    duplicate_event_count: int
    conflicting_timestamp_count: int
    zero_duration_count: int
    unbounded_hours: float

    gap_bucket_counts: tuple[int, int, int, int]

    reference_source: str | None
    reference_timing_precision_seconds: int | None
    disagreement_minutes: float | None


@dataclass(frozen=True)
class RawIntervalViewModel:
    episode_id: str
    start_event_id: str | None
    end_event_id: str | None
    start_at_local: datetime
    end_at_local: datetime
    start_state: str
    end_state: str

    # Duration inside the selected window.
    duration_seconds: float

    # Whole interval duration, before clipping.
    original_duration_seconds: float

    category: str
    notes: tuple[str, ...]


@dataclass(frozen=True)
class EventMarkerViewModel:
    event_id: str | None
    timestamp_local: datetime
    state: str
    source_timestamp_text: str | None
    source_state_value: str | None
    source_record_locator: str | None


@dataclass(frozen=True)
class EvidenceBandViewModel:
    start_at_local: datetime
    end_at_local: datetime
    lane: str
    label: str


@dataclass(frozen=True)
class CandidateGapViewModel:
    raw_interval_id: str
    start_at_local: datetime
    end_at_local: datetime
    duration_seconds: float


@dataclass(frozen=True)
class CandidateOccupancyViewModel:
    window_start_at_local: datetime
    candidate_id: str | None
    no_candidate_reason: str | None
    anchor_rule_version: str | None
    span_start_at_local: datetime | None
    span_end_at_local: datetime | None
    span_seconds: float | None
    start_anchor_event_id: str | None
    end_anchor_event_id: str | None
    internal_raw_interval_ids: tuple[str, ...]
    boundary_context_interval_ids: tuple[str, ...]
    on_to_off_seconds: float | None
    off_to_on_gaps: tuple[CandidateGapViewModel, ...]
    off_to_on_gap_total_seconds: float | None
    longest_off_to_on_gap_seconds: float | None
    indeterminate_seconds: float | None
    unbounded_seconds: float | None
    inferred_occupied_duration_seconds: float | None
    reference_source: str | None
    reference_timing_precision_seconds: int | None


@dataclass(frozen=True)
class CandidateBoundaryBandViewModel:
    method: str
    label: str
    start_at_local: datetime | None
    end_at_local: datetime | None
    start_event_id: str | None
    end_event_id: str | None
    span_seconds: float | None
    outside_event_ids: tuple[str, ...]
    no_candidate_reason: str | None
    inferred_occupied_duration_seconds: float | None


@dataclass(frozen=True)
class MattressWindowMetricsViewModel:
    start_at_local: datetime
    end_at_local: datetime
    event_count: int
    interval_count: int
    on_to_off_count: int | None
    on_to_off_seconds: float | None
    off_to_on_count: int | None
    off_to_on_total_seconds: float | None
    longest_off_to_on_seconds: float | None
    on_to_on_count: int | None
    on_to_on_seconds: float | None
    off_to_off_count: int | None
    off_to_off_seconds: float | None
    indeterminate_count: int | None
    indeterminate_seconds: float | None
    unbounded_seconds: float
    candidate_result_available: bool
    candidate_metrics_status: str
    candidate_rule_version: str | None
    candidate_id: str | None
    candidate_no_reason: str | None
    candidate_span_seconds: float | None
    candidate_on_to_off_seconds: float | None
    candidate_off_to_on_gap_count: int | None
    candidate_off_to_on_gap_total_seconds: float | None
    candidate_longest_off_to_on_gap_seconds: float | None
    candidate_indeterminate_seconds: float | None
    candidate_unbounded_seconds: float | None
    reporting_coverage_status: str
    reference_availability_status: str
    inferred_occupied_duration_seconds: float | None


@dataclass(frozen=True)
class MattressSensorMetricsSummaryViewModel:
    requested_window_count: int
    windows_with_events: int
    windows_with_candidates: int
    windows_with_raw_on_to_off: int
    windows_with_raw_off_to_on: int
    windows_with_indeterminate_intervals: int
    windows_with_candidate_internal_gaps: int
    windows_with_availability_evidence: int
    inferred_occupied_duration_seconds: float | None


@dataclass(frozen=True)
class ReferenceBoundaryDifferenceViewModel:
    boundary: str
    candidate_at_local: datetime
    reference_at_local: datetime
    candidate_minus_reference_seconds: float


@dataclass(frozen=True)
class ReferenceGapSegmentViewModel:
    raw_interval_id: str
    category: str
    start_at_local: datetime
    end_at_local: datetime
    duration_seconds: float


@dataclass(frozen=True)
class ReferenceGapComparisonViewModel:
    raw_interval_id: str
    start_at_local: datetime
    end_at_local: datetime
    duration_seconds: float
    observed_in_bed_seconds: float
    observed_out_of_bed_seconds: float
    no_reference_observation_seconds: float
    segments: tuple[ReferenceGapSegmentViewModel, ...]


@dataclass(frozen=True)
class CandidateReferenceComparisonViewModel:
    candidate_available: bool
    source: str | None
    timing_precision_seconds: int | None
    boundary_differences: tuple[ReferenceBoundaryDifferenceViewModel, ...]
    gap_comparisons: tuple[ReferenceGapComparisonViewModel, ...]
    inferred_occupied_duration_seconds: float | None


@dataclass(frozen=True)
class RawEpisodeTimelineViewModel:
    sensor_id: str
    sensor_type_label: str
    timezone_name: str

    windows: tuple[DiagnosticWindowViewModel, ...]
    selected_window: DiagnosticWindowViewModel | None

    intervals: tuple[RawIntervalViewModel, ...]
    events: tuple[EventMarkerViewModel, ...]
    evidence_bands: tuple[EvidenceBandViewModel, ...]

    # Whole OFF→ON intervals, each counted once across the supplied dataset.
    whole_gap_durations_minutes: tuple[float, ...]
    candidate_occupancy: tuple[CandidateOccupancyViewModel, ...] = tuple()
    candidate_boundary_bands: tuple[CandidateBoundaryBandViewModel, ...] = tuple()
    mattress_metrics_rows: tuple[MattressWindowMetricsViewModel, ...] = tuple()
    mattress_metrics_summary: MattressSensorMetricsSummaryViewModel | None = None
    mattress_pad_metrics_result: AnalyzeMattressPadEpisodesResult | None = None
    reference_comparison: CandidateReferenceComparisonViewModel | None = None
    timezone_label: str | None = None

