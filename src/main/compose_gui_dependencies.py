# path_file: src/main/compose_gui_dependencies.py

from dataclasses import dataclass

# --- GUI

from src.gui.streamlit.dependencies.gui_dependencies import (
    StartupDependency,
    LoadDatasetDependency,
    EpisodeDiagnosticsDependency,
    MattressSensorEpisodeAnalysisDependency,
    MattressReliabilitySectionsDependency,
    CompareWindowStatisticsDependency,
    AnalyzeWindowIntervalsDependency,
    MattressSensorAnalyticsDependency,
)

# --- MAIN

from src.main.compose_infrastructure_adapters import (
    InfrastructureAdaptersContainer
)
from src.main.compose_controllers import ControllersContainer


@dataclass(frozen=True)
class GuiDependenciesContainer:
    startup_dependency: StartupDependency
    load_dataset_dependency: LoadDatasetDependency
    episode_diagnostics_dependency: EpisodeDiagnosticsDependency
    mattress_pad_episode_analysis_dependency: MattressSensorEpisodeAnalysisDependency
    mattress_reliability_sections_dependency: MattressReliabilitySectionsDependency
    compare_window_statistics_dependency: CompareWindowStatisticsDependency
    analyze_window_intervals_dependency: AnalyzeWindowIntervalsDependency
    mattress_sensor_analytics_dependency: MattressSensorAnalyticsDependency


def build_gui_dependencies(
        infrastructure_container: InfrastructureAdaptersContainer,
        controllers_container: ControllersContainer,
) -> GuiDependenciesContainer:
    startup: StartupDependency = StartupDependency(
        startup_controller=controllers_container.startup_controller
    )

    load_dataset = LoadDatasetDependency(
        load_dataset_controller=controllers_container.load_dataset_controller
    )

    episode_diagnostics = EpisodeDiagnosticsDependency(
        episode_diagnostics_controller=(
            controllers_container.episode_diagnostics_controller
        )
    )

    mattress_episodes_analysis = MattressSensorEpisodeAnalysisDependency(
        mattress_pad_episodes_analysis_controller=(
            controllers_container.mattress_pad_episode_analysis_controller
        )
    )

    mattress_reliability_sections = MattressReliabilitySectionsDependency(
        controller=controllers_container.mattress_reliability_sections_controller
    )

    compare_window_stats = CompareWindowStatisticsDependency(
        compare_window_statistics_controller=(
            controllers_container.compare_windows_statistics_controller
        )
    )

    analyze_window_intervals = AnalyzeWindowIntervalsDependency(
        analyze_intervals_controller=(
            controllers_container.analyze_window_intervals_controller
        ),
        line_chart_renderer=infrastructure_container.line_chart_renderer,
        scatter_line_chart_renderer=(
            infrastructure_container.scatter_line_chart_renderer
        ),
        sparkline_chart_renderer=(
            infrastructure_container.sparkline_chart_renderer
        ),
        raw_timeline_renderer=(
            infrastructure_container.raw_timeline_renderer
        ),
        raw_interval_windows_renderer=(
            infrastructure_container.raw_interval_windows_renderer
        ),
    )

    mattress_pad_analysis = MattressSensorAnalyticsDependency(
        mattress_pad_analytics_controller=(
            controllers_container.mattress_pad_analytics_controller
        ),
        candidate_start_trend_renderer=(
            infrastructure_container.candidate_start_trend_renderer
        ),
        candidate_end_trend_renderer=(
            infrastructure_container.candidate_end_trend_renderer
        ),
    )

    return GuiDependenciesContainer(
        startup_dependency=startup,
        load_dataset_dependency=load_dataset,
        episode_diagnostics_dependency=episode_diagnostics,
        mattress_pad_episode_analysis_dependency=mattress_episodes_analysis,
        mattress_reliability_sections_dependency=mattress_reliability_sections,
        compare_window_statistics_dependency=compare_window_stats,
        analyze_window_intervals_dependency=analyze_window_intervals,
        mattress_sensor_analytics_dependency=mattress_pad_analysis,
    )
