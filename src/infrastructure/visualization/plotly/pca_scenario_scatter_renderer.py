# src/infrastructure/visualization/plotly/pca_scenario_scatter_renderer.py

import plotly.graph_objects as go

from src.interface_adapters.view_models.pca_scenario_dashboard_view_model import (
    PcaScenarioDashboardViewModel,
)


def render_pca_scenario_scatter(
    view_model: PcaScenarioDashboardViewModel,
    reference_scenario_id: str | None,
) -> go.Figure:
    figure = go.Figure()
    plotted = [
        row for row in view_model.rows
        if row.result.ccc_funding_per_patient_summary is not None
        and row.result.alerta_receipts_per_patient_mean is not None
    ]
    for device_mode, color, symbol in (
        ("Off", "#2563EB", "circle"),
        ("On", "#D97706", "diamond"),
    ):
        rows = [row for row in plotted if row.result.device_monitoring == device_mode]
        if not rows:
            continue
        customdata = []
        for row in rows:
            result = row.result
            summary = result.ccc_funding_per_patient_summary
            customdata.append([
                row.label,
                float(summary.p10),
                float(summary.p90),
                _percentage(result.fee_coverage_fraction),
                result.session_count_mode,
                float(result.session_duration_mode),
                float(result.mean_patients_served) if result.mean_patients_served is not None else None,
                _shares(result.management_allocation),
                _shares(result.device_allocation) if result.device_allocation is not None else "Not applicable (device off)",
            ])
        figure.add_trace(go.Scatter(
            x=[float(row.result.ccc_funding_per_patient_summary.median) for row in rows],
            y=[float(row.result.alerta_receipts_per_patient_mean) for row in rows],
            mode="markers",
            name=f"Device monitoring {device_mode}",
            marker={"color": color, "symbol": symbol, "size": 10, "opacity": 0.78},
            customdata=customdata,
            hovertemplate=(
                "%{customdata[0]}<br>"
                "Median CCC funding: $%{x:,.2f} per patient-month<br>"
                "Mean Alerta Family receipts: $%{y:,.2f} per patient-month<br>"
                "CCC funding simulation P10/P90: $%{customdata[1]:,.2f} / $%{customdata[2]:,.2f}<br>"
                "Fee coverage frequency: %{customdata[3]}<br>"
                "Session-count mode: %{customdata[4]}<br>"
                "Session-duration mode: %{customdata[5]:.2f} minutes<br>"
                "Mean patients served per PCA-month: %{customdata[6]:.2f}<br>"
                "Management shares P/CCC/AF: %{customdata[7]} of total component collections<br>"
                "Device shares P/CCC/AF: %{customdata[8]} of total component collections"
                "<extra></extra>"
            ),
        ))

    selected = next(
        (row for row in plotted if row.scenario_id == reference_scenario_id),
        None,
    )
    if selected is not None:
        summary = selected.result.ccc_funding_per_patient_summary
        figure.add_trace(go.Scatter(
            x=[float(summary.median)],
            y=[float(selected.result.alerta_receipts_per_patient_mean)],
            mode="markers",
            name="Selected reference",
            marker={
                "symbol": "circle-open",
                "size": 19,
                "color": "#111827",
                "line": {"width": 2.5, "color": "#111827"},
            },
            hoverinfo="skip",
            showlegend=True,
        ))

    fee = float(view_model.fee_per_patient_month)
    x_values = [float(row.result.ccc_funding_per_patient_summary.median) for row in plotted]
    x_min = min([0.0, *x_values])
    x_max = max([fee, *x_values])
    if x_max == x_min:
        x_max = x_min + 1.0
    else:
        x_max += max((x_max - x_min) * 0.08, 0.5)
    figure.add_shape(
        type="line", x0=fee, x1=fee, y0=0, y1=1, yref="paper",
        line={"color": "#334155", "width": 2, "dash": "dash"},
    )
    figure.add_annotation(
        x=fee, y=1, yref="paper", text=f"Submitted CCC fee: ${fee:,.2f}",
        showarrow=False, xanchor="right", yanchor="bottom",
        font={"size": 10, "color": "#334155"},
    )
    figure.update_layout(
        title={"text": "Full sweep: CCC funding and Alerta Family receipts", "font": {"size": 15}},
        height=390,
        margin={"l": 70, "r": 20, "t": 58, "b": 62},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend={"orientation": "h", "y": -0.22, "x": 0.5, "xanchor": "center"},
        hovermode="closest",
    )
    figure.update_xaxes(
        title="Median CCC funding per patient-month ($)",
        range=[x_min, x_max],
        tickprefix="$",
        gridcolor="#E2E8F0",
        zerolinecolor="#94A3B8",
    )
    figure.update_yaxes(
        title="Mean Alerta Family receipts per patient-month ($)",
        rangemode="tozero",
        tickprefix="$",
        gridcolor="#E2E8F0",
        zerolinecolor="#94A3B8",
    )
    return figure


def _shares(allocation) -> str:
    return (
        f"{allocation.practitioner_share:.1%} / "
        f"{allocation.ccc_share:.1%} / {allocation.alerta_share:.1%}"
    )


def _percentage(value) -> str:
    return f"{value:.1%}" if value is not None else "Not evaluable"
