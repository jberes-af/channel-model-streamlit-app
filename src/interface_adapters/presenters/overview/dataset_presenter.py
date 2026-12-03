# path-file: src/interface_adapters/presenters/overview/dataset_presenter.py

from datetime import datetime, UTC

from src.application.use_cases.startup.load_data_dtos import DatasetDescription
# from src.interface_adapters.views.dataset_views import (
    # DatasetConsoleView,
# )
from src.interface_adapters.view_models.overview.dataset_view_model import (
    SensorProfileViewModel,
    EventsPerSensorViewModel,
    EventsByDatePerSensorViewModel,
    DatasetViewModel,
)


class DatasetConsolePresenter:
    def __init__(
            self,
            # console_view: DatasetConsoleView,
    ) -> None:
        pass
        # self._console_view = console_view

    def present(
            self,
            response: DatasetDescription,
    ) -> DatasetViewModel:
        now_utc_str: str = (datetime.now(UTC)).strftime("%b %d, %Y at %H:%M:%S")

        view_model = DatasetViewModel(
            run_label=response.run_label,
            run_timestamp_utc=now_utc_str,
            gateway_id=response.gateway_id,
            gateway_timezone=response.gateway_timezone,
            start_date=response.start_date.strftime("%a, %b %d, %Y"),
            end_date=response.end_date.strftime("%a, %b %d, %Y"),
            number_calendar_days=f"{response.calendar_day_count:,}",
            number_gateway_sensor_links=(
                f"{response.count_sensors_linked_to_gateways:,}"
            ),
            number_sensors_analyzed=f"{response.count_sensors_analyzed:,}",
            total_event_count=f"{response.total_event_count:,}",
            loaded_event_count=f"{response.loaded_event_count:,}",
            sensor_profiles=tuple(
                SensorProfileViewModel(
                    sensor_id=profile.sensor_id,
                    sensor_type_label=profile.sensor_type.value.title().replace("_", " "),
                    is_included=profile.is_included,
                )
                for profile in response.sensor_profiles
            ),
            number_events_per_sensor=tuple(
                EventsPerSensorViewModel(
                    sensor_id=count.sensor_id,
                    number_events=count.number_events,
                )
                for count in response.total_event_counts_by_sensor
            ),
            number_events_per_date=tuple(
                EventsByDatePerSensorViewModel(
                    sensor_id=count.sensor_id,
                    calendar_date=count.calendar_date.strftime("%a %b %d"),
                    number_events_on=count.number_events_on,
                    number_events_off=count.number_events_off,
                    number_events_total=count.number_events_total,
                )
                for count in sorted(
                    response.counts_by_sensor_and_date,
                    key=lambda item: (item.calendar_date, item.sensor_id),
                )
            ),
        )
        # self._console_view.write_description(view_model)
        return view_model
