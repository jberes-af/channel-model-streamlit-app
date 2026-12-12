# src/infrastructure/visualization/plotly/histogram_bar_renderer.py

# streamlit_thin_bar_chart.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
import plotly.graph_objects as go
import streamlit as st


from src.infrastructure.visualization.plotly.shared_plotly import (
    FONT_SIZE_AXIS,
    FONT_SIZE_NOTES,
)


@dataclass(frozen=True)
class Point:
    x: float
    y: float


@dataclass(frozen=True)
class Series:
    points: Sequence[Point]


@dataclass(frozen=True)
class ThinBarViewModel:
    series: Series
    x_axis_label: str = "X Value"
    lower_bound: float | None = None
    upper_bound: float | None = None
    reference_minimum: float | None = None
    reference_maximum: float | None = None


class PlotlyThinBarRenderer:
    def __init__(
        self,
        *,
        height: int = 400,
        bar_color: str = "#21c354",
        line_color: str = "rgba(128, 132, 149, 0.55)",
        area_color: str = "rgba(128, 132, 149, 0.16)",
        max_ticks: int = 8,
        bar_width_ratio: float = 0.04,
        show_bar_labels: bool = True,
        text_font_size: int = FONT_SIZE_AXIS,
    ) -> None:
        if max_ticks < 1 or max_ticks > 8:
            raise ValueError("max_ticks must be between 1 and 8.")
        self._height = height
        self._bar_color = bar_color
        self._line_color = line_color
        self._area_color = area_color
        self._max_ticks = max_ticks
        self._bar_width_ratio = bar_width_ratio
        self._show_bar_labels = show_bar_labels
        self._text_font_size = text_font_size

    def render(self, chart_vm: ThinBarViewModel) -> go.Figure:
        points = chart_vm.series.points
        if not points:
            return go.Figure()

        # Aggregate values by exact x center coordinate (in case of duplicate x inputs)
        grouped: dict[float, float] = {}
        for p in points:
            x_val = float(p.x)
            grouped[x_val] = grouped.get(x_val, 0.0) + float(p.y)

        # Sort by x coordinate and enforce up to 8 x-axis bar centers
        sorted_items = sorted(grouped.items(), key=lambda item: item[0])[: self._max_ticks]
        bar_centers = np.array([item[0] for item in sorted_items], dtype=float)
        raw_heights = np.array([item[1] for item in sorted_items], dtype=float)

        # Normalize bar heights so their sum equals 100
        total = float(raw_heights.sum())
        percentages = (
            (raw_heights / total) * 100.0
            if total > 0
            else np.zeros_like(raw_heights, dtype=float)
        )

        # Include bounds in axis range calculation so vrects/vlines stay visible
        axis_values = bar_centers.tolist()
        lower, upper = chart_vm.lower_bound, chart_vm.upper_bound
        if lower is not None and upper is not None:
            axis_values.extend((lower, upper))
        for bound in (chart_vm.reference_minimum, chart_vm.reference_maximum):
            if bound is not None:
                axis_values.append(bound)

        x_min, x_max = min(axis_values), max(axis_values)
        span = x_max - x_min or 1.0

        # Calculate very thin absolute bar width relative to axis span
        thin_bar_width = span * self._bar_width_ratio

        fig = go.Figure(
            go.Bar(
                x=bar_centers,
                y=percentages,
                width=thin_bar_width,
                marker={"color": self._bar_color, "line": {"width": 0}},
                text=(
                    [f"{pct:g}%" if pct > 0 else "" for pct in percentages]
                    if self._show_bar_labels
                    else None
                ),
                textposition="outside",
                textfont={"size": self._text_font_size, "color": self._bar_color},
                cliponaxis=False,
                hovertemplate=(
                    "X Center: %{x:g}<br>"
                    "Share: %{y:.1f}%<extra></extra>"
                ),
            )
        )

        if lower is not None and upper is not None:
            fig.add_vrect(
                x0=lower,
                x1=upper,
                fillcolor=self._area_color,
                line_width=0,
                layer="below",
            )

        for bound in (chart_vm.reference_minimum, chart_vm.reference_maximum):
            if bound is None:
                continue
            fig.add_vline(
                x=bound,
                line_dash="dash",
                line_width=1,
                line_color=self._line_color,
                layer="below",
            )

        max_bar_height = float(np.max(percentages)) if len(percentages) else 100.0
        top_padding = 1.18 if self._show_bar_labels else 1.08

        fig.update_layout(
            height=self._height,
            margin={"l": 36, "r": 24, "t": 28 if self._show_bar_labels else 8, "b": 36},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            hovermode="closest",
            xaxis={
                "title_text": chart_vm.x_axis_label,
                "showgrid": False,
                "zeroline": False,
                "fixedrange": True,
                "range": [x_min - span * 0.1, x_max + span * 0.1],
                "tickmode": "array",
                "tickvals": bar_centers.tolist(),
                "ticktext": [f"{val:g}" for val in bar_centers],
                "tickfont": {"size": self._text_font_size, "color": "#808495"},
            },
            yaxis={
                "title_text": "%",
                "showgrid": False,
                "zeroline": False,
                "fixedrange": True,
                "range": [0, max_bar_height * top_padding],
                "tickfont": {"size": self._text_font_size, "color": "#808495"},
            },
        )
        return fig


def main() -> None:
    st.set_page_config(page_title="Thin Bar Distribution Chart", layout="centered")
    st.title("Thin Bar Distribution Chart")

    with st.sidebar:
        st.header("Chart Controls")
        x_raw = st.text_input("X Bar Center Coords (comma-separated, max 8)", value="3, 4, 6")
        y_raw = st.text_input("Y Values (comma-separated)", value="15, 65, 20")
        bar_width_ratio = st.slider(
            "Bar Thickness (% of axis span)",
            min_value=0.5,
            max_value=10.0,
            value=2.0,
            step=0.5,
        ) / 100.0
        show_labels = st.checkbox("Show Bar Labels", value=True)

    try:
        x_vals = [float(val.strip()) for val in x_raw.split(",") if val.strip()]
        y_vals = [float(val.strip()) for val in y_raw.split(",") if val.strip()]
    except ValueError:
        st.error("Please enter valid comma-separated numbers for X and Y.")
        return

    if len(x_vals) != len(y_vals):
        st.error(f"Length mismatch: got {len(x_vals)} X values and {len(y_vals)} Y values.")
        return

    if len(x_vals) > 8:
        st.warning("More than 8 points provided; displaying only the first 8 sorted X centers.")

    points = [Point(x=xi, y=yi) for xi, yi in zip(x_vals, y_vals)]
    vm = ThinBarViewModel(
        series=Series(points=points),
        x_axis_label="X Value",
        lower_bound=3.5,
        upper_bound=5.5,
        reference_minimum=3.0,
        reference_maximum=6.0,
    )

    renderer = PlotlyThinBarRenderer(
        bar_width_ratio=bar_width_ratio,
        show_bar_labels=show_labels,
    )
    fig = renderer.render(vm)

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.caption(f"Sum of bar heights: **{sum(y_vals) / sum(y_vals) * 100 if sum(y_vals) > 0 else 0:.0f}%**")


if __name__ == "__main__":
    main()
