# src/infrastructure/visualization/plotly/pca_service_fee_renderer.py

import plotly.graph_objects as go

from src.interface_adapters.view_models.pca_service_fee_view_model import (
    PcaServiceFeeViewModel,
)


class PlotlyPcaServiceFeeRenderer:
    def render_cost_supported_fee_histogram(
        self,
        view_model: PcaServiceFeeViewModel,
    ) -> go.Figure:
        request = view_model.response.request
        figure = go.Figure()
        if view_model.cost_supported_fees:
            figure.add_trace(go.Histogram(
                x=[float(value) for value in view_model.cost_supported_fees],
                marker_color="#2563EB",
                opacity=0.78,
                name="Cost-supported fee",
                hovertemplate="Cost-supported fee: $%{x:,.2f}<extra></extra>",
            ))
        figure.add_vline(
            x=float(request.proposed_ccc_fee_per_patient),
            line={"color": "#C2410C", "width": 2, "dash": "dash"},
            annotation_text=f"Proposed fee ${request.proposed_ccc_fee_per_patient:,.2f}",
            annotation_position="top right",
        )
        figure.update_layout(
            title="Cost-supported fee across valid simulation trials",
            height=350,
            margin={"l": 64, "r": 18, "t": 60, "b": 62},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
        )
        figure.update_xaxes(title="Fee per admitted patient-month ($)", tickprefix="$", gridcolor="#E2E8F0")
        figure.update_yaxes(title="Trial count", gridcolor="#E2E8F0", rangemode="tozero")
        return figure

    def render_fee_comparison(self, view_model: PcaServiceFeeViewModel) -> go.Figure:
        request = view_model.response.request
        figure = go.Figure()
        if view_model.cost_supported_fees:
            figure.add_trace(go.Box(
                y=[float(value) for value in view_model.cost_supported_fees],
                name="CCC cost-supported fee",
                marker_color="#2563EB",
                boxpoints="outliers",
            ))
        if view_model.alerta_affordable_fees:
            figure.add_trace(go.Box(
                y=[float(value) for value in view_model.alerta_affordable_fees],
                name="AF affordable ceiling",
                marker_color="#0F766E",
                boxpoints="outliers",
            ))
        if view_model.cost_supported_fees or view_model.alerta_affordable_fees:
            figure.add_hline(
                y=float(request.proposed_ccc_fee_per_patient),
                line={"color": "#C2410C", "width": 2, "dash": "dash"},
                annotation_text=f"Proposed fee ${request.proposed_ccc_fee_per_patient:,.2f}",
                annotation_position="top left",
            )
        figure.update_layout(
            title="CCC cost-supported fee and AF affordable ceiling",
            height=380,
            margin={"l": 72, "r": 20, "t": 60, "b": 70},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
        )
        figure.update_yaxes(title="Fee per admitted patient-month ($)", tickprefix="$", gridcolor="#E2E8F0", zeroline=True)
        return figure
