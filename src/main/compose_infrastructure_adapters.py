# path_file: src/main/compose_infrastructure_adapters.py

from dataclasses import dataclass

# --- INFRASTRUCTURE ADAPTERS

from src.infrastructure.visualization.plotly.line_chart_renderer import (
    PlotlyLineChartRenderer,
)
from src.infrastructure.visualization.plotly.line_scatter_chart_renderer import (
    PlotlyScatterLineChartRenderer
)
from src.infrastructure.visualization.plotly.raw_episode_timeline_renderer import PlotlyRawEpisodeTimeline
from src.infrastructure.visualization.plotly.raw_interval_windows_renderer import (
    RawIntervalWindowsRenderer,
)
from src.infrastructure.visualization.plotly.scatter_area_line_sparkline_renderer import (
    PlotlyScatterAreaLineSparklineRenderer
)
from src.infrastructure.visualization.plotly.candidate_start_trend_renderer import (
    CandidateStartTrendRenderer,
)
from src.infrastructure.visualization.plotly.candidate_end_trend_renderer import (
    CandidateEndTrendRenderer,
)


@dataclass(frozen=True)
class InfrastructureAdaptersContainer:
    line_chart_renderer: PlotlyLineChartRenderer
    scatter_line_chart_renderer: PlotlyScatterLineChartRenderer
    sparkline_chart_renderer: PlotlyScatterAreaLineSparklineRenderer
    raw_timeline_renderer: PlotlyRawEpisodeTimeline
    raw_interval_windows_renderer: RawIntervalWindowsRenderer
    candidate_start_trend_renderer: CandidateStartTrendRenderer
    candidate_end_trend_renderer: CandidateEndTrendRenderer


def build_infrastructure_adapters(
) -> InfrastructureAdaptersContainer:
    return InfrastructureAdaptersContainer(
        line_chart_renderer=PlotlyLineChartRenderer(),
        scatter_line_chart_renderer=PlotlyScatterLineChartRenderer(),
        sparkline_chart_renderer=PlotlyScatterAreaLineSparklineRenderer(),
        raw_timeline_renderer=PlotlyRawEpisodeTimeline(),
        raw_interval_windows_renderer=RawIntervalWindowsRenderer(),
        candidate_start_trend_renderer=CandidateStartTrendRenderer(),
        candidate_end_trend_renderer=CandidateEndTrendRenderer(),
    )
