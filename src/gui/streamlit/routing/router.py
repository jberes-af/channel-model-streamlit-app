# path-file: src/gui/streamlit/routing/router.py

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import streamlit as st

# --- APPLICATION

from src.application.use_cases.startup.startup_use_case import (
    StartupResult,
)
from src.application.use_cases.analysis.window_intervals.analyze_window_intervals_dtos import (
    AnalyzeWindowIntervalsResult
)
from src.application.services.describe_data.describe_candidate_span_coverage import (
    assess_candidate_span_coverage,
    format_candidate_span_coverage,
)

# --- UI FRAMEWORK

from src.gui.streamlit.dependencies.gui_dependencies import (
    StartupDependency,
)
from src.gui.streamlit.screens.data_quality.data_quality_screen import (
    render_data_quality
)
from src.gui.streamlit.screens.episodes.episodes_screen import (
    EpisodesPage
)
from src.interface_adapters.presenters.episodes.raw_interval_windows_presenter import (
    RawIntervalWindowsPresenter,
)
from src.gui.streamlit.screens.overview.overview_screen import (
    render_overview
)
from src.gui.streamlit.screens.trends.trends_screen import (
    render_trends_page
)
from src.infrastructure.visualization.plotly.candidate_start_trend_renderer import (
    CandidateStartTrendRenderer,
)
from src.infrastructure.visualization.plotly.candidate_end_trend_renderer import (
    CandidateEndTrendRenderer,
)
from src.gui.streamlit.screens.devices.devices_screen import (
    render_devices,
)
from src.gui.streamlit.screens.session_state_keys import (
    OVERVIEW_VM_KEY,
    DIAGNOSTICS_DATA_QUALITY_VM_KEY,
    COMPARE_EPISODE_WINDOW_STATS_VM_KEY,
    ANALYZE_INTERVALS_VM_KEY,
    ANALYZE_MATTRESS_START_END_TIMES_VM_KEY,
    RAW_EPISODE_TIMELINES_VM_KEY,
)

# --- INTERFACE ADAPTERS

from src.interface_adapters.controllers.shared.episodes_controller_dtos import (
    MattressEpisodesControllerResult,
)

from src.interface_adapters.view_models.episodes.episodes_gui_view_model import (
    EpisodeIntervalsChartsViewModel,
)
from src.interface_adapters.presenters.episodes.episodes_gui_page_presenter import (
    EpisodesGuiPagePresenter,
)
from src.interface_adapters.presenters.data_quality.zero_event_streaks_section_presenter import (
    ZeroEventStreaksSectionPresenter,
)

# --- MAIN

from src.main.compose_gui_dependencies import GuiDependenciesContainer

if TYPE_CHECKING:
    from src.application.use_cases.startup.load_data_dtos import (
        SessionConfig,
        Dataset,
        LoadDatasetResult
    )
    from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
        SensorDiagnosticsSummary,
        BuildEpisodeDiagnosticsResult,
    )
    from src.application.use_cases.episodes.analyze_mattress.analyze_mattress_pad_episodes_dtos import (
        AnalyzeMattressPadEpisodesResult
    )
    from src.application.use_cases.analysis.statistics.analyze_window_statistics_dtos import (
        CompareWindowStatisticsResult,
    )

    # --- INFRASTRUCTURE

    # --- INTERFACE ADAPTERS

    from src.interface_adapters.controllers.startup.load_dataset_controller import (
        LoadDatasetController,
    )
    from src.interface_adapters.controllers.episodes.episodes_diagnostics_controller import (
        EpisodesDiagnosticsController,
    )
    from src.interface_adapters.controllers.episodes.analysis_mattress_controller import (
        MattressSensorEpisodesAnalysisController,
    )
    from src.interface_adapters.controllers.analysis.compare_windows_statistics_controller import (
        CompareWindowStatisticsController,
    )
    from src.interface_adapters.controllers.analysis.analyze_intervals_controller import (
        AnalyzeWindowIntervalsController,
    )
    from src.interface_adapters.controllers.episodes.episodes_diagnostics_controller import (
        RawEpisodesAttributes
    )
    from src.interface_adapters.controllers.analysis.mattress_analytics_controller import (
        MattressSensorAnalyticsController
    )

    from src.interface_adapters.view_models.overview.overview_view_model import (
        OverviewGuiViewModel
    )
    from src.interface_adapters.view_models.data_quality.data_quality_view_models import (
        DiagnosticsDataQualityGuiViewModel,
    )
    from src.interface_adapters.view_models.episodes \
        .window_statistics_view_models import (
        SensorWindowStatisticsViewModel
    )
    from src.interface_adapters.view_models.trends.trends_gui_view_model import (
        TrendsGuiPageViewModel
    )


def _load_dataset_for_patient_id(
        controller: LoadDatasetController,
        patient_id: str,
) -> tuple[LoadDatasetResult, OverviewGuiViewModel]:
    load_dataset_result: LoadDatasetResult
    dataset_vm: OverviewGuiViewModel
    load_dataset_result, dataset_vm = (
        controller.run_load_dataset_app(
            patient_id=patient_id,
        )
    )
    return load_dataset_result, dataset_vm


def _load_episode_diagnostics(
        controller: EpisodesDiagnosticsController,
        session_config: SessionConfig,
        dataset: Dataset,
) -> tuple[
    BuildEpisodeDiagnosticsResult,
    RawEpisodesAttributes,
    DiagnosticsDataQualityGuiViewModel
]:
    diagnostics_results: BuildEpisodeDiagnosticsResult
    episode_attributes: RawEpisodesAttributes
    diagnostics_results, episode_attributes, data_quality_view_model = (
        controller.run_episodes_diagnostics_app(
            raw_dataset=dataset,
            session_config=session_config,
        )
    )
    return diagnostics_results, episode_attributes, data_quality_view_model


def _load_mattress_pad_episodes_analysis(
        controller: MattressSensorEpisodesAnalysisController,
        mattress_pad_ids: tuple[str, ...],
        diagnostic_summaries: tuple[SensorDiagnosticsSummary, ...]
) -> MattressEpisodesControllerResult:
    mattress_episodes_analysis_result: MattressEpisodesControllerResult = (
        controller.run_analyze_mattress_episodes_app(
            fixed_baseline_config=None,
            sensor_ids=mattress_pad_ids,
            diagnostic_summaries=diagnostic_summaries,
        )
    )
    return mattress_episodes_analysis_result


def _load_compare_window_statistics(
        controller: CompareWindowStatisticsController,
        mattress_episodes_analysis_result: (
                tuple[AnalyzeMattressPadEpisodesResult, ...],
        )
) -> tuple[CompareWindowStatisticsResult, tuple[SensorWindowStatisticsViewModel, ...]]:
    compare_windows_stats_result: CompareWindowStatisticsResult
    statistics_view_model: tuple[SensorWindowStatisticsViewModel, ...]
    compare_windows_stats_result, statistics_view_model = (
        controller.run_compare_windows_statistics_app(
            analyses=mattress_episodes_analysis_result,
        )
    )
    return compare_windows_stats_result, statistics_view_model


def _load_analyze_window_intervals(
        controller: AnalyzeWindowIntervalsController,
        mattress_episodes_analyses: tuple[AnalyzeMattressPadEpisodesResult, ...],
) -> tuple[
    AnalyzeWindowIntervalsResult,
    tuple[EpisodeIntervalsChartsViewModel, ...]
]:
    analyze_intervals_result: AnalyzeWindowIntervalsResult
    episodes_screen_vm: tuple[EpisodeIntervalsChartsViewModel, ...]
    analyze_intervals_result, episodes_screen_vm = (
        controller.run_analyze_window_intervals_app(
            analyses=mattress_episodes_analyses,
        )
    )
    return analyze_intervals_result, episodes_screen_vm


def _load_analyze_mattress_start_end_times(
        controller: MattressSensorAnalyticsController,
        mattress_episodes_analyses: tuple[AnalyzeMattressPadEpisodesResult, ...],
) -> TrendsGuiPageViewModel:
    return controller.run_app(
        analyses=mattress_episodes_analyses,
    )


# --- GUI ENTRY POINTS REGISTERED WITH `st.Page()`

def overview_page() -> None:
    st.title("🚧 Overview")

    vm: OverviewGuiViewModel | None = st.session_state.get(OVERVIEW_VM_KEY)
    if vm is None:
        col1, _ = st.columns(2)
        with col1:
            st.info("Select a patient.")
        return

    render_overview(vm)


def trends_page(
        candidate_start_trend_renderer: CandidateStartTrendRenderer,
        candidate_end_trend_renderer: CandidateEndTrendRenderer,
) -> None:
    st.title("🚧 Trends")

    vm: TrendsGuiPageViewModel | None = (
        st.session_state.get(ANALYZE_MATTRESS_START_END_TIMES_VM_KEY)
    )

    if vm is None:
        col1, _ = st.columns(2)
        with col1:
            st.info("Select a patient.")
        return

    render_trends_page(
        vm,
        candidate_start_trend_renderer,
        candidate_end_trend_renderer,
    )


def data_quality_page() -> None:
    st.title("🚧 Data Quality")

    vm: DiagnosticsDataQualityGuiViewModel | None = (
        st.session_state.get(DIAGNOSTICS_DATA_QUALITY_VM_KEY)
    )
    if vm is None:
        col1, _ = st.columns(2)
        with col1:
            st.info("Select a patient.")
        return

    render_data_quality(vm)


def devices_page() -> None:
    st.title("🚧 Sensors & Gateways")

    vm: OverviewGuiViewModel | None = st.session_state.get(OVERVIEW_VM_KEY)

    if vm is None:
        col1, _ = st.columns(2)
        with col1:
            st.info("Select a patient.")
        return

    render_devices(vm)


def render_router(
        gui_dependencies: GuiDependenciesContainer,
) -> None:
    episodes_page = EpisodesPage(
        scatter_line_chart_renderer=(
            gui_dependencies
            .analyze_window_intervals_dependency
            .scatter_line_chart_renderer
        ),
        sparkline_chart_renderer=(
            gui_dependencies
            .analyze_window_intervals_dependency
            .sparkline_chart_renderer
        ),
        raw_timeline_renderer=(
            gui_dependencies
            .analyze_window_intervals_dependency
            .raw_timeline_renderer
        ),
        raw_interval_windows_renderer=(
            gui_dependencies
            .analyze_window_intervals_dependency
            .raw_interval_windows_renderer
        ),
    )

    candidate_start_trend_renderer = (
        gui_dependencies
        .mattress_sensor_analytics_dependency
        .candidate_start_trend_renderer
    )
    candidate_end_trend_renderer = (
        gui_dependencies
        .mattress_sensor_analytics_dependency
        .candidate_end_trend_renderer
    )

    def trends_page_with_renderer() -> None:
        trends_page(
            candidate_start_trend_renderer,
            candidate_end_trend_renderer,
        )

    pages = [
        st.Page(overview_page, title="Overview", default=True),
        st.Page(trends_page_with_renderer, title="Trends", url_path="trends"),
        st.Page(episodes_page.run, title="Episodes", url_path="episodes"),
        st.Page(data_quality_page, title="Data Quality", url_path="data-quality"),
        st.Page(devices_page, title="Devices", url_path="devices"),
    ]
    current_page = st.navigation(pages, position="hidden")  # keep after `pages`

    startup_dep: StartupDependency = gui_dependencies.startup_dependency
    startup_result: StartupResult = startup_dep.startup_controller.run_startup_app()

    with st.sidebar:
        selected_patient_id: str | None = st.selectbox(
            "Patient",
            options=startup_result.patient_ids,
            index=None,
            placeholder="Select a patient",
            key="selected_patient_id",
        )

        for page in pages:
            st.page_link(page, label=page.title)

    if selected_patient_id is not None:
        # A patient change must not leave charts from the previous patient
        # visible if loading or analysis of the new selection fails.
        st.session_state.pop(DIAGNOSTICS_DATA_QUALITY_VM_KEY, None)
        st.session_state.pop(ANALYZE_MATTRESS_START_END_TIMES_VM_KEY, None)
        st.session_state.pop(ANALYZE_INTERVALS_VM_KEY, None)
        # Do not leave the previous patient's Overview visible if loading or
        # analysis for the newly selected patient fails partway through.
        st.session_state.pop(OVERVIEW_VM_KEY, None)

        # --- LOAD DATASET FOR SELECTED PATIENT

        load_dataset_result: LoadDatasetResult
        overview_vm: OverviewGuiViewModel
        load_dataset_result, overview_vm = _load_dataset_for_patient_id(
            controller=(
                gui_dependencies.load_dataset_dependency.load_dataset_controller
            ),
            patient_id=selected_patient_id,
        )
        # --- LOAD EPISODE LABELS & DIAGNOSTICS

        diagnostics_results: BuildEpisodeDiagnosticsResult
        episode_attributes: RawEpisodesAttributes
        data_quality_vm: DiagnosticsDataQualityGuiViewModel
        diagnostics_results, episode_attributes, data_quality_vm = (
            _load_episode_diagnostics(
                controller=(
                    gui_dependencies.episode_diagnostics_dependency
                    .episode_diagnostics_controller
                ),
                session_config=load_dataset_result.session_config,
                dataset=load_dataset_result.raw_dataset,
            ))
        raw_interval_windows_view_models = RawIntervalWindowsPresenter().present(
            diagnostics_results.sensor_diagnostics_summaries
        )

        # --- ANALYZE EPISODES BY SENSOR

        # mattress_episodes_analysis_result: tuple[AnalyzeMattressPadEpisodesResult, ...] = (
        mattress_episodes_analysis_result: MattressEpisodesControllerResult = (
            _load_mattress_pad_episodes_analysis(
                controller=(
                    gui_dependencies
                    .mattress_pad_episode_analysis_dependency
                    .mattress_pad_episodes_analysis_controller
                ),
                mattress_pad_ids=episode_attributes.mattress_pad_ids,
                diagnostic_summaries=diagnostics_results.sensor_diagnostics_summaries,
            )
        )
        data_quality_vm = ZeroEventStreaksSectionPresenter().attach_to_page_model(
            diagnostics_view_model=data_quality_vm,
            analyses=(
                mattress_episodes_analysis_result.mattress_pad_episode_analyses
            ),
        )
        st.session_state[DIAGNOSTICS_DATA_QUALITY_VM_KEY] = data_quality_vm
        coverage_assessments = assess_candidate_span_coverage(
            mattress_episodes_analysis_result.mattress_pad_episode_analyses
        )
        candidate_span_coverages = tuple(
            format_candidate_span_coverage(assessment)
            for assessment in coverage_assessments
        )
        reliability_sections = (
            gui_dependencies
            .mattress_reliability_sections_dependency
            .controller
            .prepare(
                diagnostic_summaries=(
                    diagnostics_results.sensor_diagnostics_summaries
                ),
                mattress_episode_analyses=(
                    mattress_episodes_analysis_result.mattress_pad_episode_analyses
                ),
            )
        )
        # st.session_state[MATTRESS_EPISODES_ANALYSIS_VM_KEY] = mattress_pad_episodes_analysis_view_model
        st.session_state[RAW_EPISODE_TIMELINES_VM_KEY] = mattress_episodes_analysis_result.episode_timelines_view_model

        # --- COMPARE EPISODE STATISTICS FOR DEFAULT TIME WINDOWS

        compare_windows_stats_result: CompareWindowStatisticsResult
        statistics_view_model: tuple[SensorWindowStatisticsViewModel, ...]
        compare_windows_stats_result, statistics_view_model = (
            _load_compare_window_statistics(
                controller=(
                    gui_dependencies
                    .compare_window_statistics_dependency
                    .compare_window_statistics_controller
                ),
                mattress_episodes_analysis_result=mattress_episodes_analysis_result.mattress_pad_episode_analyses,
            )
        )

        st.session_state[COMPARE_EPISODE_WINDOW_STATS_VM_KEY] = statistics_view_model

        # --- ANALYZE WINDOW INTERVALS

        window_intervals_analyses: AnalyzeWindowIntervalsResult | None
        chart_entries: tuple[EpisodeIntervalsChartsViewModel, ...]

        window_intervals_analyses, chart_entries = (
            _load_analyze_window_intervals(
                controller=(
                    gui_dependencies
                    .analyze_window_intervals_dependency
                    .analyze_intervals_controller
                ),
                mattress_episodes_analyses=mattress_episodes_analysis_result.mattress_pad_episode_analyses,
            )
        )

        episodes_gui_view_model = EpisodesGuiPagePresenter().present(
            statistics_view_model=statistics_view_model,
            charts_view_model=chart_entries,
            raw_episodes_timeline_view_model=mattress_episodes_analysis_result.episode_timelines_view_model,
            raw_interval_windows_view_models=raw_interval_windows_view_models,
            reporting_window_breakdowns=reliability_sections.episodes_breakdowns,
        )

        st.session_state[ANALYZE_INTERVALS_VM_KEY] = episodes_gui_view_model

        # --- ANALYZE MATTRESS PAD START AND END TIMES

        trends_gui_view_model: TrendsGuiPageViewModel = (
            _load_analyze_mattress_start_end_times(
                controller=(
                    gui_dependencies
                    .mattress_sensor_analytics_dependency
                    .mattress_pad_analytics_controller
                ),
                mattress_episodes_analyses=mattress_episodes_analysis_result.mattress_pad_episode_analyses,
            )
        )

        st.session_state[ANALYZE_MATTRESS_START_END_TIMES_VM_KEY] = trends_gui_view_model

        # Publish Overview only after its patient-specific analytics summary
        # has been composed with the dataset description view model.
        st.session_state[OVERVIEW_VM_KEY] = replace(
            overview_vm,
            candidate_span_coverages=candidate_span_coverages,
            mattress_metric_reliability=reliability_sections.overview_summaries,
        )


    else:
        for key in (
                OVERVIEW_VM_KEY,
                DIAGNOSTICS_DATA_QUALITY_VM_KEY,
                COMPARE_EPISODE_WINDOW_STATS_VM_KEY,
                ANALYZE_INTERVALS_VM_KEY,
                ANALYZE_MATTRESS_START_END_TIMES_VM_KEY,
                RAW_EPISODE_TIMELINES_VM_KEY,
        ):
            st.session_state.pop(key, None)

    current_page.run()
