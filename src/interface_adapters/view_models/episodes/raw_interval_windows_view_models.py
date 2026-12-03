"""View models for a sensor's multi-window raw interval chart."""

from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class RawIntervalWindowRowViewModel:
    row_index: int
    reporting_date_local: date
    reporting_date_label: str
    start_at_local: datetime
    end_at_local: datetime
    elapsed_window_hours: float


@dataclass(frozen=True)
class RawIntervalWindowSegmentViewModel:
    episode_id: str
    reporting_date_local: date
    row_index: int
    category: str
    category_label: str
    start_state: str
    end_state: str
    start_at_local: datetime
    end_at_local: datetime
    x_start_hours: float
    x_end_hours: float
    clipped_duration_seconds: float
    original_duration_seconds: float


@dataclass(frozen=True)
class RawIntervalWindowEventViewModel:
    event_id: str | None
    reporting_date_local: date
    row_index: int
    state: str
    timestamp_local: datetime
    x_hours: float


@dataclass(frozen=True)
class RawIntervalWindowsViewModel:
    gateway_id: str
    sensor_id: str
    timezone_name: str
    rows: tuple[RawIntervalWindowRowViewModel, ...]
    intervals: tuple[RawIntervalWindowSegmentViewModel, ...]
    events: tuple[RawIntervalWindowEventViewModel, ...]
    x_axis_max_hours: float
