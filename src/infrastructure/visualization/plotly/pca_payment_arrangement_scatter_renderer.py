# src/infrastructure/visualization/plotly/pca_payment_arrangement_scatter_renderer.py

import plotly.graph_objects as go

from src.interface_adapters.view_models.pca_payment_arrangement_scatter_view_model import (
    PcaPaymentArrangementScatterPoint,
    PcaPaymentArrangementScatterViewModel,
)

CCC_COLOR = "#79BCE8"
ALERTA_COLOR = "#B8530D"
GROUP_LEGEND_COLOR = "#485563"

from src.infrastructure.visualization.plotly.shared_plotly import (
    FONT_SIZE_AXIS,
    FONT_SIZE_NOTES,
    FONT_SIZE_TITLE,
)


class PcaPaymentArrangementScatterRenderer:
    def render(
        self,
        view_model: PcaPaymentArrangementScatterViewModel,
    ) -> go.Figure:
        figure = go.Figure()
        if not view_model.points:
            figure.add_annotation(
                text="No selected arrangements have complete plotted values.",
                x=0.5,
                y=0.5,
                xref="paper",
                yref="paper",
                showarrow=False,
            )
            _layout(figure)
            return figure

        group_symbols = {
            group.group_id: group.marker_symbol for group in view_model.groups
        }
        for group in view_model.groups:
            for recipient, color in (
                ("CCC total receipts.", CCC_COLOR),
                ("Alerta available before costs.", ALERTA_COLOR),
            ):
                points = tuple(
                    item for item in view_model.points
                    if item.payment_group_id == group.group_id
                    and item.recipient == recipient
                )
                if not points:
                    continue
                figure.add_trace(
                    go.Scatter(
                        x=[float(item.x_value) for item in points],
                        y=[float(item.y_value) for item in points],
                        mode="markers",
                        name=recipient,
                        legendgroup=f"recipient-{recipient}",
                        showlegend=False,
                        marker={
                            "color": color,
                            "symbol": [
                                group_symbols[item.payment_group_id]
                                for item in points
                            ],
                            "size": 11,
                            "opacity": 0.82,
                            "line": {
                                "color": "#263238",
                                "width": [2.4 if item.is_benchmark else 0.6
                                          for item in points],
                            },
                        },
                        customdata=[_hover_data(item) for item in points],
                        hovertemplate=_hover_template(view_model.x_axis_choice),
                    )
                )

        figure.add_trace(
            go.Scatter(
                x=[None],
                y=[None],
                mode="markers",
                name="CCC total receipts.",
                marker={"color": CCC_COLOR, "symbol": "circle", "size": 10},
                legendrank=1,
                hoverinfo="skip",
            )
        )
        figure.add_trace(
            go.Scatter(
                x=[None],
                y=[None],
                mode="markers",
                name="Alerta available before costs.",
                marker={"color": ALERTA_COLOR, "symbol": "circle", "size": 10},
                legendrank=2,
                hoverinfo="skip",
            )
        )
        for index, group in enumerate(view_model.groups, start=3):
            figure.add_trace(
                go.Scatter(
                    x=[None],
                    y=[None],
                    mode="markers",
                    name=group.label,
                    marker={
                        "color": GROUP_LEGEND_COLOR,
                        "symbol": group.marker_symbol,
                        "size": 10,
                    },
                    legendrank=index,
                    hoverinfo="skip",
                )
            )
        if any(item.is_benchmark for item in view_model.points):
            figure.add_trace(
                go.Scatter(
                    x=[None],
                    y=[None],
                    mode="markers",
                    name="Paired benchmark (outlined)",
                    marker={
                        "color": "white",
                        "symbol": "circle-open",
                        "size": 10,
                        "line": {"color": "#263238", "width": 2.4},
                    },
                    legendrank=20,
                    hoverinfo="skip",
                )
            )

        figure.update_layout(
            # xaxis_title=view_model.x_axis_label,
            # yaxis_title=("Mean receipts / available collections per patient-month ($)"),
            legend={
                "title": {"text": "Color: recipient<br>Shape: payment group"},
                "orientation": "v",
                "x": 1.02,
                "xanchor": "left",
                "y": 1,
                "yanchor": "top",
                "traceorder": "normal",
                "font": {"size": FONT_SIZE_NOTES},
            },
            hovermode="closest",
            height=max(430, min(720, 330 + 28 * len(view_model.groups))),
        )
        _layout(figure)
        figure.update_layout(
            margin={"l": 65, "r": 370, "t": 30, "b": 60}
        )


        figure.update_xaxes(
            title_text=view_model.x_axis_label,
            showgrid=True,
            tickfont={"size": FONT_SIZE_AXIS},
            title_font={"size": FONT_SIZE_AXIS},
        )

        figure.update_yaxes(
            title="Mean Receipts p Patient-Month ($)",
            tickfont={"size": FONT_SIZE_AXIS},
            title_font={"size": FONT_SIZE_AXIS},
        )


        return figure


def _hover_data(item: PcaPaymentArrangementScatterPoint) -> list[object]:
    device_shares = (
        "Not applicable"
        if item.device_monitoring == "Off"
        else (
            f"P {item.device_practitioner_share:.1%} / "
            f"CCC {item.device_ccc_share:.1%} / "
            f"Alerta {item.device_alerta_share:.1%}"
        )
    )
    return [
        item.payment_group_label,
        item.recipient,
        f"${item.fixed_fee:,.2f}",
        (
            f"P {item.management_practitioner_share:.1%} / "
            f"CCC {item.management_ccc_share:.1%} / "
            f"Alerta {item.management_alerta_share:.1%}"
        ),
        device_shares,
        item.session_count_mode,
        float(item.session_duration_mode),
        float(item.mean_patient_session_minutes_per_patient_month),
        float(item.mean_total_patient_session_minutes_per_pca_month),
        float(item.mean_patients_served),
        item.random_seed,
        item.submitted_trial_count,
        item.arrangement_id,
        "Yes; calculated under paired assumptions" if item.is_benchmark else "No",
        float(item.product_factor_patient_minutes),
        float(item.product_factor_pca_minutes),
    ]


def _hover_template(x_axis_choice: str) -> str:
    product_note = (
        "Product factors: %{customdata[14]:,.2f} patient minutes Ã— "
        "%{customdata[15]:,.2f} PCA minutes<br>"
        if x_axis_choice == "Product of mean patient and PCA session minutes"
        else ""
    )
    return (
        "Payment group: %{customdata[0]}<br>"
        "Recipient: %{customdata[1]}<br>"
        "Amount: $%{y:,.2f} per patient-month<br>"
        "Fixed fee: %{customdata[2]} per patient-month<br>"
        "Management shares of total component collections: %{customdata[3]}<br>"
        "Device shares of total component collections: %{customdata[4]}<br>"
        "Sessions mode: %{customdata[5]}<br>"
        "Minutes/session mode: %{customdata[6]:g}<br>"
        "Mean patient-session minutes/patient-month: %{customdata[7]:,.2f}<br>"
        "Mean total patient-session minutes/PCA-month: %{customdata[8]:,.2f}<br>"
        "Mean patients served/PCA-month: %{customdata[9]:,.2f}<br>"
        + product_note
        + "Seed: %{customdata[10]}<br>"
        "Submitted trials: %{customdata[11]}<br>"
        "Arrangement ID: %{customdata[12]}<br>"
        "Paired benchmark: %{customdata[13]}<extra></extra>"
    )


def _layout(figure: go.Figure) -> None:
    figure.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin={"l": 55, "r": 25, "t": 30, "b": 55},
    )
