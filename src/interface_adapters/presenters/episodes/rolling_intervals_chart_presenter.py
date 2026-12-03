# path_file: src/interface_adapters/presenters/episodes/rolling_intervals_chart_presenter.py

from math import isfinite

import numpy as np
from numpy.typing import NDArray

from src.application.use_cases.analysis.window_intervals.analyze_window_intervals_dtos import (
    AnalyzeWindowIntervalsResult,
)
from src.interface_adapters.presenters.shared_presenter import MEASURE_LABELS
from src.interface_adapters.view_models.common.charts_view_model import (
    PointViewModel,
    ScatterLineChartViewModel,
    SeriesViewModel,
)
from src.interface_adapters.view_models.episodes.episodes_gui_view_model import (
    EpisodeIntervalsChartsViewModel,
)


class MeasureRollingChartPresenter:
    def present(
            self,
            result: AnalyzeWindowIntervalsResult,
    ) -> tuple[EpisodeIntervalsChartsViewModel, ...]:
        window_days = result.window_days
        if window_days < 1:
            raise ValueError("window_days must be at least 1.")

        dates = tuple(day.isoformat() for day in result.dates_in_window)
        if not dates:
            return ()

        results: list[EpisodeIntervalsChartsViewModel] = []

        for sensor in result.sensors:
            sensor_label = f"{sensor.gateway_id}/{sensor.sensor_id}"

            for series in sensor.rolling_averages:
                measure = series.measure
                if result.measures is not None and measure not in result.measures:
                    continue

                label = MEASURE_LABELS.get(measure, measure.value)
                title = f"{label} · {sensor_label}"

                recorded = _build_series(
                    dates=dates,
                    values=series.raw_values,
                    name="Recorded count",
                    chart_title=title,
                )
                rolling = _build_series(
                    dates=dates,
                    values=series.rolling_values,
                    name=f"{window_days}-day rolling average",
                    chart_title=title,
                    leading_placeholders=window_days - 1,
                )

                results.append(
                    EpisodeIntervalsChartsViewModel(
                        gateway_id=sensor.gateway_id,
                        sensor_id=sensor.sensor_id,
                        measure=measure,
                        chart=ScatterLineChartViewModel(
                            title=title,
                            x_axis_label="Local Date",
                            y_axis_label="Count per Window",
                            x_tick_labels=None,
                            y_tick_labels=None,
                            scatter_series=(recorded,),
                            line_series=(rolling,),
                            scatter_legend_label="Recorded",
                            line_legend_label=f"{window_days}-day Rolling Average",
                        )
                    ))

        return tuple(results)


def _build_series(
        *,
        dates: tuple[str, ...],
        values: NDArray[np.float64],
        name: str,
        chart_title: str,
        leading_placeholders: int = 0,
) -> SeriesViewModel:
    if values.ndim != 1 or len(values) != len(dates):
        raise ValueError(f"{chart_title}: {name} requires one value per date.")

    points: list[PointViewModel] = []
    for index, (day, source_value) in enumerate(zip(dates, values, strict=True)):
        value = float(source_value)
        y = value if index >= leading_placeholders and isfinite(value) else None
        points.append(PointViewModel(x=day, y=y))

    return SeriesViewModel(name=name, points=tuple(points))
