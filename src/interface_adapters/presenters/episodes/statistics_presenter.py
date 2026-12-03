# path_file: src/interface_adapters/presenters/episodes/statistics_presenter.py

from collections import defaultdict
from datetime import date

from src.application.services.calculations.time_dtos.time_dtos import (
    TimeWindowDefinition,
)
from src.application.services.calculations.time_dtos.time_comparison_definitions import (
    ComparisonWindowsDefinitions,
)
from src.application.services.calculations.calculation_enums import (
    WindowIntervalMetrics,
)
from src.application.services.describe_data.description_dtos import (
    WindowComparisonTextDescription,
)
from src.application.use_cases.analysis.statistics.analyze_window_statistics_dtos import (
    CompareWindowStatisticsResult,
    PeriodStatistics,
    WindowComparisonStatistics,
)
from src.interface_adapters.view_models.episodes \
    .window_statistics_view_models import (
    WindowComparisonDescriptionViewModel,
    MeasureStatisticsViewModel,
    SensorWindowStatisticsViewModel,
    StatisticsTableRowViewModel,
    StatisticsTableViewModel,
)
from src.interface_adapters.view_models.common.charts_view_model import (
    PointViewModel,
    SeriesViewModel,
    ScatterAreaLineSparklineViewModel,
)
from src.interface_adapters.presenters.episodes.comparison_descriptions_presenter import (
    present_comparison_description,
)
from src.interface_adapters.presenters.shared_presenter import (
    MEASURE_LABELS,
    PERIOD_TYPE_BY_DAYS,
    DESCRIPTIVE_ROWS,
    COMPARISON_ROWS,
)

SelectedDescriptivePeriods = dict[
    int, tuple[TimeWindowDefinition, PeriodStatistics]
]
_ALL_WINDOW_DURATIONS = (1, 3, 7, 14, 30, 90, 180)


# _RECENT_WINDOW_DURATIONS = (1, 3, 7, 14)
# _MEDIUM_TERM_WINDOW_DURATIONS = (7, 30, 90, 180)
class WindowStatisticsPresenter:
    def present(
            self,
            result: CompareWindowStatisticsResult,
    ) -> tuple[SensorWindowStatisticsViewModel, ...]:

        descriptions_by_key: dict[
            tuple[str, str, WindowIntervalMetrics, ComparisonWindowsDefinitions],
            WindowComparisonTextDescription,
        ] = {}

        for description in result.period_comparison_description_texts:
            key = (
                description.gateway_id,
                description.sensor_id,
                description.measure,
                description.name,
            )
            if key in descriptions_by_key:
                raise ValueError(f"Duplicate comparison description for {key!r}.")
            descriptions_by_key[key] = description

        sensors: list[SensorWindowStatisticsViewModel] = []

        for sensor in result.sensor_window_statistics:

            by_measure: dict[
                WindowIntervalMetrics, list[WindowComparisonStatistics]
            ] = defaultdict(list)
            descriptions_by_measure: dict[
                WindowIntervalMetrics, list[WindowComparisonDescriptionViewModel]
            ] = defaultdict(list)

            for item in sensor.statistics_comparisons:
                by_measure[item.measure].append(item)

                key = (sensor.gateway_id, sensor.sensor_id, item.measure, item.windows.name)
                description = descriptions_by_key.get(key)
                descriptions_by_measure[item.measure].append(
                    present_comparison_description(
                        description,
                        item,
                        label=_comparison_label(item).replace("\n", " "),
                    )
                )

            sensors.append(
                SensorWindowStatisticsViewModel(
                    gateway_id=sensor.gateway_id,
                    sensor_id=sensor.sensor_id,
                    timezone_name=sensor.timezone_name,

                    measures=tuple(
                        _build_measure_statistics(
                            measure,
                            items,
                            comparison_descriptions=tuple(descriptions_by_measure[measure]),
                        )
                        for measure, items in by_measure.items()
                    ),

                )
            )

        return tuple(sensors)


def _build_descriptive_table(
        periods_by_days: SelectedDescriptivePeriods,
) -> StatisticsTableViewModel:
    periods = tuple(periods_by_days[days] for days in sorted(periods_by_days))

    return StatisticsTableViewModel(
        title="Descriptive Statistics by Period",
        row_header="Statistic",
        columns=tuple(_period_label(window) for window, _ in periods),
        rows=tuple(
            StatisticsTableRowViewModel(
                label=label,
                values=tuple(
                    getattr(period.statistics, field) for _, period in periods
                ),
            )
            for label, field in DESCRIPTIVE_ROWS
        ),
    )


def _period_label(window: TimeWindowDefinition) -> str:
    days: int = window.requested_window_count
    period_type = PERIOD_TYPE_BY_DAYS.get(days)
    if period_type is None:
        return f"{days}-day period"

    return period_type.value.replace("_", " ").replace("previous", "prior").title()


def _format_date_range(start: date, end: date) -> str:
    if start == end:
        return f"{start:%b %d, %Y}"
    if start.year == end.year:
        if start.month == end.month:
            return f"{start:%b %d}–{end:%d, %Y}"
        return f"{start:%b %d}–{end:%b %d, %Y}"
    return f"{start:%b %d, %Y}–{end:%b %d, %Y}"


def _build_comparison_table(
        items: list[WindowComparisonStatistics],
) -> StatisticsTableViewModel:
    rows: list[StatisticsTableRowViewModel] = []

    for label, delta_field, percent_field in COMPARISON_ROWS:
        rows.append(
            StatisticsTableRowViewModel(
                label=f"{label} Δ",
                values=tuple(
                    getattr(item.differences, delta_field) for item in items
                ),
            )
        )
        rows.append(
            StatisticsTableRowViewModel(
                label=f"{label} % Change",
                values=tuple(
                    getattr(item.differences, percent_field) for item in items
                ),
                is_percentage=True,
            )
        )

    return StatisticsTableViewModel(
        title="Evaluation vs. Reference",
        row_header="Comparison Statistic",
        columns=tuple(_comparison_label(item) for item in items),
        rows=tuple(rows),
        column_captions=tuple(
            (
                f"{_comparison_label(item)}: evaluation median "
                f"{_format_statistic(item.evaluation.statistics.median)}; "
                "reference median "
                f"{_format_statistic(item.reference.statistics.median)}"
            )
            for item in items
        ),
    )


def _build_measure_statistics(
        measure: WindowIntervalMetrics,
        items: list[WindowComparisonStatistics],
        *,
        comparison_descriptions: tuple[WindowComparisonDescriptionViewModel, ...] = (),
) -> MeasureStatisticsViewModel:
    periods_by_days: SelectedDescriptivePeriods = (
        _select_descriptive_periods(items)
    )
    chart, chart_caption = _build_all_period_median_chart(periods_by_days)

    return MeasureStatisticsViewModel(
        measure=measure,
        label=MEASURE_LABELS.get(measure, measure.value),
        descriptive=_build_descriptive_table(periods_by_days),
        comparisons=_build_comparison_table(items),
        period_medians_chart=chart,
        period_medians_caption=chart_caption,
        comparison_descriptions=comparison_descriptions,
    )


def _build_all_period_median_chart(
        periods_by_days: SelectedDescriptivePeriods,
) -> tuple[ScatterAreaLineSparklineViewModel | None, str | None]:
    points: list[PointViewModel] = []
    labels: list[str] = []

    for days in _ALL_WINDOW_DURATIONS:
        selected = periods_by_days.get(days)
        if selected is None:
            continue
        _window, period = selected
        median = period.statistics.median
        if median is None:
            continue
        points.append(PointViewModel(x=median, y=len(points)))
        labels.append(str(days))

    if not points:
        return None, None

    lower_bound = upper_bound = None
    reference_minimum = reference_maximum = None
    caption = "Each dot shows the median for the labeled period duration."
    fourteen_day = periods_by_days.get(14)
    if fourteen_day is not None:
        window, period = fourteen_day
        stats = period.statistics
        if stats.count > 0:
            lower_bound, upper_bound = stats.p25, stats.p75
            reference_minimum = stats.minimum_value
            reference_maximum = stats.maximum_value
            date_range = _format_date_range(
                window.start_date_local,
                window.end_date_local,
            )
            contribution = (
                f"{stats.count} of {window.requested_window_count} windows contributed"
            )
            if lower_bound is not None and upper_bound is not None:
                caption = (
                    f"14-day IQR from {date_range} · {contribution} · "
                    f"{lower_bound:g}–{upper_bound:g}"
                )
            else:
                caption = (
                    f"14-day sample from {date_range} · {contribution} · "
                    "IQR unavailable"
                )

    return (
        ScatterAreaLineSparklineViewModel(
            title="Medians by Period Duration (Days)",
            x_axis_label="Median Count per Period",
            y_axis_label="Period (days)",
            x_tick_labels=None,
            y_tick_labels=tuple(labels),
            scatter_series=SeriesViewModel(
                name="Period medians",
                points=tuple(points),
            ),
            lower_bound=lower_bound,
            upper_bound=upper_bound,
            reference_minimum=reference_minimum,
            reference_maximum=reference_maximum,
        ),
        caption,
    )


def _select_descriptive_periods(
        items: list[WindowComparisonStatistics],
) -> SelectedDescriptivePeriods:
    selected: SelectedDescriptivePeriods = {}
    ranks: dict[int, tuple[date, bool]] = {}

    for item in items:
        for window, period, is_evaluation in (
                (item.windows.evaluation, item.evaluation, True),
                (item.windows.reference, item.reference, False),
        ):
            days = window.requested_window_count
            rank = (window.end_date_local, is_evaluation)

            if days not in ranks or rank > ranks[days]:
                selected[days] = (window, period)
                ranks[days] = rank

    return selected


def _comparison_label(item: WindowComparisonStatistics) -> str:
    return (
        item.windows.name.value
        .replace("_vs_", " v\n")
        .replace("_", " ")
        .replace("previous", "prior")
        .replace("preceding", "prior")
        .replace("yesterday", "prior day")
        .title()
        .replace("V", "v")
    )


def _format_statistic(value: int | float | None) -> str:
    return "Unavailable" if value is None else f"{value:g}"
