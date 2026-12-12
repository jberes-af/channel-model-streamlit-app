# src/infrastructure/visualization/plotly/collection_share_donut_renderer.py

from __future__ import annotations

import plotly.graph_objects as go

from src.interface_adapters.view_models.common.charts_view_model import (
    CollectionShareDonutViewModel,
)


from src.infrastructure.visualization.plotly.shared_plotly import (
    FONT_SIZE_AXIS,
    FONT_SIZE_NOTES,
)



class PlotlyCollectionShareDonutRenderer:
    _LABELS = ("Practitioner", "CCC", "Alerta Family")
    _COLORS = ("#2563EB", "#0F766E", "#C2410C")

    def __init__(
            self,
            *,
            height: int = 300,
            font_size_axis=FONT_SIZE_AXIS,
            font_size_notes=FONT_SIZE_NOTES,

    ) -> None:
        self._height = height
        self._font_size_axis = font_size_axis
        self._font_size_notes = font_size_notes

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
            hole=0.40,
            sort=False,
            direction="clockwise",
            marker={
                "colors": self._COLORS,
                "line": {"color": "rgba(255,255,255,0.85)", "width": 1},
            },
            texttemplate="%{value:.0f}%",

            textfont={"size": self._font_size_notes, "color": "#FFFFFF"},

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
                "orientation": "v",
                "x": 0.0,
                # "x": 0.5,
                "xanchor": "auto",  # ['auto', 'top', 'middle', 'bottom']
                # "y": -0.08,
                # "yanchor": "top",
                "y": 0.5,
                "yanchor": "middle",  # ['auto', 'top', 'middle', 'bottom']
                "font": {"size": self._font_size_axis},
                "traceorder": "normal",
            },
        )

        figure.update_xaxes(
            tickfont={"size": self._font_size_axis},
            title_font={"size": self._font_size_axis},
        )

        figure.update_yaxes(
            tickfont={"size": self._font_size_axis},
            title_font={"size": self._font_size_axis},
        )

        return figure
