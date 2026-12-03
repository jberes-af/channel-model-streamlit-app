"""Prepare full-range reporting-window rows, raw interval clips, and events."""

from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
    SensorDiagnosticsSummary,
)
from src.domain.entities.device_entities import SensorStateDefinitionEnum
from src.interface_adapters.view_models.episodes.raw_interval_windows_view_models import (
    RawIntervalWindowEventViewModel,
    RawIntervalWindowRowViewModel,
    RawIntervalWindowSegmentViewModel,
    RawIntervalWindowsViewModel,
)

_CATEGORY_LABELS = {
    "on_to_off": "ON \u2192 OFF",
    "off_to_on": "OFF \u2192 ON",
    "off_to_off": "OFF \u2192 OFF",
    "on_to_on": "ON \u2192 ON",
    "indeterminate": "Indeterminate",
}


class RawIntervalWindowsPresenter:
    def present(
        self,
        summaries: tuple[SensorDiagnosticsSummary, ...],
    ) -> tuple[RawIntervalWindowsViewModel, ...]:
        return tuple(
            self._present_sensor(summary)
            for summary in summaries
            if summary.diagnostics_response.sensor_type.value == "mattress_pad"
        )

    @staticmethod
    def _present_sensor(
        summary: SensorDiagnosticsSummary,
    ) -> RawIntervalWindowsViewModel:
        response = summary.diagnostics_response
        sensor_id = summary.sensor_id
        timezone = ZoneInfo(summary.timezone_name)
        if response.sensor_id != sensor_id:
            raise ValueError("Diagnostics response must match its sensor summary.")
        if response.timezone_name != summary.timezone_name:
            raise ValueError("Diagnostics response and summary timezones must match.")
        if any(event.sensor_id != sensor_id for event in response.events):
            raise ValueError("Events must belong to the requested sensor.")
        if any(interval.sensor_id != sensor_id for interval in response.episodes):
            raise ValueError("Raw intervals must belong to the requested sensor.")

        windows = tuple(sorted(
            summary.reporting_windows,
            key=lambda item: item.start_at_utc.astimezone(UTC),
        ))
        if len({window.start_at_utc.astimezone(UTC) for window in windows}) != len(windows):
            raise ValueError("Requested reporting windows must be unique.")

        rows: list[RawIntervalWindowRowViewModel] = []
        row_by_date = {}
        for row_index, window in enumerate(windows, start=1):
            start_utc = _utc(window.start_at_utc)
            end_utc = _utc(window.end_at_utc)
            if end_utc <= start_utc:
                raise ValueError("Reporting windows must have positive duration.")
            row = RawIntervalWindowRowViewModel(
                row_index=row_index,
                reporting_date_local=window.start_date_local,
                reporting_date_label=_format_date(window.start_date_local),
                start_at_local=start_utc.astimezone(timezone),
                end_at_local=end_utc.astimezone(timezone),
                elapsed_window_hours=(end_utc - start_utc).total_seconds() / 3600,
            )
            if window.start_date_local in row_by_date:
                raise ValueError("Reporting-window start dates must be unique per sensor.")
            rows.append(row)
            row_by_date[window.start_date_local] = (row, start_utc, end_utc)

        intervals: list[RawIntervalWindowSegmentViewModel] = []
        ordered_intervals = sorted(
            enumerate(response.episodes),
            key=lambda item: (_utc(item[1].start_at_utc), item[0]),
        )
        for _, interval in ordered_intervals:
            interval_start = _utc(interval.start_at_utc)
            interval_end = _utc(interval.end_at_utc)
            if interval_end < interval_start:
                raise ValueError("Raw interval ends before it starts.")
            category = _category(interval.start_sensor_state, interval.end_sensor_state)
            original_seconds = (interval_end - interval_start).total_seconds()

            for row in rows:
                _, window_start, window_end = row_by_date[row.reporting_date_local]
                if interval_start == interval_end:
                    # Zero-duration occurrences use the same half-open rule as events.
                    if not window_start <= interval_start < window_end:
                        continue
                    clipped_start = clipped_end = interval_start
                else:
                    if interval_start >= window_end or interval_end <= window_start:
                        continue
                    clipped_start = max(interval_start, window_start)
                    clipped_end = min(interval_end, window_end)
                    if clipped_start >= clipped_end:
                        continue

                intervals.append(
                    RawIntervalWindowSegmentViewModel(
                        episode_id=interval.episode_id,
                        reporting_date_local=row.reporting_date_local,
                        row_index=row.row_index,
                        category=category,
                        category_label=_CATEGORY_LABELS[category],
                        start_state=_state_label(interval.start_sensor_state),
                        end_state=_state_label(interval.end_sensor_state),
                        start_at_local=clipped_start.astimezone(timezone),
                        end_at_local=clipped_end.astimezone(timezone),
                        x_start_hours=(
                            clipped_start - window_start
                        ).total_seconds() / 3600,
                        x_end_hours=(
                            clipped_end - window_start
                        ).total_seconds() / 3600,
                        clipped_duration_seconds=(
                            clipped_end - clipped_start
                        ).total_seconds(),
                        original_duration_seconds=original_seconds,
                    )
                )

        ordered_events = sorted(
            enumerate(response.events),
            key=lambda item: (_utc(item[1].activated_at_utc), item[0]),
        )
        events: list[RawIntervalWindowEventViewModel] = []
        for _, event in ordered_events:
            event_utc = _utc(event.activated_at_utc)
            for row in rows:
                _, window_start, window_end = row_by_date[row.reporting_date_local]
                if window_start <= event_utc < window_end:
                    events.append(
                        RawIntervalWindowEventViewModel(
                            event_id=event.event_id,
                            reporting_date_local=row.reporting_date_local,
                            row_index=row.row_index,
                            state=_state_label(event.sensor_state),
                            timestamp_local=event_utc.astimezone(timezone),
                            x_hours=(event_utc - window_start).total_seconds() / 3600,
                        )
                    )
                    break

        return RawIntervalWindowsViewModel(
            gateway_id=summary.gateway_id,
            sensor_id=sensor_id,
            timezone_name=summary.timezone_name,
            rows=tuple(rows),
            intervals=tuple(intervals),
            events=tuple(events),
            x_axis_max_hours=max(
                (row.elapsed_window_hours for row in rows),
                default=24.0,
            ),
        )


def _utc(value: datetime) -> datetime:
    if value.utcoffset() is None:
        raise ValueError("Raw interval chart timestamps must be timezone-aware.")
    return value.astimezone(UTC)


def _state_label(state) -> str:
    return state.value if hasattr(state, "value") else str(state or "Unknown")


def _category(start_state, end_state) -> str:
    on = SensorStateDefinitionEnum.ON.value
    off = SensorStateDefinitionEnum.OFF.value
    start = _state_label(start_state)
    end = _state_label(end_state)
    pair = (start, end)
    return {
        (on, off): "on_to_off",
        (off, on): "off_to_on",
        (on, on): "on_to_on",
        (off, off): "off_to_off",
    }.get(pair, "indeterminate")


def _format_date(value) -> str:
    # return value.strftime("%b %d, %Y").replace(" 0", " ")
    return f"{value:%b} {value.day}"