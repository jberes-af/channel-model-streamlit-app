# src/infrastructure/visualization/plotly/triangular_distribution_renderer.py

import plotly.graph_objects as go

from src.infrastructure.visualization.plotly.shared_plotly import (
    FONT_SIZE_AXIS,
    FONT_SIZE_NOTES,
    FONT_SIZE_TITLE,
)
from src.interface_adapters.view_models.common.charts_view_model import (
    TriangularDistributionViewModel,
)


class PlotlyTriangularDistributionRenderer:
    def __init__(
            self,
            *,
            height: int = 245,
            font_size_axis=FONT_SIZE_AXIS,
            font_size_notes=FONT_SIZE_NOTES,
            font_size_title=FONT_SIZE_TITLE,

    ) -> None:
        self._height = height
        self._font_size_axis = font_size_axis
        self._font_size_notes = font_size_notes
        self._font_size_title = font_size_title

    def render(self, view_model: TriangularDistributionViewModel) -> go.Figure:
        minimum = float(view_model.minimum)
        mode = float(view_model.mode)
        maximum = float(view_model.maximum)
        if not minimum <= mode <= maximum:
            raise ValueError("Triangular distribution requires minimum ≤ mode ≤ maximum")

        figure = go.Figure()
        if minimum == maximum:
            pad = max(abs(minimum) * 0.05, 0.5)
            figure.add_vline(
                x=minimum,
                line_color="#475569",
                line_width=2,
                annotation_text=f"Fixed value: {minimum:g}",
                annotation_position="top",
            )
            figure.update_xaxes(range=[minimum - pad, maximum + pad])
            figure.update_yaxes(visible=False, range=[0, 1])
        else:
            peak = 2.0 / (maximum - minimum)
            if mode == minimum:
                xs, ys = [minimum, maximum], [peak, 0.0]
            elif mode == maximum:
                xs, ys = [minimum, maximum], [0.0, peak]
            else:
                xs, ys = [minimum, mode, maximum], [0.0, peak, 0.0]
            figure.add_trace(go.Scatter(
                x=xs,
                y=ys,
                mode="lines+markers",
                line={"color": "#475569", "width": 2},
                marker={"color": "#475569", "size": 6},
                fill="tozeroy",
                fillcolor="rgba(100, 116, 139, 0.18)",
                hovertemplate=(
                    f"{view_model.x_axis_label}: %{{x:g}}<br>"
                    f"{view_model.y_axis_label}: %{{y:.4g}}<extra></extra>"
                ),
                showlegend=False,
            ))

            if mode == minimum:
                annotations = [
                    (minimum, peak, f"Min / Mode<br>{minimum:g}", "top left"),
                    (maximum, 0, f"Max<br>{maximum:g}", "bottom right"),
                ]
            elif mode == maximum:
                annotations = [
                    (minimum, 0, f"Min<br>{minimum:g}", "bottom left"),
                    (maximum, peak, f"Mode / Max<br>{maximum:g}", "top right"),
                ]
            else:
                annotations = [
                    (minimum, 0, f"Min<br>{minimum:g}", "bottom left"),
                    (mode, peak, f"Mode<br>{mode:g}", "top center"),
                    (maximum, 0, f"Max<br>{maximum:g}", "bottom right"),
                ]
            for x, y, label, position in annotations:
                figure.add_annotation(
                    x=x,
                    y=y,
                    text=label,
                    showarrow=False,
                    yshift=4 if y == 0 else 0,
                    yanchor="bottom" if y == 0 else "bottom",
                    xanchor=position.split()[-1],
                    font={"size": self._font_size_axis,
                          "color": "#334155"},
                )

        figure.update_layout(
            title={
                "text": view_model.title,
                "font": {"size": self._font_size_title},
            },
            height=self._height,
            margin={"l": 12, "r": 12, "t": 42, "b": 20},
            showlegend=False,
            hovermode="x",
        )

        figure.update_xaxes(
            title_text=view_model.x_axis_label,
            showgrid=False,
            tickfont={"size": self._font_size_axis},
            title_font={"size": self._font_size_axis},
        )

        figure.update_yaxes(
            rangemode="tozero",
            title=view_model.y_axis_label,
            tickfont={"size": self._font_size_axis},
            title_font={"size": self._font_size_axis},
        )

        return figure
