# path_file: src/gui/streamlit/dependencies/gui_dependencies.py

from dataclasses import dataclass

# --- APPLICATION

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
    PlotlyScatterAreaLineSparklineRenderer,
)
from src.infrastructure.visualization.plotly.candidate_start_trend_renderer import (
    CandidateStartTrendRenderer,
)
from src.infrastructure.visualization.plotly.candidate_end_trend_renderer import (
    CandidateEndTrendRenderer,
)

# --- INTERFACE ADAPTERS

from src.interface_adapters.controllers.startup.startup_controller import (
    StartupController,
)
from src.interface_adapters.controllers.startup.load_dataset_controller import (
    LoadDatasetController,
)
from src.interface_adapters.controllers.episodes.episodes_diagnostics_controller import (
    EpisodesDiagnosticsController,
)
from src.interface_adapters.controllers.episodes.analysis_mattress_controller import (
    MattressSensorEpisodesAnalysisController,
)
from src.interface_adapters.controllers.episodes.mattress_reliability_sections_controller import (
    MattressReliabilitySectionsController,
)

from src.interface_adapters.controllers.analysis.compare_windows_statistics_controller import (
    CompareWindowStatisticsController,
)
from src.interface_adapters.controllers.analysis.analyze_intervals_controller import (
    AnalyzeWindowIntervalsController
)
from src.interface_adapters.controllers.analysis.mattress_analytics_controller import (
    MattressSensorAnalyticsController,
)


# _DEPENDENCIES_KEY = "_gui_dependencies"


# --- MAIN & COMPOSITE ROOT


@dataclass(frozen=True)
class StartupDependency:
    startup_controller: StartupController


@dataclass(frozen=True)
class LoadDatasetDependency:
    load_dataset_controller: LoadDatasetController


@dataclass(frozen=True)
class EpisodeDiagnosticsDependency:
    episode_diagnostics_controller: EpisodesDiagnosticsController


@dataclass(frozen=True)
class MattressSensorEpisodeAnalysisDependency:
    mattress_pad_episodes_analysis_controller: MattressSensorEpisodesAnalysisController


@dataclass(frozen=True)
class MattressReliabilitySectionsDependency:
    controller: MattressReliabilitySectionsController


@dataclass(frozen=True)
class MattressSensorAnalyticsDependency:
    mattress_pad_analytics_controller: MattressSensorAnalyticsController
    candidate_start_trend_renderer: CandidateStartTrendRenderer
    candidate_end_trend_renderer: CandidateEndTrendRenderer


@dataclass(frozen=True)
class CompareWindowStatisticsDependency:
    compare_window_statistics_controller: CompareWindowStatisticsController


@dataclass(frozen=True)
class AnalyzeWindowIntervalsDependency:
    analyze_intervals_controller: AnalyzeWindowIntervalsController
    line_chart_renderer: PlotlyLineChartRenderer
    scatter_line_chart_renderer: PlotlyScatterLineChartRenderer
    sparkline_chart_renderer: PlotlyScatterAreaLineSparklineRenderer
    raw_timeline_renderer: PlotlyRawEpisodeTimeline
    raw_interval_windows_renderer: RawIntervalWindowsRenderer

    @dataclass(frozen=True)
    class MattressSensorAnalyticsDependency:
        mattress_pad_analytics_controller: MattressSensorAnalyticsController

    """
    def install_gui_dependencies(dependencies: GuiDependencies) -> None:
        st.session_state[_DEPENDENCIES_KEY] = dependencies
    
    
    def get_gui_dependencies() -> GuiDependencies:
        return st.session_state[_DEPENDENCIES_KEY]
    """
