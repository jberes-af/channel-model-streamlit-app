# src/interface_adapters/view_models/common/charts_view_model.py

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum


class ChartKind(StrEnum):
    BAR = 'bar'
    LINE = "line"
    SCATTER = "scatter"


"""
LINE CHART
"""


@dataclass(frozen=True)
class PointViewModel:
    x: float | int | str
    y: float | int | None


@dataclass(frozen=True)
class SeriesViewModel:
    name: str
    points: Sequence[PointViewModel]
    kind: ChartKind = ChartKind.LINE


@dataclass(frozen=True)
class LineChartViewModel:
    title: str
    x_axis_label: str
    y_axis_label: str
    x_tick_labels: Sequence[str] | None
    y_tick_labels: Sequence[str] | None
    series: Sequence[SeriesViewModel]


"""
BAR CHART
"""


@dataclass(frozen=True)
class BarVM:
    category: str
    value: float | int
    category_label: str
    value_label: str


@dataclass(frozen=True)
class BarChartViewModel:
    title: str
    x_axis_label: str
    y_axis_label: str
    bars: Sequence[BarVM]


@dataclass(frozen=True)
class TriangularDistributionViewModel:
    title: str
    x_axis_label: str
    minimum: float | int
    mode: float | int
    maximum: float | int
    y_axis_label: str = "Probability density"


@dataclass(frozen=True)
class CollectionShareDonutViewModel:
    practitioner_percent: int
    ccc_percent: int
    alerta_family_percent: int


"""
SCATTER CHART
"""


@dataclass(frozen=True)
class ScatterChartVM:
    title: str
    x_axis_label: str
    y_axis_label: str
    x_tick_coords: Sequence[int | float] | None
    y_tick_coords: Sequence[int | float] | None
    x_tick_labels: Sequence[str] | None
    y_tick_labels: Sequence[str] | None
    series: Sequence[SeriesViewModel]


"""
COMBO SCATTER-LINE CHARTS
"""


@dataclass(frozen=True)
class ScatterLineChartViewModel:
    title: str
    x_axis_label: str
    y_axis_label: str
    x_tick_labels: Sequence[str] | None
    y_tick_labels: Sequence[str] | None
    scatter_series: Sequence[SeriesViewModel]
    line_series: Sequence[SeriesViewModel]
    x_tick_coords: Sequence[int | float] | None = None
    y_tick_coords: Sequence[int | float] | None = None
    scatter_legend_label: str | None = None
    line_legend_label: str | None = None


@dataclass(frozen=True)
class ScatterAreaLineSparklineViewModel:
    title: str
    x_axis_label: str
    y_axis_label: str
    x_tick_labels: Sequence[str] | None
    y_tick_labels: Sequence[str] | None
    lower_bound: float | None
    upper_bound: float | None
    scatter_series: SeriesViewModel
    reference_minimum: int | float | None = None
    reference_maximum: int | float | None = None
    x_tick_coords: Sequence[int | float] | None = None
    y_tick_coords: Sequence[int | float] | None = None
    scatter_legend_label: str | None = None
    line_legend_label: str | None = None

"""
@dataclass(frozen=True)
class ScatterLineChartPeriodSeriesVM:
    title: str
    x_axis_label: str
    y_axis_label: str
    x_tick_labels: Sequence[str] | None
    y_tick_labels: Sequence[str] | None
    scatter_series_min: Sequence[SeriesVM]
    scatter_series_max: Sequence[SeriesVM]
    line_series: Sequence[SeriesVM]
    x_tick_coords: Sequence[int | float] | None = None
    y_tick_coords: Sequence[int | float] | None = None
"""
