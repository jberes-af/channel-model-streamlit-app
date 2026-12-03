# path_file: src/interface_adapters/view_models/data_quality/data_quality_view_models.py

from dataclasses import dataclass
from datetime import datetime

from src.interface_adapters.view_models.common.card_view_models import (
    MetricCardViewModel,
)
from src.interface_adapters.view_models.data_quality.zero_events_view_models import (
    ZeroEventCalendarViewModel,
)
from src.interface_adapters.view_models.data_quality.zero_event_streak_section_view_models import (
    SensorZeroEventStreakViewModel,
)


# --- GUI SCREEN

@dataclass(frozen=True)
class DiagnosticsDataQualityDTO:
    sensor_id: str
    start_at_local: datetime
    end_at_local: datetime
    duplicate_event_count: int
    conflicting_timestamp_count: int
    zero_event_window: bool


@dataclass(frozen=True)
class DiagnosticsDataQualityGuiViewModel:
    zero_events_card_vm: tuple[MetricCardViewModel, ...]
    duplicate_events_card_vm: tuple[MetricCardViewModel, ...]
    conflicting_events_card_vm: tuple[MetricCardViewModel, ...]
    zero_events_calendar_vm: tuple[ZeroEventCalendarViewModel, ...]
    zero_event_streaks: tuple[SensorZeroEventStreakViewModel, ...] = tuple()
