# path_file: src/interface_adapters/presenters/charts/rolling_intervals_chart_presenter.py

from math import isfinite

from src.application.services.calculations.calculation_enums import (
    WindowIntervalMetrics,
)
from src.application.use_cases.analysis.window_intervals.analyze_window_intervals_dtos import (
    AnalyzeWindowIntervalsResult,
)
from src.interface_adapters.view_models.common.charts_view_model import (
    LineChartViewModel,
    PointViewModel,
    SeriesViewModel,
)
from src.interface_adapters.presenters.shared_presenter import (
    MEASURE_LABELS,
)

"""
_MEASURE_LABELS = {
    WindowIntervalMetrics.INTERVAL_COUNT: "All Intervals",
    WindowIntervalMetrics.RAW_ON_TO_OFF_COUNT: "ON→OFF Intervals",
    WindowIntervalMetrics.RAW_OFF_TO_ON_GAP_COUNT: "OFF→ON Gaps",
    WindowIntervalMetrics.RAW_OFF_TO_OFF_COUNT: "OFF→OFF Gaps",
    WindowIntervalMetrics.RAW_ON_TO_ON_COUNT: "ON→ON Gaps",
    WindowIntervalMetrics.RAW_INDETERMINATE_COUNT: "Indeterminate",
}
"""


class RollingMeasureChartPresenter:
    def present(
            self,
            result: AnalyzeWindowIntervalsResult,
    ) -> tuple[LineChartViewModel, ...]:

        window_days: int = result.window_days
        measures: tuple[WindowIntervalMetrics, ...] | None = result.measures

        if window_days < 1:
            raise ValueError("window_days must be at least 1.")

        x_values: tuple[str, ...] = tuple(day.isoformat() for day in result.dates_in_window)
        charts: list[LineChartViewModel] = []

        for sensor in result.sensors:
            series: list[SeriesViewModel] = []

            for rolling in sensor.rolling_averages:
                if measures is not None and rolling.measure not in measures:
                    continue

                values = rolling.rolling_values
                if values.ndim != 1 or len(values) != len(x_values):
                    raise ValueError(
                        f"Expected one value per date for "
                        f"{sensor.gateway_id}/{sensor.sensor_id}, "
                        f"measure {rolling.measure.value}."
                    )

                points: list[PointViewModel] = []
                for index, (day, raw_value) in enumerate(
                        zip(x_values, values, strict=True)
                ):
                    value: float = float(raw_value)
                    y: float = (value
                                if index >= window_days - 1 and isfinite(value)
                                else None)
                    points.append(PointViewModel(x=day, y=y))

                label = MEASURE_LABELS.get(
                    rolling.measure,
                    rolling.measure.value,
                )
                series.append(SeriesViewModel(name=label, points=tuple(points)))

            if series:
                charts.append(
                    LineChartViewModel(
                        title=(
                            f"{window_days}-day Rolling Average · "
                            f"{sensor.gateway_id}/{sensor.sensor_id}"
                        ),
                        x_axis_label="Local Start Date",
                        y_axis_label="Average Count per Window",
                        x_tick_labels=None,
                        y_tick_labels=None,
                        series=tuple(series),
                    )
                )

        return tuple(charts)
