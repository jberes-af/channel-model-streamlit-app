# path_file: src/interface_adapters/view_models/trends/candidate_end_trend_view_model.py

"""
Chart-specific view models for candidate span end-time trends.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CandidateEndTrendRowViewModel:
    window_index: int
    reporting_date_label: str
    tick_label: str


@dataclass(frozen=True)
class CandidateEndTrendPointViewModel:
    x_hours_after_noon: float
    y_window_index: int
    hover_text: str


@dataclass(frozen=True)
class CandidateEndTrendCentroidViewModel:
    target_window_count: int
    label: str
    period_date_label: str
    x_hours_after_noon: float | None
    local_time_label: str
    coverage_label: str
    concentration: float | None
    unavailable_reason: str | None


@dataclass(frozen=True)
class CandidateEndTrendViewModel:
    gateway_id: str
    sensor_id: str
    timezone_label: str
    rows: tuple[CandidateEndTrendRowViewModel, ...]
    points: tuple[CandidateEndTrendPointViewModel, ...]
    centroids: tuple[CandidateEndTrendCentroidViewModel, ...]
