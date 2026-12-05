# src/infrastructure/visualization/plotly/collection_share_donut_renderer.py

from __future__ import annotations

import plotly.graph_objects as go

from src.interface_adapters.view_models.common.charts_view_model import (
    CollectionShareDonutViewModel,
)


class PlotlyCollectionShareDonutRenderer:
    _LABELS = ("Practitioner", "CCC", "Alerta Family")
    _COLORS = ("#2563EB", "#0F766E", "#C2410C")

    def __init__(self, *, height: int = 235) -> None:
        self._height = height

    def render(self, view_model: CollectionShareDonutViewModel) -> go.Figure:
        values = (
            view_model.practitioner_percent,
            view_model.ccc_percent,
            view_model.alerta_family_percent,
        )
        if any(value < 0 or value > 100 for value in values) or sum(values) != 100:
            raise ValueError("Collection shares must be whole percentages totaling 100.")

        figure = go.Figure(go.Pie(
            labels=self._LABELS,
            values=values,
            hole=0.55,
            sort=False,
            direction="clockwise",
            marker={
                "colors": self._COLORS,
                "line": {"color": "rgba(255,255,255,0.85)", "width": 1},
            },
            texttemplate="%{value:.0f}%",
            textposition="inside",
            insidetextorientation="horizontal",
            hovertemplate="<b>%{label}</b><br>%{value:.0f}%<extra></extra>",
            showlegend=True,
        ))
        figure.update_layout(
            height=self._height,
            margin={"l": 2, "r": 2, "t": 4, "b": 34},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            uniformtext={"minsize": 8, "mode": "hide"},
            showlegend=True,
            legend={
                "orientation": "h",
                "x": 0.5,
                "xanchor": "center",
                "y": -0.08,
                "yanchor": "top",
                "font": {"size": 9},
                "traceorder": "normal",
            },
        )
        return figure
