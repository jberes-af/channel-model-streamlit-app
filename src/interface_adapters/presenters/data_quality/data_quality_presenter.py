# path_file: src/interface_adapters/presenters/data_quality/data_quality_presenter.py

from collections.abc import Mapping
from zoneinfo import ZoneInfo

from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
    RawEpisodeDiagnostics,
    RawEpisodeDiagnosticsResponse,
)

from src.interface_adapters.view_models.data_quality.data_quality_view_models import (
    DiagnosticsDataQualityGuiViewModel,
    DiagnosticsDataQualityDTO,
)
from src.interface_adapters.view_models.data_quality.zero_events_view_models import (
    ZeroEventCalendarViewModel,
)
from src.interface_adapters.view_models.common.card_view_models import (
    MetricCardViewModel
)
from src.interface_adapters.presenters.shared_presenter import to_utc


class DiagnosticsDataQualityGuiPresenter:

    def present(
            self,
            responses: tuple[RawEpisodeDiagnosticsResponse, ...],
            zero_events_calendars: tuple[ZeroEventCalendarViewModel, ...],
    ) -> DiagnosticsDataQualityGuiViewModel:

        metrics_by_sensor: dict[str, tuple[DiagnosticsDataQualityDTO, ...]] = (
            self._build_window_metrics_by_sensor(
                responses=responses,
            ))

        metrics_cards: tuple[tuple[MetricCardViewModel, ...], ...] = (
            self._build_gui_view_model(
                metrics_by_sensor
            ))

        return DiagnosticsDataQualityGuiViewModel(
            zero_events_card_vm=metrics_cards[2],
            duplicate_events_card_vm=metrics_cards[0],
            conflicting_events_card_vm=metrics_cards[1],
            zero_events_calendar_vm=zero_events_calendars
        )

    @staticmethod
    def _build_window_metrics_by_sensor(
            responses: tuple[RawEpisodeDiagnosticsResponse, ...],
    ) -> dict[str, tuple[DiagnosticsDataQualityDTO, ...]]:
        timezone_by_sensor: Mapping[str, ZoneInfo] = {
            response.sensor_id: ZoneInfo(response.timezone_name)
            for response in responses
        }

        """
        diagnostic_window_starts: set[datetime] = {
            to_utc(diagnostic.window_start_at_utc)
            for response in responses
            for diagnostic in response.diagnostics
        }
        """

        diagnostics_by_sensor: dict[str, tuple[RawEpisodeDiagnostics, ...]] = {
            response.sensor_id: response.diagnostics
            for response in responses
        }

        results: dict[str, tuple[DiagnosticsDataQualityDTO, ...]] = {}

        for sensor_id, diagnostics in diagnostics_by_sensor.items():
            timezone: ZoneInfo = timezone_by_sensor[sensor_id]

            metrics_rows: list[DiagnosticsDataQualityDTO] = []
            for diagnostic in sorted(diagnostics,
                                     key=lambda item:
                                     to_utc(item.window_start_at_utc),
                                     ):
                metrics_rows.append(
                    DiagnosticsDataQualityDTO(
                        sensor_id=sensor_id,
                        start_at_local=(to_utc(diagnostic.window_start_at_utc)
                                        .astimezone(timezone)),
                        end_at_local=(to_utc(diagnostic.window_end_at_utc)
                                      .astimezone(timezone)),

                        duplicate_event_count=diagnostic.duplicate_event_count,
                        conflicting_timestamp_count=diagnostic.conflicting_timestamp_count,
                        zero_event_window=True if diagnostic.zero_event_window else False
                    )
                )
            results[sensor_id] = tuple(metrics_rows)

        return results

    def _build_gui_view_model(
            self,
            metrics_by_sensor: dict[str, tuple[DiagnosticsDataQualityDTO, ...]],
    ) -> tuple[tuple[MetricCardViewModel, ...], ...]:

        duplicates_cards: list[MetricCardViewModel] = []
        conflicts_cards: list[MetricCardViewModel] = []
        zero_events_cards: list[MetricCardViewModel] = []

        for sensor_id, windows in metrics_by_sensor.items():
            duplicates: int = 0
            conflicts: int = 0
            zero_event_windows: int = 0

            for window in windows:
                duplicates += window.duplicate_event_count
                conflicts += window.conflicting_timestamp_count
                zero_event_windows += int(window.zero_event_window)

            duplicates_cards.append(
                self._build_card(
                    label="Duplicate Events", value=duplicates, sensor=sensor_id)
            )
            conflicts_cards.append(
                self._build_card(
                    label="Conflict Events", value=conflicts, sensor=sensor_id)
            )
            zero_events_cards.append(
                self._build_card(
                    label="Zero Event Windows", value=zero_event_windows, sensor=sensor_id)
            )
        return tuple(duplicates_cards), tuple(conflicts_cards), tuple(zero_events_cards)

    @staticmethod
    def _build_card(
            label: str,
            value: int,
            sensor: str,
    ) -> MetricCardViewModel:
        return MetricCardViewModel(
            label=f"Sensor {sensor}",
            # label=f"{label}: Sensor {sensor}",
            value=f"{value:,}",
            help_text=label,
        )
