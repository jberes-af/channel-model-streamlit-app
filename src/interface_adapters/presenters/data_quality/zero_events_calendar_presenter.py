# src/interface_adapters/presenters/data_quality/zero_events_calendar_presenter.py

from datetime import date
from zoneinfo import ZoneInfo

from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
    RawEpisodeDiagnosticsResponse,
)
from src.interface_adapters.view_models.data_quality \
    .zero_events_view_models import (
    WindowDayStatus,
    WindowDayViewModel,
    ZeroEventCalendarViewModel,
)

from src.interface_adapters.presenters.shared_presenter import to_utc


class ZeroSensorEventsCalendarGuiPresenter:
    def present(
            self,
            response: RawEpisodeDiagnosticsResponse,
            *,
            requested_dates: tuple[date, ...],
    ) -> ZeroEventCalendarViewModel:
        return self._build_zero_event_calendar(
            response=response,
            requested_dates=requested_dates,
        )

    @staticmethod
    def _build_zero_event_calendar(
            response: RawEpisodeDiagnosticsResponse,
            requested_dates: tuple[date, ...],
    ) -> ZeroEventCalendarViewModel:
        timezone = ZoneInfo(response.timezone_name)
        counts_by_day: dict[date, int] = {}

        for row in response.diagnostics:
            day = to_utc(row.window_start_at_utc).astimezone(timezone).date()
            if day in counts_by_day:
                raise ValueError(f"Duplicate diagnostic window for {response.sensor_id}: {day}")
            counts_by_day[day] = row.event_count

        days: list[WindowDayViewModel] = []
        for day in sorted(set(requested_dates)):
            count = counts_by_day.get(day)

            if count is None:
                status = WindowDayStatus.NOT_ASSESSED
            elif count == 0:
                status = WindowDayStatus.ZERO_EVENTS
            else:
                status = WindowDayStatus.RECORDED

            days.append(WindowDayViewModel(day, status, count))

        return ZeroEventCalendarViewModel(
            sensor_id=response.sensor_id,
            timezone_name=response.timezone_name,
            days=tuple(days),
        )
