# path_file: src/main/compose_presenters.py

from dataclasses import dataclass

# --- INTERFACE ADAPTERS

from src.interface_adapters.presenters.overview.overview_presenter import (
    OverviewGuiPresenter,
)
from src.interface_adapters.presenters.data_quality.data_quality_presenter import (
    DiagnosticsDataQualityGuiPresenter
)
from src.interface_adapters.presenters.data_quality \
    .zero_events_calendar_presenter import (
    ZeroSensorEventsCalendarGuiPresenter
)
from src.interface_adapters.presenters.episodes. \
    timeline.mattress_timeline_presenter import (
    RawEpisodeTimelinePresenter,
)
from src.interface_adapters.presenters.episodes.statistics_presenter import (
    WindowStatisticsPresenter,
)
from src.interface_adapters.presenters.episodes.rolling_intervals_chart_presenter import (
    MeasureRollingChartPresenter
)
from src.interface_adapters.presenters.episodes.reporting_window_breakdown_presenter import (
    ReportingWindowBreakdownPresenter,
)
from src.interface_adapters.presenters.trends.mattress_times_presenter import (
    CandidateTimesPresenter
)
from src.interface_adapters.presenters.trends.trends_gui_page_presenter import (
    TrendsGuiPagePresenter
)
from src.interface_adapters.presenters.trends.candidate_start_trend_presenter import (
    CandidateStartTrendPresenter,
)
from src.interface_adapters.presenters.trends.candidate_end_trend_presenter import (
    CandidateEndTrendPresenter,
)
from src.interface_adapters.presenters.trends.span_duration_comparison_presenter import (
    CandidateSpanDurationComparisonPresenter,
)


@dataclass(frozen=True)
class PresentersContainer:
    dataset_description_presenter: OverviewGuiPresenter
    diagnostics_data_quality_presenter: DiagnosticsDataQualityGuiPresenter
    zero_sensor_events_calendar_presenter: ZeroSensorEventsCalendarGuiPresenter
    interval_timeline_presenter: RawEpisodeTimelinePresenter
    rolling_chart_presenter: MeasureRollingChartPresenter
    windows_statistics_presenter: WindowStatisticsPresenter
    mattress_pad_start_end_times_presenter: CandidateTimesPresenter
    trends_gui_page_presenter: TrendsGuiPagePresenter
    candidate_start_trend_presenter: CandidateStartTrendPresenter
    candidate_end_trend_presenter: CandidateEndTrendPresenter
    reporting_window_breakdown_presenter: ReportingWindowBreakdownPresenter
    candidate_span_duration_comparison_presenter: CandidateSpanDurationComparisonPresenter


def build_presenters(
) -> PresentersContainer:
    return PresentersContainer(
        dataset_description_presenter=OverviewGuiPresenter(),
        diagnostics_data_quality_presenter=DiagnosticsDataQualityGuiPresenter(),
        zero_sensor_events_calendar_presenter=ZeroSensorEventsCalendarGuiPresenter(),
        interval_timeline_presenter=RawEpisodeTimelinePresenter(),
        rolling_chart_presenter=MeasureRollingChartPresenter(),
        windows_statistics_presenter=WindowStatisticsPresenter(),
        mattress_pad_start_end_times_presenter=CandidateTimesPresenter(),
        trends_gui_page_presenter=TrendsGuiPagePresenter(),
        candidate_start_trend_presenter=CandidateStartTrendPresenter(),
        candidate_end_trend_presenter=CandidateEndTrendPresenter(),
        reporting_window_breakdown_presenter=ReportingWindowBreakdownPresenter(),
        candidate_span_duration_comparison_presenter=(
            CandidateSpanDurationComparisonPresenter()
        ),
    )
