"""Presentation models for per-reporting-window interval evidence."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class WholeWindowIntervalCountRowViewModel:
    reporting_date_local: date
    reporting_date_label: str
    total_intervals: int | None
    on_to_off_count: int | None
    off_to_on_count: int | None
    off_to_off_count: int | None
    on_to_on_count: int | None
    indeterminate_count: int | None


@dataclass(frozen=True)
class CandidateSpanGapRowViewModel:
    reporting_date_local: date
    reporting_date_label: str
    gap_count: int | None
    assessment_status: str


@dataclass(frozen=True)
class SensorReportingWindowBreakdownViewModel:
    gateway_id: str
    sensor_id: str
    timezone_name: str
    whole_window_first_date: date | None
    whole_window_last_date: date | None
    whole_window_rows: tuple[WholeWindowIntervalCountRowViewModel, ...]
    gap_period_label: str
    gap_first_date: date | None
    gap_last_date: date | None
    gap_target_window_count: int | None
    gap_selected_window_count: int
    gap_candidate_span_count: int
    gap_assessed_window_count: int
    gap_total_count: int | None
    gap_rows: tuple[CandidateSpanGapRowViewModel, ...]
    gap_partial_history: bool
