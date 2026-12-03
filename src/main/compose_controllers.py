# path_file: src/main/compose_containers.py

from dataclasses import dataclass

# --- APPLICATION

from src.application.services.calculations.time_dtos.time_comparison_definitions import (
    ComparisonWindowsDefinitions
)
from src.application.services.calculations.calculation_enums import (
    WindowIntervalMetrics
)
from src.application.services.episodes.compare_window_evidence import (
    CompareSelectedWindowEvidenceService,
)

# --- INFRASTRUCTURE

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
    CompareWindowStatisticsController
)
from src.interface_adapters.controllers.analysis.analyze_intervals_controller import (
    AnalyzeWindowIntervalsController,
)
from src.interface_adapters.controllers.analysis.mattress_analytics_controller import (
    MattressSensorAnalyticsController
)

# --- MAIN

from src.main.compose_use_cases import UseCasesContainer

from src.main.compose_infrastructure_adapters import (
    InfrastructureAdaptersContainer
)
from src.main.compose_presenters import PresentersContainer


@dataclass(frozen=True)
class ControllersContainer:
    startup_controller: StartupController
    load_dataset_controller: LoadDatasetController
    episode_diagnostics_controller: EpisodesDiagnosticsController
    mattress_pad_episode_analysis_controller: MattressSensorEpisodesAnalysisController
    compare_windows_statistics_controller: CompareWindowStatisticsController
    analyze_window_intervals_controller: AnalyzeWindowIntervalsController
    mattress_pad_analytics_controller: MattressSensorAnalyticsController
    mattress_reliability_sections_controller: MattressReliabilitySectionsController


def build_controllers(
        infrastructure_container: InfrastructureAdaptersContainer,
        use_cases_container: UseCasesContainer,
        presenters_container: PresentersContainer,
) -> ControllersContainer:
    startup: StartupController = StartupController(
        use_case=use_cases_container.startup_use_case
    )

    load_dataset: LoadDatasetController = LoadDatasetController(
        use_case=use_cases_container.load_dataset_use_case,
        presenter=presenters_container.dataset_description_presenter,
    )

    episode_diagnostics = EpisodesDiagnosticsController(
        use_case=use_cases_container.episode_diagnostics_use_case,
        diagnostics_data_quality_presenter=(
            presenters_container.diagnostics_data_quality_presenter
        ),
        zero_sensor_events_calendar_presenter=(
            presenters_container.zero_sensor_events_calendar_presenter
        ),
    )

    analyze_mattress_episodes = MattressSensorEpisodesAnalysisController(
        use_case=use_cases_container.mattress_pad_episode_analytics_use_case,
        episode_timeline_presenter=presenters_container.interval_timeline_presenter,
        selected_window_evidence_service=CompareSelectedWindowEvidenceService(),
    )

    compare_windows_statistics = CompareWindowStatisticsController(
        use_case=use_cases_container.compare_windows_statistics_use_case,
        windows_statistics_presenter=presenters_container.windows_statistics_presenter,
        definitions=tuple(ComparisonWindowsDefinitions),
        measures=tuple(WindowIntervalMetrics),
    )

    analyze_intervals = AnalyzeWindowIntervalsController(
        use_case=use_cases_container.analyze_window_intervals_use_case,
        rolling_chart_presenter=presenters_container.rolling_chart_presenter,
        definitions=tuple(ComparisonWindowsDefinitions),
    )

    mattress_analytics = MattressSensorAnalyticsController(
        use_case=use_cases_container.analyze_mattress_start_end_times_use_case,
        candidate_start_end_times_presenter=presenters_container.mattress_pad_start_end_times_presenter,
        trends_gui_page_presenter=presenters_container.trends_gui_page_presenter,
        candidate_start_trend_analysis=use_cases_container.candidate_start_trend_analysis,
        candidate_start_trend_presenter=presenters_container.candidate_start_trend_presenter,
        candidate_end_trend_analysis=use_cases_container.candidate_end_trend_analysis,
        candidate_end_trend_presenter=presenters_container.candidate_end_trend_presenter,
        candidate_span_duration_comparison_service=(
            use_cases_container.candidate_span_duration_comparison_service
        ),
        candidate_span_duration_comparison_presenter=(
            presenters_container.candidate_span_duration_comparison_presenter
        ),
    )

    mattress_reliability_sections = MattressReliabilitySectionsController(
        reporting_window_breakdown_presenter=(
            presenters_container.reporting_window_breakdown_presenter
        ),
    )

    return ControllersContainer(
        startup_controller=startup,
        load_dataset_controller=load_dataset,
        episode_diagnostics_controller=episode_diagnostics,
        mattress_pad_episode_analysis_controller=analyze_mattress_episodes,
        compare_windows_statistics_controller=compare_windows_statistics,
        analyze_window_intervals_controller=analyze_intervals,
        mattress_pad_analytics_controller=mattress_analytics,
        mattress_reliability_sections_controller=mattress_reliability_sections,
    )
