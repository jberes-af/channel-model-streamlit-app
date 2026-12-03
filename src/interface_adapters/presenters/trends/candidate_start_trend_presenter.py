"""Map candidate-start trend application results to Plotly-oriented models."""

from datetime import datetime

from src.application.use_cases.analysis.mattress.candidate_start_trend_dtos import (
    CandidateStartPeriodCentroid,
    CandidateStartTrendResult,
)
from src.interface_adapters.view_models.trends.candidate_start_trend_view_model import (
    CandidateStartTrendCentroidViewModel,
    CandidateStartTrendPointViewModel,
    CandidateStartTrendRowViewModel,
    CandidateStartTrendViewModel,
)

MAX_DISPLAYED_WINDOWS = 30
_SECONDS_PER_HOUR = 3600
_SECONDS_FROM_MIDNIGHT_TO_NOON = 12 * _SECONDS_PER_HOUR


class CandidateStartTrendPresenter:
    def present(
        self,
        results: tuple[CandidateStartTrendResult, ...],
    ) -> tuple[CandidateStartTrendViewModel, ...]:
        return tuple(_present_sensor(result) for result in results)


def _present_sensor(result: CandidateStartTrendResult) -> CandidateStartTrendViewModel:
    observations = result.observations[-MAX_DISPLAYED_WINDOWS:]
    count = len(observations)
    rows: list[CandidateStartTrendRowViewModel] = []
    points: list[CandidateStartTrendPointViewModel] = []

    for index, observation in enumerate(observations, start=1):
        date_label = _format_date(observation.reporting_date_local)
        visible_tick = index == 1 or index == count or index % 5 == 0
        rows.append(
            CandidateStartTrendRowViewModel(
                window_index=index,
                reporting_date_label=date_label,
                tick_label=date_label if visible_tick else "",
            )
        )

        start = observation.candidate_start_local
        if start is None:
            continue
        x = _hours_after_noon(start)
        hover = (
            f"Reporting window: {_format_full_date(observation.reporting_date_local)}<br>"
            f"Candidate start: {_format_local_datetime(start)}<br>"
            f"Status: {observation.evaluation_status.value}"
        )
        if observation.exclusion_reason:
            hover += f"<br>Reason: {observation.exclusion_reason}"
        points.append(
            CandidateStartTrendPointViewModel(
                x_hours_after_noon=x,
                y_window_index=index,
                hover_text=hover,
            )
        )

    centroids = (
        _present_centroid(result.seven_window_centroid),
        _present_centroid(result.thirty_window_centroid),
    )
    return CandidateStartTrendViewModel(
        gateway_id=result.gateway_id,
        sensor_id=result.sensor_id,
        timezone_label=result.timezone_name,
        rows=tuple(rows),
        points=tuple(points),
        centroids=centroids,
    )


def _present_centroid(
    result: CandidateStartPeriodCentroid,
) -> CandidateStartTrendCentroidViewModel:
    label = f"{result.target_window_count}-window centroid"
    coverage = (
        f"{result.contributing_window_count} starts in "
        f"{result.selected_window_count} selected windows"
    )
    if result.selected_window_count < result.target_window_count:
        coverage += (
            f" ({result.selected_window_count} of "
            f"{result.target_window_count} requested windows; partial history)"
        )

    clock_label = (
        _format_time(result.center_local_time)
        if result.center_local_time is not None
        else "Unavailable"
    )
    if (
        result.first_reporting_date_local is not None
        and result.last_reporting_date_local is not None
    ):
        period_date_label = (
            f"{_format_date(result.first_reporting_date_local)} – "
            f"{_format_date(result.last_reporting_date_local)}"
        )
    else:
        period_date_label = "No requested windows"
    seconds = None
    if result.center_local_time is not None:
        center = result.center_local_time
        seconds = center.hour * 3600 + center.minute * 60 + center.second
    x = None if seconds is None else _hours_after_noon_seconds(seconds)

    return CandidateStartTrendCentroidViewModel(
        target_window_count=result.target_window_count,
        label=label,
        period_date_label=period_date_label,
        x_hours_after_noon=x,
        local_time_label=clock_label,
        coverage_label=coverage,
        concentration=result.concentration,
        unavailable_reason=result.unavailable_reason,
    )


def _hours_after_noon(timestamp: datetime) -> float:
    local_seconds = (
        timestamp.hour * 3600
        + timestamp.minute * 60
        + timestamp.second
        + timestamp.microsecond / 1_000_000
    )
    return _hours_after_noon_seconds(local_seconds)


def _hours_after_noon_seconds(local_seconds: float) -> float:
    return (
        (local_seconds - _SECONDS_FROM_MIDNIGHT_TO_NOON) % 86_400
    ) / _SECONDS_PER_HOUR


def _format_date(value) -> str:
    # return value.strftime("%b %d, %Y").replace(" 0", " ")
    return value.strftime("%b %d").replace(" 0", " ")


def _format_full_date(value) -> str:
    return value.strftime("%b %d, %Y").replace(" 0", " ")


def _format_time(value) -> str:
    return value.strftime("%I:%M %p").lstrip("0")


def _format_local_datetime(value: datetime) -> str:
    return value.strftime("%b %d, %Y %I:%M:%S %p %Z %z").replace(" 0", " ")
