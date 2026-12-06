# src/infrastructure/visualization/plotly/ccc_fee_funding_renderer.py

from __future__ import annotations

import plotly.graph_objects as go

from src.interface_adapters.view_models.pca_ccc_fee_funding_view_model import (
    CccFeeFundingChartViewModel,
)


class PlotlyCccFeeFundingRenderer:
    def __init__(
            self,
            font_size_axis: int = 16,
            font_size_notes: int = 18,
    ) -> None:
        self._font_size_axis = font_size_axis
        self._font_size_notes = font_size_notes

    def render(self,
               view_model: CccFeeFundingChartViewModel,
               ) -> go.Figure:
        allocations = [float(point.allocation_percent) for point in view_model.points]
        p10 = [float(point.p10_receipts_per_patient) for point in view_model.points]
        median = [
            float(point.median_receipts_per_patient) for point in view_model.points
        ]
        p90 = [float(point.p90_receipts_per_patient) for point in view_model.points]
        fee = float(view_model.fee_per_patient_month)

        figure = go.Figure()
        if allocations:
            figure.add_trace(go.Scatter(
                x=allocations,
                y=p10,
                mode="lines",
                line={"width": 0},
                hoverinfo="skip",
                showlegend=False,
                name="P10",
            ))
            figure.add_trace(go.Scatter(
                x=allocations,
                y=p90,
                mode="lines",
                line={"width": 0},
                fill="tonexty",
                fillcolor="rgba(37, 99, 235, 0.16)",
                hoverinfo="skip",
                showlegend=False,
                name="P10–P90 simulation band",
            ))
            figure.add_trace(go.Scatter(
                x=allocations,
                y=median,
                mode="lines",
                line={"color": "#2563EB", "width": 3},
                name="Median CCC receipts",
                customdata=list(zip(p10, p90)),
                hovertemplate=(
                    "CCC allocation: %{x:.0f}%<br>"
                    "P10 receipts: $%{customdata[0]:,.2f}<br>"
                    "Median receipts: $%{y:,.2f}<br>"
                    "P90 receipts: $%{customdata[1]:,.2f}"
                    "<extra></extra>"
                ),
            ))

        y_max = max([fee, *p90], default=fee)
        y_upper = y_max * 1.12 if y_max > 0 else 1.0
        figure.add_hline(
            y=fee,
            line={"color": "#C2410C", "width": 2, "dash": "dash"},
            annotation_text=f"Configured CCC fee: ${fee:,.2f}",
            annotation_position="top left",
            annotation_font={"color": "#9A3412", "size": self._font_size_notes, },
        )

        intersection = view_model.median_line_intersection_percent
        if intersection is not None:
            figure.add_vline(
                x=float(intersection),
                line={"color": "#475569", "width": 1.5, "dash": "dot"},
                annotation_text=(
                    f"Median receipts reach fee at {float(intersection):.1f}%"
                ),
                annotation_position="top right",
                annotation_font={"color": "#334155", "size": self._font_size_notes},
            )
        elif allocations:
            figure.add_annotation(
                x=0.99,
                y=0.70,
                xref="paper",
                yref="paper",
                xanchor="right",
                yanchor="top",
                text="Median receipts do not reach the fee within 0–100%.",
                showarrow=False,
                font={"color": "#475569", "size": self._font_size_notes},
            )

        figure.update_layout(
            # title="CCC fee funding from post-practitioner collections",
            height=430,
            margin={"l": 72, "r": 22, "t": 10, "b": 66},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            hovermode="x unified",
            legend={"orientation": "h", "y": -0.2},
        )
        figure.update_xaxes(
            title="CCC allocation of post-practitioner RTM management collections (%)",
            range=[0, 100],
            ticksuffix="%",
            dtick=10,
            gridcolor="#E2E8F0",
            zeroline=False,
            tickfont=dict(size=self._font_size_axis),
            title_font=dict(size=self._font_size_axis),
        )
        figure.update_yaxes(
            title="CCC receipts per active patient-month ($)",
            range=[0, y_upper],
            tickprefix="$",
            separatethousands=True,
            gridcolor="#E2E8F0",
            zerolinecolor="#94A3B8",
            tickfont=dict(size=self._font_size_axis),
            title_font=dict(size=self._font_size_axis),
        )
        return figure
