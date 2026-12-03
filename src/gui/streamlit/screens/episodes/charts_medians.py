# charts_medians.py

import streamlit as st


def render_median_chart(
        chart_vm
):
    if chart_vm.scatter_series.points:
        st.plotly_chart(
            renderer.render(chart_vm),
            width="stretch",
            config={"displayModeBar": False},
            key=key,
        )