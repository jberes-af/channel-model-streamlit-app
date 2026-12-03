# path_file: src/interface_adapters/view_models/data_quality/zero_events_view_models.py

from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class WindowDayStatus(StrEnum):
    RECORDED = "recorded"
    ZERO_EVENTS = "zero-events"
    NOT_ASSESSED = "not-assessed"


@dataclass(frozen=True)
class WindowDayViewModel:
    start_date_local: date
    status: WindowDayStatus
    recorded_event_count: int | None


@dataclass(frozen=True)
class ZeroEventCalendarViewModel:
    sensor_id: str
    timezone_name: str
    days: tuple[WindowDayViewModel, ...]

    @property
    def zero_event_count(self) -> int:
        return sum(day.status is WindowDayStatus.ZERO_EVENTS
                   for day in self.days)

    @property
    def not_assessed_count(self) -> int:
        return sum(day.status is WindowDayStatus.NOT_ASSESSED
                   for day in self.days)


@dataclass(frozen=True)
class ZeroEventStreakViewModel:
    window_start_dates: str
    window_count: int
    coverage_label: str
    interval_evidence_label: str
    shared_interval_ids: tuple[str, ...]
    full_span_interval_ids: tuple[str, ...]


@dataclass(frozen=True)
class ZeroEventScopeGuiViewModel:
    label: str
    search_period: str
    requested_window_count: int
    unavailable_message: str | None
    longest: ZeroEventStreakViewModel | None
    others: tuple[ZeroEventStreakViewModel, ...]

