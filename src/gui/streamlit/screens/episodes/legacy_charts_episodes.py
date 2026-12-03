# path_file: src/gui/streamlit/screens/episodes/legacy_charts_episodes.py

import streamlit as st

from src.infrastructure.visualization.plotly.line_scatter_chart_renderer import (
    PlotlyScatterLineChartRenderer
)
from src.interface_adapters.view_models.common.charts_view_model import (
    ScatterLineChartViewModel
)


def render_episode_intervals_charts(
        view_model: tuple[ScatterLineChartViewModel, ...],
        scatter_line_chart_renderer: PlotlyScatterLineChartRenderer,
        # line_chart_renderer: PlotlyLineChartRenderer,
) -> None:
    if not view_model:
        st.info("No interval trends are available.")
        return

    for chart_vm in view_model:
        with st.expander(
                label=chart_vm.title,
                expanded=False,
        ):
            col1, _ = st.columns(2)

            with col1:
                figure = scatter_line_chart_renderer.render(chart_vm)
                st.plotly_chart(figure)
