# src/infrastructure/visualization/plotly/pca_scenario_funding_range_renderer.py

import plotly.graph_objects as go

from src.interface_adapters.view_models.pca_scenario_dashboard_view_model import (
    PcaScenarioFundingRangeChartViewModel,
)

from src.infrastructure.visualization.plotly.shared_plotly import (
    FONT_SIZE_AXIS,
    FONT_SIZE_TITLE,
)


def _hover_template(include_difference: bool) -> str:
    template = (
        "%{customdata[4]}<br>Median CCC funding: $%{customdata[1]:,.2f}<br>"
        "Simulation P10–P90: $%{customdata[0]:,.2f}–$%{customdata[2]:,.2f}"
    )

    if include_difference:
        template += "<br>Median difference from reference: %{customdata[3]:+$,.2f}"

    return template + "<extra></extra>"


def render_pca_scenario_funding_ranges(
        view_model: PcaScenarioFundingRangeChartViewModel,
) -> go.Figure:
    figure = go.Figure()
    labels = [point.label for point in view_model.points]
    for index, point in enumerate(view_model.points):
        p10, median, p90 = float(point.p10), float(point.median), float(point.p90)
        customdata = [
            [
                p10,
                median,
                p90,
                float(point.difference_from_reference)
                if point.difference_from_reference is not None else None,
                point.detail_label,
            ]
        ]
        figure.add_trace(
            go.Scatter(
                x=[p10, p90],
                y=[point.label, point.label],
                mode="lines",
                line={
                    "color": "#7C91A6",
                    "width": 8
                },
                name="Simulation P10–P90",
                legendgroup="range",
                showlegend=index == 0,
                hoverinfo="skip",
            ))
        figure.add_trace(
            go.Scatter(
                x=[median],
                y=[point.label],
                mode="markers",
                marker={"color": "#C05A13",
                        "size": 11
                        },
                name="Median CCC Funding",
                legendgroup="median",
                showlegend=index == 0,
                customdata=customdata,
                hovertemplate=_hover_template(
                    point.difference_from_reference is not None
                ),
            ))

    fee = float(view_model.fee_per_patient_month)
    figure.add_shape(
        type="line",
        x0=fee,
        x1=fee,
        y0=0,
        y1=1,
        yref="paper",
        line={"color": "#334155",
              "width": 2,
              "dash": "dash",
              },
    )
    figure.add_annotation(
        x=fee,
        y=1,
        yref="paper",
        text=f"Submitted Fee ${fee:,.2f}",
        showarrow=False,
        xanchor="right",
        yanchor="bottom",
        font={"size": FONT_SIZE_AXIS,
              "color": "#334155"
              },
    )
    all_values = [
        value for point in view_model.points
        for value in (float(point.p10), float(point.p90))
    ]
    x_min = min([0.0, fee, *all_values])
    x_max = max([fee, *all_values])
    if x_min == x_max:
        x_max = x_min + 1.0
    else:
        x_padding = max((x_max - x_min) * 0.08, 0.5)
        x_min -= x_padding if x_min < 0 else 0
        x_max += x_padding

    figure.update_layout(
        title={"text": "Shortlist: CCC Funding per Patient-Month",
               "font": {"size": FONT_SIZE_TITLE}
               },
        height=max(390,
                   92 + 54 * len(labels)
                   ),
        margin={"l": 18,
                "r": 20,
                "t": 62,
                "b": 105},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",

        legend={
            "orientation": "h",
            "x": 0.5,
            "xref": "container",
            "xanchor": "center",
            "y": 0.02,
            "yref": "container",
            "yanchor": "bottom",
        },
        yaxis={"autorange": "reversed"},
    )
    figure.update_xaxes(
        title="CCC Funding per Patient-Month ($)",
        range=[x_min, x_max],
        tickprefix="$",
        gridcolor="#E2E8F0",
        zerolinecolor="#94A3B8",
        tickfont={"size": FONT_SIZE_AXIS},
    )
    figure.update_yaxes(
        title=None,
        tickfont={"size": FONT_SIZE_AXIS},
    )
    return figure
