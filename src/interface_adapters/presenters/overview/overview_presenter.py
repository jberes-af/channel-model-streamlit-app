# path-file: src/interface_adapters/presenters/overview/overview_presenter.py

from collections import Counter, defaultdict
from collections.abc import Mapping

from src.domain.entities.device_entities import SensorTypeEnum

from src.application.use_cases.startup.load_data_dtos import (
    SensorEventCountByDate,
    DatasetDescription,
)
from src.interface_adapters.view_models.common.property_field_view_model import (
    PropertyFieldViewModel,
)
from src.interface_adapters.view_models.common.card_view_models import (
    ChartType,
    MetricCardViewModel,
    CardPropertyFieldsViewModel,
)
from src.interface_adapters.view_models.common.card_grid_view_model import (
    CardGridViewModel,
)
from src.interface_adapters.view_models.overview.overview_view_model import (
    TimePeriodViewModel,
    DevicesSummaryViewModel,
    SensorProfileViewModel,
    EventsPerSensorViewModel,
    OverviewViewModel,

    OverviewGuiViewModel,

)
from src.interface_adapters.presenters.shared_presenter import (
    TIMEZONE_LABEL_LOOKUP,
    SENSOR_TYPE_LABEL_LOOKUP,
)


class OverviewGuiPresenter:

    def present(
            self,
            response: DatasetDescription,
    ) -> OverviewGuiViewModel:
        overview: OverviewViewModel = self._build_overview_view_model(
            data=response
        )

        timeframe_card: CardPropertyFieldsViewModel = (
            self._build_timeframe_card(
                timeframe=overview.timeframe
            ))

        devices_card: CardPropertyFieldsViewModel = (
            self._build_devices_card(overview.devices)
        )

        sensor_profiles: CardGridViewModel = (
            self._build_sensor_profiles_grid(
                profiles=overview.sensor_profiles
            )
        )

        event_metrics: tuple[MetricCardViewModel, ...] = (
            self._build_event_metrics(
                events_per_sensor=overview.events_per_sensor,
            )
        )

        return OverviewGuiViewModel(
            timeframe_view_model=timeframe_card,
            devices_card=devices_card,
            sensor_profiles_grid=sensor_profiles,
            event_metrics=event_metrics,
        )

    @staticmethod
    def _build_timeframe_card(
            timeframe: TimePeriodViewModel,
    ) -> CardPropertyFieldsViewModel:
        return CardPropertyFieldsViewModel(
            title="Time Period",
            property_fields=(
                PropertyFieldViewModel("Start Date", timeframe.start_date),
                PropertyFieldViewModel("End Date", timeframe.end_date),
                PropertyFieldViewModel("Calendar Days", timeframe.number_calendar_days),
                PropertyFieldViewModel("Time Zone", timeframe.gateway_timezone),
            ),
        )

    @staticmethod
    def _build_devices_card(
            devices: DevicesSummaryViewModel,
    ) -> CardPropertyFieldsViewModel:
        return CardPropertyFieldsViewModel(
            title="Devices",
            id="overview_devices",
            property_fields=(
                PropertyFieldViewModel(
                    label="Gateway ID",
                    value=devices.gateway_id,
                ),
                PropertyFieldViewModel(
                    label="Sensors Included",
                    value=devices.sensors_included_count,
                ),
                PropertyFieldViewModel(
                    label="Sensors Excluded",
                    value=devices.sensors_excluded_count,
                ),
            ),
        )

    @staticmethod
    def _build_overview_view_model(
            data: DatasetDescription,
    ) -> OverviewViewModel:
        # --- TIMEFRAME

        time_vm = TimePeriodViewModel(
            start_date=data.start_date.strftime("%a, %b %d"),
            end_date=data.end_date.strftime("%a, %b %d"),
            number_calendar_days=f"{data.calendar_day_count:,}",
            gateway_timezone=TIMEZONE_LABEL_LOOKUP.get(data.gateway_timezone, ""),
        )

        # --- DEVICES

        count_total_sensors: int = len(data.sensor_profiles)
        count_sensors_included: int = sum(
            1
            for sensor_profile in data.sensor_profiles
            if sensor_profile.is_included
        )
        count_sensors_excluded: int = (
                count_total_sensors - count_sensors_included
        )

        devices_vm = DevicesSummaryViewModel(
            gateway_id=data.gateway_id,
            sensors_included_count=f"{count_sensors_included:,}",
            sensors_excluded_count=f"{count_sensors_excluded:,}",
        )

        # --- SENSOR PROFILES

        event_counts_by_sensor: Mapping[str, int] = {
            r.sensor_id: r.number_events
            for r in data.total_event_counts_by_sensor
        }

        rejected_count_by_sensor: Counter[str] = Counter(
            event.sensor_id for event in data.rejected_source_events
        )

        type_by_id: Mapping[str, str] = {
            profile.sensor_id: SENSOR_TYPE_LABEL_LOOKUP[profile.sensor_type]
            for profile in data.sensor_profiles
        }

        profiles: tuple[SensorProfileViewModel, ...] = tuple(
            SensorProfileViewModel(
                sensor_id=profile.sensor_id,
                sensor_type_label=type_by_id[profile.sensor_id],
                timeframe_event_count=f"{event_counts_by_sensor.get(profile.sensor_id, 0):,}",
                rejected_event_count=f"{rejected_count_by_sensor[profile.sensor_id]:,}",
                is_included=profile.is_included,
            )
            for profile in data.sensor_profiles
        )

        # --- EVENT COUNT TIME SERIES

        daily_counts_by_sensor: (
            dict[str, list[SensorEventCountByDate]]) = defaultdict(list)

        for record in data.counts_by_sensor_and_date:
            daily_counts_by_sensor[record.sensor_id].append(record)

        window_counts: list[EventsPerSensorViewModel] = []

        for sensor_id, records in sorted(daily_counts_by_sensor.items()):
            ordered = sorted(records, key=lambda record: record.calendar_date)
            counts = tuple(record.number_events_total for record in ordered)

            window_counts.append(
                EventsPerSensorViewModel(
                    sensor_id=sensor_id,
                    sensor_label=type_by_id[sensor_id],
                    total_recorded_events=sum(counts),
                    recorded_events_by_window=counts,
                )
            )

        # --- AGGREGATE VIEW MODEL

        return OverviewViewModel(
            timeframe=time_vm,
            devices=devices_vm,
            sensor_profiles=profiles,
            events_per_sensor=tuple(window_counts),
        )

    @staticmethod
    def _build_event_metrics(
            events_per_sensor: tuple[EventsPerSensorViewModel, ...],
    ) -> tuple[MetricCardViewModel, ...]:
        return tuple(
            MetricCardViewModel(
                label=f"Sensor {sensor.sensor_id} • {sensor.sensor_label}",
                value=f"{sensor.total_recorded_events:,}",
                chart_data=sensor.recorded_events_by_window or None,
                chart_type=ChartType.BAR,
            )
            for sensor in events_per_sensor
        )

    @staticmethod
    def _build_sensor_profiles_grid(
            profiles: tuple[SensorProfileViewModel, ...],
    ) -> CardGridViewModel:
        return CardGridViewModel(
            cards=tuple(
                CardPropertyFieldsViewModel(
                    title=f"Sensor {profile.sensor_id}",
                    id=f"overview_sensor_{profile.sensor_id}",
                    property_fields=(
                        PropertyFieldViewModel(
                            label="Sensor Type",
                            value=profile.sensor_type_label,
                        ),
                        PropertyFieldViewModel(
                            label="Dataset Inclusion",
                            value="Included" if profile.is_included else "Excluded",
                        ),
                        PropertyFieldViewModel(
                            label="Recorded Events",
                            value=profile.timeframe_event_count,
                        ),
                        PropertyFieldViewModel(
                            label="Rejected Records",
                            value=profile.rejected_event_count,
                        ),
                    ),
                )
                for profile in profiles
            ),
        )
