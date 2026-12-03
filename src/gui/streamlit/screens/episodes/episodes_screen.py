# path_file: src/gui/streamlit/screens/episodes/episodes_screen.py

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from src.gui.streamlit.screens.session_state_keys import (
    ANALYZE_INTERVALS_VM_KEY,
)
from src.gui.streamlit.screens.episodes.tables_statistics import (
    render_statistics_table,
)
from src.gui.streamlit.screens.episodes.reporting_window_breakdown_section import (
    render_reporting_window_breakdown_section,
)

from src.infrastructure.visualization.plotly.line_scatter_chart_renderer import (
    PlotlyScatterLineChartRenderer
)
from src.infrastructure.visualization.plotly.raw_episode_timeline_renderer import (
    PlotlyRawEpisodeTimeline
)
from src.infrastructure.visualization.plotly.raw_interval_windows_renderer import (
    RawIntervalWindowsRenderer,
)
from src.infrastructure.visualization.plotly.scatter_area_line_sparkline_renderer import (
    PlotlyScatterAreaLineSparklineRenderer
)
from src.interface_adapters.view_models.episodes.window_statistics_view_models import (
    WindowComparisonDescriptionViewModel,
)
from src.interface_adapters.view_models.episodes.episodes_gui_view_model import (
    EpisodesGuiPageViewModel,
)

from src.interface_adapters.view_models.episodes.raw_episode_timeline_view_models import (
    RawEpisodeTimelineViewModel
)
from src.interface_adapters.view_models.episodes.raw_interval_windows_view_models import (
    RawIntervalWindowsViewModel,
)


class EpisodesPage:
    def __init__(
            self,
            scatter_line_chart_renderer: PlotlyScatterLineChartRenderer,
            sparkline_chart_renderer: PlotlyScatterAreaLineSparklineRenderer,
            raw_timeline_renderer: PlotlyRawEpisodeTimeline,
            raw_interval_windows_renderer: RawIntervalWindowsRenderer | None = None,
    ) -> None:
        self._scatter_line_chart_renderer = scatter_line_chart_renderer
        self._sparkline_chart_renderer = sparkline_chart_renderer
        self._raw_timeline_renderer = raw_timeline_renderer
        self._raw_interval_windows_renderer = raw_interval_windows_renderer

    def run(self) -> None:
        st.title("🚧 Episodes")

        vm: EpisodesGuiPageViewModel | None = (
            st.session_state.get(ANALYZE_INTERVALS_VM_KEY)
        )

        if vm is None:
            col, _ = st.columns(2)
            with col:
                st.info("Select a patient.")
            return None

        if (
            not vm.sections
            and not vm.raw_interval_windows
            and not vm.reporting_window_breakdowns
        ):
            col, _ = st.columns(2)
            with col:
                st.info("No interval analysis is available.")
            return

        st.html("""
        <style>
        [class*="st-key-episode_stats_"] details {
            border: none !important;
        }
        </style>
        """)

        st.markdown("#### Episode Intervals")

        for i, section in enumerate(vm.sections):
            heading = f"{section.label} · {section.gateway_id}/{section.sensor_id}"

            is_expanded: bool = True if i == 0 else False
            with st.expander(heading, expanded=is_expanded):

                roll_chart_col, stats_col = st.columns([1, 1])

                # --- SHOW INTERVALS ROLLING COUNT CHART

                with roll_chart_col:
                    self._render_intervals_rolling_count_chart(section.chart)

                # --- SHOW STATISTICS: MEDIANS ANALYSIS

                if section.statistics is None:
                    st.info("No statistics are available for this measure.")
                else:
                    section_key: str = f"{section.gateway_id}_{section.sensor_id}_{section.measure.value}"
                    self._render_statistics_section(
                        stats_col,
                        section.statistics,
                        section_key,
                    )

                    # --- SHOW TABLES IN EXPANDER

                    with st.expander(
                            "Detail Tables",
                            expanded=False,
                            key=f"episode_stats_{section_key}",
                    ):
                        self._render_detail_statistics_tables(
                            section.statistics)

        # --- EPISODE TIMELINES

        st.markdown("#### Intervals Timeline")
        self._render_raw_interval_windows(
            view_models=vm.raw_interval_windows,
            reporting_window_breakdowns=vm.reporting_window_breakdowns,
        )

    def _render_statistics_section(
            self,
            stats_col: DeltaGenerator,
            statistics,
            section_key: str,
    ) -> None:
        with stats_col:
            sparkline_col, narrative_col = st.columns([1, 1])
            with sparkline_col:
                self._render_all_period_medians_chart(
                    chart=statistics.period_medians_chart,
                    caption=statistics.period_medians_caption,
                    key=f"period_medians_{section_key}",
                )
            with narrative_col:
                self._render_comparison_narrative(
                    comparisons=statistics.comparison_descriptions,
                    key=f"comparison_selector_{section_key}",
                )

    def _render_intervals_rolling_count_chart(
            self,
            chart
    ):
        if chart is None:
            st.info("No rolling trend is available.")
        else:
            figure = self._scatter_line_chart_renderer.render(chart)
            st.plotly_chart(figure)

    def _render_all_period_medians_chart(
            self,
            *,
            chart,
            caption: str | None,
            key: str,
    ) -> None:
        st.markdown("##### Medians by Period (days)",
                    help="This chart shows the median values for each period. "
                         "The horizontal axis shown the minimum and maximum "
                         "values for the selected reference period. "
                         "The shaded ares is the middle-half (IQR) of the"
                         " reference period. ")
        if chart is None:
            st.info("No period medians are available.")
            return
        figure = self._sparkline_chart_renderer.render(chart)
        st.plotly_chart(figure, key=key)
        if caption:
            st.caption(caption)

    @staticmethod
    def _render_comparison_narrative(
            *,
            comparisons: tuple[WindowComparisonDescriptionViewModel, ...],
            key: str,
    ) -> None:
        st.markdown("##### Comparisons")
        if not comparisons:
            st.info("No comparison statistics are available.")
            return

        selected_index = st.selectbox(
            "Comparison Periods",
            options=range(len(comparisons)),
            format_func=lambda index: comparisons[index].label,
            key=key,
        )
        if selected_index is None:
            st.info("Select a comparison period.")
            return

        selected = comparisons[selected_index]
        if not selected.lines:
            st.info("No narrative comparison is available for these periods.")
        for line in selected.lines:
            st.markdown(f"**{line.label}**")
            render_text = (
                line.text.replace("above", "**above**")
                .replace("below", "**below**")
            )
            st.write(render_text)

    @staticmethod
    def _render_detail_statistics_tables(
            statistics,
    ):
        col1, col2 = st.columns(2)

        with col1:
            render_statistics_table(
                statistics.descriptive)

        with col2:
            render_statistics_table(
                statistics.comparisons)

    def _render_raw_timelines(
            self,
            timelines: tuple[RawEpisodeTimelineViewModel, ...],
    ) -> None:
        if not timelines:
            return

        # st.subheader("Raw episode timelines")

        with st.expander("Raw Timelines", expanded=False):

            for index, timeline in enumerate(timelines):
                figure = self._raw_timeline_renderer.render(timeline)
                st.plotly_chart(
                    figure,
                    key=f"raw_episode_timeline_{timeline.sensor_id}_{index}",
                )

    def _render_raw_interval_windows(
            self,
            view_models: tuple[RawIntervalWindowsViewModel, ...],
            reporting_window_breakdowns=(),
    ) -> None:
        if not view_models:
            return

        if self._raw_interval_windows_renderer is None:
            st.error("The multi-window raw interval renderer is not configured.")
            return

        breakdown_by_sensor = {
            (item.gateway_id, item.sensor_id): item
            for item in reporting_window_breakdowns
        }
        for view_model in view_models:
            with st.expander(
                    f"Raw Intervals & Reported Events: {view_model.gateway_id} / {view_model.sensor_id}",
                    expanded=False
            ):
                st.write(f"Vertical axis: Start of reporting window (local time zone)."
                         )
                st.write(f"Horizontal axis: Elapsed hours from 12-Noon (local time zone) Noon of Gateway device "
                         "(daylight savings time windows retain 23/25 hours)."
                         )

                figure = self._raw_interval_windows_renderer.render(view_model)
                st.plotly_chart(
                    figure,
                    key=(
                        f"raw_interval_windows_{view_model.gateway_id}_"
                        f"{view_model.sensor_id}"
                    ),
                    width='stretch',
                )
            breakdown = breakdown_by_sensor.get(
                (view_model.gateway_id, view_model.sensor_id)
            )
            if breakdown is not None:
                render_reporting_window_breakdown_section(breakdown)
