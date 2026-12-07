# src/infrastructure/visualization/plotly/pca_wage_fee_comparison_renderer.py

import plotly.graph_objects as go

from src.interface_adapters.view_models.pca_wage_fee_view_model import (
    PcaWageFeeComparisonViewModel,
)

FONT_SIZE_AXIS = 18
FONT_SIZE_NOTES = 18
FONT_SIZE_TITLE = 20


def render_pca_wage_fee_comparison(
        view_model: PcaWageFeeComparisonViewModel,
) -> go.Figure:
    labels = [item.label for item in view_model.chart_measures]
    low = [float(item.p10) for item in view_model.chart_measures]
    high = [float(item.p90) for item in view_model.chart_measures]
    mean = [float(item.mean) for item in view_model.chart_measures]
    fig = go.Figure()
    for index, (label, lower, upper, average) in enumerate(
            zip(labels, low, high, mean)
    ):
        fig.add_trace(go.Scatter(
            x=[lower, upper],
            y=[label, label],
            mode="lines",
            line={"color": "#7F8C9A", "width": 8},
            hoverinfo="skip",
            showlegend=False,
        ))
        fig.add_trace(go.Scatter(
            x=[average],
            y=[label],
            mode="markers",
            marker={"color": ("#D4861E" if index == 1 else "#2673A8"), "size": 11},
            name=label,
            customdata=[[lower, average, upper]],
            hovertemplate=(
                "%{y}<br>Mean: $%{customdata[1]:,.2f}"
                "<br>Simulation P10: $%{customdata[0]:,.2f}"
                "<br>Simulation P90: $%{customdata[2]:,.2f}<extra></extra>"
            ),
            showlegend=False,
        ))
    fig.update_layout(

        title={
            "text": "Selected Values ($ per patient-month)",
            "font": {"size": FONT_SIZE_TITLE},
        },

        xaxis_title="Amount per Patient-Month ($)",
        yaxis={"autorange": "reversed"},
        height=250,
        margin={"l": 12, "r": 18, "t": 48, "b": 42},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
    )

    fig.update_xaxes(
        tickfont={"size": FONT_SIZE_AXIS},
        title_font={"size": FONT_SIZE_AXIS},
    )

    fig.update_yaxes(
        tickfont={"size": FONT_SIZE_AXIS},
        title_font={"size": FONT_SIZE_AXIS},
    )

    return fig
