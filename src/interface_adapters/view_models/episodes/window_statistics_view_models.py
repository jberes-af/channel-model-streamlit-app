# path-file: src/interface_adapters/view_models/episodes/window_statistics_view_models.py

from dataclasses import dataclass
from datetime import date

from src.application.services.calculations.calculation_enums import (
    WindowIntervalMetrics,
)
from src.interface_adapters.view_models.common.charts_view_model import (
    ScatterAreaLineSparklineViewModel,
)

Number = int | float


@dataclass(frozen=True)
class StatisticsTableRowViewModel:
    label: str
    values: tuple[Number | None, ...]
    is_percentage: bool = False


@dataclass(frozen=True)
class StatisticsTableViewModel:
    title: str
    row_header: str
    columns: tuple[str, ...]
    rows: tuple[StatisticsTableRowViewModel, ...]
    column_captions: tuple[str, ...] = tuple()


@dataclass(frozen=True)
class ComparisonDescriptionLineViewModel:
    label: str
    text: str


@dataclass(frozen=True)
class WindowComparisonDescriptionViewModel:
    comparison_id: str
    label: str
    evaluation_start_date: date
    evaluation_end_date: date
    evaluation_value: Number | None
    evaluation_requested_window_count: int
    evaluation_contributing_window_count: int
    reference_start_date: date
    reference_end_date: date
    reference_median: Number | None
    reference_requested_window_count: int
    reference_contributing_window_count: int
    median_difference: Number | None
    reference_p25: Number | None
    reference_p75: Number | None
    reference_minimum: Number | None
    reference_maximum: Number | None
    lines: tuple[ComparisonDescriptionLineViewModel, ...]


@dataclass(frozen=True)
class MeasureStatisticsViewModel:
    measure: WindowIntervalMetrics
    label: str
    descriptive: StatisticsTableViewModel
    comparisons: StatisticsTableViewModel
    period_medians_chart: ScatterAreaLineSparklineViewModel | None = None
    period_medians_caption: str | None = None
    comparison_descriptions: tuple[WindowComparisonDescriptionViewModel, ...] = tuple()


@dataclass(frozen=True)
class SensorWindowStatisticsViewModel:
    gateway_id: str
    sensor_id: str
    timezone_name: str
    measures: tuple[MeasureStatisticsViewModel, ...]
