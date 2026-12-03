# path_file: src/interface_adapters/view_models/overview/overview_view_model.py

from dataclasses import dataclass

from src.application.services.describe_data.candidate_span_coverage_dtos import (
    CandidateSpanCoverageText,
)
from src.application.services.describe_data.describe_mattress_metric_reliability_overview import (
    MattressMetricReliabilityOverviewText,
)
from src.interface_adapters.view_models.common.card_view_models import (
    CardPropertyFieldsViewModel,
    MetricCardViewModel,
)
from src.interface_adapters.view_models.common.card_grid_view_model import (
    CardGridViewModel,
)


@dataclass(frozen=True)
class TimePeriodViewModel:
    start_date: str
    end_date: str
    number_calendar_days: str
    gateway_timezone: str


@dataclass(frozen=True)
class DevicesSummaryViewModel:
    gateway_id: str
    sensors_included_count: str
    sensors_excluded_count: str


@dataclass(frozen=True)
class SensorProfileViewModel:
    sensor_id: str
    sensor_type_label: str
    timeframe_event_count: str
    rejected_event_count: str
    is_included: bool


@dataclass(frozen=True)
class EventsPerSensorViewModel:
    sensor_id: str
    sensor_label: str
    total_recorded_events: int
    recorded_events_by_window: tuple[int, ...]  # Oldest to newest.


@dataclass(frozen=True)
class OverviewViewModel:
    timeframe: TimePeriodViewModel
    devices: DevicesSummaryViewModel
    sensor_profiles: tuple[SensorProfileViewModel, ...]
    events_per_sensor: tuple[EventsPerSensorViewModel, ...]


@dataclass(frozen=True)
class OverviewGuiViewModel:
    timeframe_view_model: CardPropertyFieldsViewModel
    devices_card: CardPropertyFieldsViewModel
    sensor_profiles_grid: CardGridViewModel
    event_metrics: tuple[MetricCardViewModel, ...]
    candidate_span_coverages: tuple[CandidateSpanCoverageText, ...] = tuple()
    mattress_metric_reliability: tuple[MattressMetricReliabilityOverviewText, ...] = tuple()
