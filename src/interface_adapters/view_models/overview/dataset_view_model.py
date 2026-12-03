# path-file: src/interface_adapters/view_models/overview/dataset_view_model.py

from dataclasses import dataclass


@dataclass(frozen=True)
class SensorProfileViewModel:
    sensor_id: str
    sensor_type_label: str
    is_included: bool


@dataclass(frozen=True)
class EventsPerSensorViewModel:
    sensor_id: str
    number_events: int


@dataclass(frozen=True)
class EventsByDatePerSensorViewModel:
    sensor_id: str
    calendar_date: str
    number_events_on: int
    number_events_off: int
    number_events_total: int


@dataclass(frozen=True)
class DatasetViewModel:
    run_label: str
    run_timestamp_utc: str
    gateway_id: str
    gateway_timezone: str
    start_date: str
    end_date: str
    number_calendar_days: str
    number_gateway_sensor_links: str
    number_sensors_analyzed: str
    total_event_count: str
    loaded_event_count: str
    sensor_profiles: tuple[SensorProfileViewModel, ...]
    number_events_per_sensor: tuple[EventsPerSensorViewModel, ...]
    number_events_per_date: tuple[EventsByDatePerSensorViewModel, ...]
