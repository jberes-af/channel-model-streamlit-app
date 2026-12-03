# path_file: src/interface_adapters/presenters/episodes/episodes_gui_page_presenter.py

from src.application.services.calculations.calculation_enums import (
    WindowIntervalMetrics,
)
from src.interface_adapters.presenters.shared_presenter import MEASURE_LABELS
from src.interface_adapters.view_models.common.charts_view_model import (
    ScatterLineChartViewModel,
)
from src.interface_adapters.view_models.episodes.episodes_gui_view_model import (
    EpisodeIntervalsChartsViewModel,
    EpisodeMeasureSectionViewModel,
    EpisodesGuiPageViewModel,
)
from src.interface_adapters.view_models.episodes.window_statistics_view_models import (
    MeasureStatisticsViewModel,
    SensorWindowStatisticsViewModel,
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

SectionKey = tuple[str, str, WindowIntervalMetrics]


class EpisodesGuiPagePresenter:
    def present(
            self,
            *,
            statistics_view_model: tuple[SensorWindowStatisticsViewModel, ...],
            charts_view_model: tuple[EpisodeIntervalsChartsViewModel, ...],
            raw_episodes_timeline_view_model: tuple[RawEpisodeTimelineViewModel, ...],
            raw_interval_windows_view_models: tuple[RawIntervalWindowsViewModel, ...] = (),
            reporting_window_breakdowns: tuple[SensorReportingWindowBreakdownViewModel, ...] = (),
    ) -> EpisodesGuiPageViewModel:

        charts_by_key: dict[SectionKey, ScatterLineChartViewModel] = {}

        for entry in charts_view_model:
            key = (entry.gateway_id, entry.sensor_id, entry.measure)
            if key in charts_by_key:
                raise ValueError(f"Duplicate episode chart for {key!r}.")
            charts_by_key[key] = entry.chart

        statistics_by_key: dict[SectionKey, MeasureStatisticsViewModel] = {}
        for sensor in statistics_view_model:
            for measure_stats in sensor.measures:
                key = (sensor.gateway_id, sensor.sensor_id, measure_stats.measure)
                if key in statistics_by_key:
                    raise ValueError(f"Duplicate episode statistics for {key!r}.")
                statistics_by_key[key] = measure_stats

        # Preserve chart order, then append measures that only have statistics.
        section_keys = dict.fromkeys((*charts_by_key, *statistics_by_key))
        sections: list[EpisodeMeasureSectionViewModel] = []

        for gateway_id, sensor_id, measure in section_keys:
            key = (gateway_id, sensor_id, measure)
            measure_stats = statistics_by_key.get(key)
            label = (
                measure_stats.label
                if measure_stats is not None
                else MEASURE_LABELS.get(measure, measure.value)
            )
            sections.append(
                EpisodeMeasureSectionViewModel(
                    gateway_id=gateway_id,
                    sensor_id=sensor_id,
                    measure=measure,
                    label=label,
                    chart=charts_by_key.get(key),
                    statistics=measure_stats,
                )
            )

        return EpisodesGuiPageViewModel(
            sections=tuple(sections),
            timelines=raw_episodes_timeline_view_model,
            raw_interval_windows=raw_interval_windows_view_models,
            reporting_window_breakdowns=reporting_window_breakdowns,
        )
