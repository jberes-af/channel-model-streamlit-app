# path_file: src/interface_adapters/presenters/trends/span_duration_comparison_presenter.py

"""
Map application duration comparisons to Trends display models.
"""

from datetime import date

from src.application.services.describe_data.describe_span_duration_comparison import (
    format_candidate_span_duration_comparison,
)
from src.application.services.episodes.candidate_span_duration_comparison_dtos import (
    CandidateSpanDurationPeriod,
    CandidateSpanDurationComparisonResult,
)
from src.interface_adapters.view_models.trends.span_duration_comparison_view_model import (
    ComparisonPeriodDescriptionViewModel,
    CandidateSpanDurationComparisonViewModel,
)


class CandidateSpanDurationComparisonPresenter:
    def present(
            self,
            results: tuple[CandidateSpanDurationComparisonResult, ...],
    ) -> tuple[CandidateSpanDurationComparisonViewModel, ...]:
        models = []
        seen_sensors: set[tuple[str, str]] = set()
        for result in results:
            key = (result.gateway_id, result.sensor_id)
            if key in seen_sensors:
                raise ValueError(f"Duplicate candidate duration result for {key!r}.")
            seen_sensors.add(key)
            text = format_candidate_span_duration_comparison(result)

            models.append(CandidateSpanDurationComparisonViewModel(
                gateway_id=result.gateway_id,
                sensor_id=result.sensor_id,
                timezone_name=text.timezone_name,
                heading=text.heading,
                recent_line=_build_period_description(
                    label="Evaluation Period",
                    line=result.recent,
                ),
                baseline_line=_build_period_description(
                    label="Comparison Period",
                    line=result.baseline,
                ),
                # recent_line=text.recent_line,
                # baseline_line=text.baseline_line,
                comparison_line=text.comparison_line,
                baseline_middle_half_line=text.baseline_middle_half_line,
                coverage_line=text.coverage_line,
            ))
        return tuple(models)


def _build_period_description(
        label: str,
        line: CandidateSpanDurationPeriod,
) -> ComparisonPeriodDescriptionViewModel:
    return ComparisonPeriodDescriptionViewModel(
        label=label,
        dates_start_end=_date_range(
            line.requested_start_date_local,
            line.requested_end_date_local,
        ),
        median_text=(
            _duration(line.median_duration_seconds)
            if line.median_duration_seconds is not None
            else "unavailable"
        ),

        eligible_requested_windows_ratio=(
            f"Eligible durations {line.eligible_duration_window_count} of "
            f"{line.requested_window_count} requested windows "
            f"({line.loaded_window_count} loaded)."
        ),
    )


"""
    date_range = _date_range(
        period.requested_start_date_local,
        period.requested_end_date_local,
    )
    median_text = (
        _duration(period.median_duration_seconds)
        if period.median_duration_seconds is not None
        else "unavailable"
    )

    line = (
        f"{period.label} · {date_range}: median {median_text}; "
        f"eligible durations {period.eligible_duration_window_count} of "
        f"{period.requested_window_count} requested windows "
        f"({period.loaded_window_count} loaded)."
    )



"""


def _date_range(first: date | None, last: date | None) -> str:
    if first is None or last is None:
        return "no reporting dates available"
    return f"{_date(first)} to {_date(last)}"


def _date(value: date) -> str:
    return f"{value.strftime('%b')} {value.day}"


def _duration(value: float) -> str:
    seconds = round(value)
    sign = "−" if seconds < 0 else ""
    seconds = abs(seconds)
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{sign}{hours}h {minutes}m"
    if minutes:
        return f"{sign}{minutes}m {seconds}s"
    return f"{sign}{seconds}s"
