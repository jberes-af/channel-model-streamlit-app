"""Map candidate-end application results to chart view models."""

from datetime import datetime

from src.application.use_cases.analysis.mattress.candidate_end_trend_dtos import (
    CandidateEndPeriodCentroid,
    CandidateEndTrendResult,
)
from src.interface_adapters.view_models.trends.candidate_end_trend_view_model import (
    CandidateEndTrendCentroidViewModel,
    CandidateEndTrendPointViewModel,
    CandidateEndTrendRowViewModel,
    CandidateEndTrendViewModel,
)

MAX_DISPLAYED_WINDOWS = 30
_SECONDS_FROM_MIDNIGHT_TO_NOON = 12 * 3600


class CandidateEndTrendPresenter:
    def present(
        self,
        results: tuple[CandidateEndTrendResult, ...],
    ) -> tuple[CandidateEndTrendViewModel, ...]:
        return tuple(_present_sensor(result) for result in results)


def _present_sensor(result: CandidateEndTrendResult) -> CandidateEndTrendViewModel:
    observations = result.observations[-MAX_DISPLAYED_WINDOWS:]
    count = len(observations)
    rows: list[CandidateEndTrendRowViewModel] = []
    points: list[CandidateEndTrendPointViewModel] = []

    for index, observation in enumerate(observations, start=1):
        date_label = _format_date(observation.reporting_date_local)
        visible_tick = index == 1 or index == count or index % 5 == 0
        rows.append(CandidateEndTrendRowViewModel(
            window_index=index,
            reporting_date_label=date_label,
            tick_label=date_label if visible_tick else "",
        ))

        end = observation.candidate_end_local
        if end is None:
            continue
        x = _hours_after_noon(end)
        hover = (
            f"Reporting window: {_format_full_date(observation.reporting_date_local)}<br>"
            f"Candidate end: {_format_local_datetime(end)}<br>"
            f"Status: {observation.evaluation_status.value}"
        )
        if observation.exclusion_reason:
            hover += f"<br>Reason: {observation.exclusion_reason}"
        points.append(CandidateEndTrendPointViewModel(
            x_hours_after_noon=x,
            y_window_index=index,
            hover_text=hover,
        ))

    return CandidateEndTrendViewModel(
        gateway_id=result.gateway_id,
        sensor_id=result.sensor_id,
        timezone_label=result.timezone_name,
        rows=tuple(rows),
        points=tuple(points),
        centroids=(
            _present_centroid(result.seven_window_centroid),
            _present_centroid(result.thirty_window_centroid),
        ),
    )


def _present_centroid(
    result: CandidateEndPeriodCentroid,
) -> CandidateEndTrendCentroidViewModel:
    label = f"{result.target_window_count}-window centroid"
    coverage = (
        f"{result.contributing_window_count} ends in "
        f"{result.selected_window_count} selected windows"
    )
    if result.selected_window_count < result.target_window_count:
        coverage += (
            f" ({result.selected_window_count} of "
            f"{result.target_window_count} requested windows; partial history)"
        )

    local_time_label = (
        _format_time(result.center_local_time)
        if result.center_local_time is not None
        else "Unavailable"
    )
    if (
        result.first_reporting_date_local is not None
        and result.last_reporting_date_local is not None
    ):
        period = (
            f"{_format_date(result.first_reporting_date_local)} – "
            f"{_format_date(result.last_reporting_date_local)}"
        )
    else:
        period = "No requested windows"

    x = None
    if result.center_local_time is not None:
        center = result.center_local_time
        seconds = center.hour * 3600 + center.minute * 60 + center.second
        x = _hours_after_noon_seconds(seconds)

    return CandidateEndTrendCentroidViewModel(
        target_window_count=result.target_window_count,
        label=label,
        period_date_label=period,
        x_hours_after_noon=x,
        local_time_label=local_time_label,
        coverage_label=coverage,
        concentration=result.concentration,
        unavailable_reason=result.unavailable_reason,
    )


def _hours_after_noon(value: datetime) -> float:
    seconds = (
        value.hour * 3600
        + value.minute * 60
        + value.second
        + value.microsecond / 1_000_000
    )
    return _hours_after_noon_seconds(seconds)


def _hours_after_noon_seconds(seconds: float) -> float:
    return ((seconds - _SECONDS_FROM_MIDNIGHT_TO_NOON) % 86_400) / 3600


def _format_date(value) -> str:
    return value.strftime("%b %d").replace(" 0", " ")


def _format_full_date(value) -> str:
    return value.strftime("%b %d, %Y").replace(" 0", " ")


def _format_time(value) -> str:
    return value.strftime("%I:%M %p").lstrip("0")


def _format_local_datetime(value: datetime) -> str:
    return value.strftime("%b %d, %Y %I:%M:%S %p %Z %z").replace(" 0", " ")
