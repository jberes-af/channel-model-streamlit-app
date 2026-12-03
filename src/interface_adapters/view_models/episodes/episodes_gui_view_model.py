# path-file: src/interface_adapters/view_models/episodes/episodes_gui_view_model.py

from dataclasses import dataclass

from src.application.services.calculations.calculation_enums import (
    WindowIntervalMetrics,
)
from src.interface_adapters.view_models.common.charts_view_model import (
    ScatterLineChartViewModel,
)
from src.interface_adapters.view_models.episodes.window_statistics_view_models import (
    MeasureStatisticsViewModel,
)
from src.interface_adapters.view_models.episodes.raw_episode_timeline_view_models import (
    RawEpisodeTimelineViewModel
)
from src.interface_adapters.view_models.episodes.raw_interval_windows_view_models import (
    RawIntervalWindowsViewModel,
)
from src.interface_adapters.view_models.episodes.reporting_window_breakdown_view_models import (
    SensorReportingWindowBreakdownViewModel,
)


@dataclass(frozen=True)
class EpisodeIntervalsChartsViewModel:
    gateway_id: str
    sensor_id: str
    measure: WindowIntervalMetrics
    chart: ScatterLineChartViewModel


@dataclass(frozen=True)
class EpisodeMeasureSectionViewModel:
    gateway_id: str
    sensor_id: str
    measure: WindowIntervalMetrics
    label: str
    chart: ScatterLineChartViewModel | None
    statistics: MeasureStatisticsViewModel | None


@dataclass(frozen=True)
class EpisodesGuiPageViewModel:
    sections: tuple[EpisodeMeasureSectionViewModel, ...]
    timelines: tuple[RawEpisodeTimelineViewModel, ...] = ()
    raw_interval_windows: tuple[RawIntervalWindowsViewModel, ...] = ()
    reporting_window_breakdowns: tuple[SensorReportingWindowBreakdownViewModel, ...] = ()
