# src/infrastructure/visualization/plotly/pca_payment_arrangements_renderer.py

import plotly.graph_objects as go

from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentArrangementResult,
)


class PcaPaymentArrangementsRenderer:
    def render(
        self,
        arrangements: tuple[PcaPaymentArrangementResult, ...],
    ) -> go.Figure:
        rows = [
            item for item in arrangements
            if item.ccc_after_wages_per_patient_summary is not None
            and item.alerta_available_per_patient_summary is not None
        ]
        figure = go.Figure()
        if not rows:
            figure.add_annotation(
                text="No arrangements have evaluable patient-month results.",
                x=0.5,
                y=0.5,
                xref="paper",
                yref="paper",
                showarrow=False,
            )
            _layout(figure)
            return figure

        customdata = []
        for item in rows:
            ccc = item.ccc_total_payment_per_patient_summary
            customdata.append([
                item.session_count_mode,
                float(item.session_duration_mode),
                item.device_monitoring,
                f"{item.management_practitioner_share:.0%} / "
                f"{item.management_ccc_share:.0%} / "
                f"{item.management_alerta_share:.0%}",
                (
                    "Not applicable"
                    if item.device_monitoring == "Off"
                    else (
                        f"{item.device_practitioner_share:.0%} / "
                        f"{item.device_ccc_share:.0%} / "
                        f"{item.device_alerta_share:.0%}"
                    )
                ),
                float(item.fixed_fee),
                float(item.ccc_management_receipts_per_patient_mean)
                if item.ccc_management_receipts_per_patient_mean is not None else None,
                float(item.ccc_device_receipts_per_patient_mean)
                if item.ccc_device_receipts_per_patient_mean is not None else None,
                float(ccc.mean) if ccc else None,
                float(item.mean_patients_served)
                if item.mean_patients_served is not None else None,
                item.is_benchmark,
            ])

        figure.add_trace(go.Scatter(
            x=[float(item.ccc_after_wages_per_patient_summary.mean)
               for item in rows],
            y=[float(item.alerta_available_per_patient_summary.mean)
               for item in rows],
            mode="markers",
            name="Payment arrangements",
            marker={
                "color": [float(item.fixed_fee) for item in rows],
                "colorscale": "Viridis",
                "showscale": True,
                "colorbar": {"title": "Fixed fee ($)"},
                "symbol": ["diamond" if item.is_benchmark else "circle" for item in rows],
                "size": [12 if item.is_benchmark else 9 for item in rows],
                "line": {"color": "#293241", "width": 0.6},
                "opacity": 0.82,
            },
            customdata=customdata,
            hovertemplate=(
                "CCC after wages: $%{x:,.2f}/patient-month<br>"
                "Alerta available: $%{y:,.2f}/patient-month<br>"
                "Sessions mode: %{customdata[0]}<br>"
                "Minutes/session mode: %{customdata[1]:g}<br>"
                "Device monitoring: %{customdata[2]}<br>"
                "Management P/CCC/Alerta shares: %{customdata[3]}<br>"
                "Device P/CCC/Alerta shares: %{customdata[4]}<br>"
                "Fixed fee: $%{customdata[5]:,.2f}<br>"
                "CCC management receipts: $%{customdata[6]:,.2f}<br>"
                "CCC device receipts: $%{customdata[7]:,.2f}<br>"
                "CCC total payment: $%{customdata[8]:,.2f}<br>"
                "Mean patients served: %{customdata[9]:,.2f}<br>"
                "Benchmark: %{customdata[10]}<extra></extra>"
            ),
        ))
        figure.add_trace(go.Scatter(
            x=[None],
            y=[None],
            mode="markers",
            name="$50 benchmark; CCC shares 0%",
            marker={
                "symbol": "diamond",
                "size": 12,
                "color": "#5B4B8A",
                "line": {"color": "#293241", "width": 0.6},
            },
            hoverinfo="skip",
        ))
        figure.update_layout(
            xaxis_title="Mean CCC amount after PCA wages ($/patient-month)",
            yaxis_title="Mean Alerta available ($/patient-month)",
            legend={"orientation": "h", "y": 1.05, "x": 0},
            height=440,
        )
        _layout(figure)
        return figure


def _layout(figure: go.Figure) -> None:
    figure.update_layout(
        template="plotly_white",
        margin={"l": 20, "r": 20, "t": 26, "b": 24},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
