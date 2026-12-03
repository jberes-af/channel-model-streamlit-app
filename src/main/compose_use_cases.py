# path_file: src/main/compose_use_cases.py

from dataclasses import dataclass
from pathlib import Path

# --- APPLICATION SERVICES

from src.application.services.calculations.statistics.calculate_window_statistics_service import (
    CalculateDescriptiveStatisticsService,
)
from src.application.services.calculations.calculate_rolling_value import (
    CalculateTrailingRollingValueService,
)
from src.application.services.describe_data.describe_number_comparisons import (
    DescribeTwoPeriodComparison
)
from src.application.services.calculations.clustering.calculate_clustering_service import (
    CalculateKMeansCluster,
)
from src.application.services.episodes.candidate_span_duration_comparison import (
    CandidateSpanDurationComparisonService,
)

# --- APPLICATION USE CASES

from src.application.use_cases.analysis.window_intervals.analyze_window_intervals_use_case import (
    AnalyzeWindowIntervalsUseCase
)
from src.application.use_cases.startup.startup_use_case import (
    BuildStartupUseCase,
)
from src.application.use_cases.startup.load_data_use_case import (
    LoadDatasetUseCase
)
from src.application.use_cases.episodes.diagnostics \
    .build_episode_diagnostics_use_case import (
    BuildEpisodeDiagnosticsUseCase,
)
from src.application.use_cases.episodes.analyze_mattress \
    .analyze_mattress_pad_episodes_use_case import (
    AnalyzeMattressPadEpisodesUseCase,
)
from src.application.use_cases.analysis.statistics.analyze_window_statistics_use_case import (
    CompareWindowStatisticsUseCase,
)
from src.application.use_cases.analysis.mattress.analyze_mattress_start_end_times_use_case import (
    AnalyzeMattressPadStartEndTimesUseCase
)
from src.application.use_cases.analysis.mattress.candidate_start_trend_analysis import (
    CandidateStartTrendAnalysis,
)
from src.application.use_cases.analysis.mattress.candidate_end_trend_analysis import (
    CandidateEndTrendAnalysis,
)

# --- MAIN

from src.main.use_case_container.load_dataset_uc import (
    build_use_case_load_dataset,
)
from src.main.use_case_container.episode_diagnostics_uc import (
    build_use_case_episode_diagnostics,
)
from src.infrastructure.config.app_config import (
    AppConfig,
)


@dataclass(frozen=True)
class UseCasesContainer:
    startup_use_case: BuildStartupUseCase
    load_dataset_use_case: LoadDatasetUseCase
    episode_diagnostics_use_case: BuildEpisodeDiagnosticsUseCase
    mattress_pad_episode_analytics_use_case: AnalyzeMattressPadEpisodesUseCase
    compare_windows_statistics_use_case: CompareWindowStatisticsUseCase
    analyze_window_intervals_use_case: AnalyzeWindowIntervalsUseCase
    analyze_mattress_start_end_times_use_case: AnalyzeMattressPadStartEndTimesUseCase
    candidate_start_trend_analysis: CandidateStartTrendAnalysis
    candidate_end_trend_analysis: CandidateEndTrendAnalysis
    candidate_span_duration_comparison_service: CandidateSpanDurationComparisonService


def build_use_cases(
        project_root: Path,
        app_config: AppConfig,
) -> UseCasesContainer:
    startup: BuildStartupUseCase = BuildStartupUseCase(
        patient_ids=app_config.patient_ids,
    )

    source_path = Path(
        project_root
        / "data"
        / "input"
        / app_config.raw_firebase_rtdb_file  # "alerta-alpha-default-rtdb-export-261201-1740-UTC.json"
    )

    if not source_path.is_file():
        raise FileNotFoundError(f"Configured dataset does not exist: {source_path}")

    load_dataset: LoadDatasetUseCase = (
        build_use_case_load_dataset(
            data_input_file=source_path,
            end_date=app_config.end_date,
            calendar_day_count=app_config.calendar_day_count,
            version=app_config.version,
            source_timestamp_convention=app_config.source_timestamp_convention,
            patient_to_gateway_mapping=app_config.patient_to_gateway_mapping,
            patient_to_excluded_sensors_mapping=app_config.patient_to_excluded_sensors_mapping,
            patient_to_timezone_mapping=app_config.patient_to_timezone_mapping,
        )
    )
    episode_diagnostics: BuildEpisodeDiagnosticsUseCase = (
        build_use_case_episode_diagnostics(
        ))

    mattress_pad_analytics: AnalyzeMattressPadEpisodesUseCase = (
        AnalyzeMattressPadEpisodesUseCase()
    )

    compare_windows_statistics: CompareWindowStatisticsUseCase = (
        CompareWindowStatisticsUseCase(
            session_timeframe_end_date=app_config.end_date,
            statistics_calculator=CalculateDescriptiveStatisticsService(),
            period_comparison_description_service=DescribeTwoPeriodComparison(),

        ))

    analyze_window_intervals: AnalyzeWindowIntervalsUseCase = (
        AnalyzeWindowIntervalsUseCase(
            session_timeframe_end_date=app_config.end_date,
            rolling_value_calculator=CalculateTrailingRollingValueService(),
        )
    )

    analyze_mattress_times: AnalyzeMattressPadStartEndTimesUseCase = (
        AnalyzeMattressPadStartEndTimesUseCase(
            calculate_kmeans_clustering_service=CalculateKMeansCluster(),
        )
    )

    candidate_start_trend_analysis = CandidateStartTrendAnalysis(
        calculate_kmeans_cluster=CalculateKMeansCluster(),
    )
    candidate_end_trend_analysis = CandidateEndTrendAnalysis(
        calculate_kmeans_cluster=CalculateKMeansCluster(),
    )
    candidate_span_duration_comparison = CandidateSpanDurationComparisonService()

    return UseCasesContainer(
        startup_use_case=startup,
        load_dataset_use_case=load_dataset,
        episode_diagnostics_use_case=episode_diagnostics,
        mattress_pad_episode_analytics_use_case=mattress_pad_analytics,
        compare_windows_statistics_use_case=compare_windows_statistics,
        analyze_window_intervals_use_case=analyze_window_intervals,
        analyze_mattress_start_end_times_use_case=analyze_mattress_times,
        candidate_start_trend_analysis=candidate_start_trend_analysis,
        candidate_end_trend_analysis=candidate_end_trend_analysis,
        candidate_span_duration_comparison_service=(
            candidate_span_duration_comparison
        ),
    )
