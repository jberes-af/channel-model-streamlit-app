from dataclasses import dataclass


@dataclass(frozen=True)
class ZeroEventStreakItemViewModel:
    window_start_dates: str
    window_count: int
    coverage_label: str
    evidence_summary: str
    shared_interval_ids: tuple[str, ...]
    full_span_interval_ids: tuple[str, ...]


@dataclass(frozen=True)
class ZeroEventScopeSectionViewModel:
    label: str
    search_period: str
    requested_window_count: int
    is_available: bool
    unavailable_reason: str | None
    longest: ZeroEventStreakItemViewModel | None
    others: tuple[ZeroEventStreakItemViewModel, ...]


@dataclass(frozen=True)
class SensorZeroEventStreakViewModel:
    gateway_id: str
    sensor_id: str
    scope: ZeroEventScopeSectionViewModel
