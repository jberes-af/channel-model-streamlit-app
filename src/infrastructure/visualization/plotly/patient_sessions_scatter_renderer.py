# src/infrastructure/visualization/plotly/patient_sessions_scatter_renderer.py

from __future__ import annotations

import plotly.graph_objects as go

from src.interface_adapters.view_models.pca_patient_sessions_view_model import (
    PatientOverviewScatterChartViewModel,
    PatientSessionDetailViewModel,
)

from src.infrastructure.visualization.plotly.shared_plotly import (
    FONT_SIZE_AXIS,
    FONT_SIZE_NOTES,
    FONT_SIZE_TITLE,
)


class PlotlyPatientSessionsScatterRenderer:
    _COLORS = (
        "#2563EB", "#0F766E", "#C2410C", "#7C3AED",
        "#A16207", "#BE123C", "#0E7490", "#4D7C0F",
    )

    def __init__(
            self,
            *,
            height: int = 430.,
            font_size_axis=FONT_SIZE_AXIS,
            font_size_notes=FONT_SIZE_NOTES,
            font_size_title=FONT_SIZE_TITLE,
    ) -> None:
        self._height = height
        self._font_size_axis = font_size_axis
        self._font_size_notes = font_size_notes
        self._font_size_title = font_size_title

    def render(self, view_model: PatientOverviewScatterChartViewModel) -> go.Figure:
        categories = sorted({
            patient.code_combination_label for patient in view_model.patients
        })
        color_by_category = {
            category: self._COLORS[index % len(self._COLORS)]
            for index, category in enumerate(categories)
        }

        figure = go.Figure()
        for category in categories:
            patients = tuple(
                patient for patient in view_model.patients
                if patient.code_combination_label == category
            )
            figure.add_trace(go.Scatter(
                x=[patient.patient.session_count for patient in patients],
                y=[float(patient.patient.total_session_minutes) for patient in patients],
                mode="markers",
                name=category,
                marker={
                    "color": color_by_category[category],
                    "size": 9,
                    "opacity": 0.68,
                    "line": {"width": 0.5, "color": "rgba(15,23,42,0.35)"},
                },
                customdata=[self._hover_data(patient) for patient in patients],
                hovertemplate=(
                    "Simulated patient ID: %{customdata[0]}<br>"
                    "Session count: %{x:d}<br>"
                    "Individual session durations (minutes): %{customdata[1]}<br>"
                    "Duration detail: %{customdata[2]}<br>"
                    "Total monthly session minutes: %{y:.3f}<br>"
                    "Qualifying management minutes: %{customdata[3]}<br>"
                    "Modeled CPT codes / units: %{customdata[4]}<br>"
                    "Reference reimbursement: %{customdata[5]:$,.2f}<br>"
                    "Expected management collections: %{customdata[6]:$,.2f}"
                    "<extra></extra>"
                ),
            ))

        figure.update_layout(
            title={
                "text": (
                    "Simulated patient workload by modeled CPT code combination"
                ),
                "font": {"size": self._font_size_title},
            },
            height=self._height,
            margin={"l": 12, "r": 12, "t": 54, "b": 75},
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend={
                "orientation": "h",
                "x": 0.5,
                "xanchor": "center",
                "y": -0.18,
                "yanchor": "top",
                "font": {"size": self._font_size_notes},
                "title": {"text": "Modeled CPT code combination"},
            },
            hovermode="closest",
        )
        figure.update_xaxes(
            title="Sessions per simulated patient-month",
            dtick=1,
            tickformat="d",
            rangemode="tozero",
            gridcolor="#E2E8F0",
            zerolinecolor="#94A3B8",
            tickfont={"size": self._font_size_axis},
            title_font={"size": self._font_size_axis},
        )
        figure.update_yaxes(
            title="Total monthly session minutes",
            rangemode="tozero",
            gridcolor="#E2E8F0",
            zerolinecolor="#94A3B8",
            tickfont={"size": self._font_size_axis},
            title_font={"size": self._font_size_axis},
        )
        return figure

    @staticmethod
    def _hover_data(patient: PatientSessionDetailViewModel) -> list[object]:
        detail = patient.patient
        preview_limit = 10
        duration_preview = ", ".join(
            f"{value:.3f}" for value in detail.session_minutes[:preview_limit]
        )
        if len(detail.session_minutes) > preview_limit:
            duration_preview += (
                f", … ({len(detail.session_minutes) - preview_limit} more stored)"
            )
        if not duration_preview:
            duration_preview = "None stored"

        if patient.session_duration_detail_complete:
            completeness = "Complete"
        else:
            completeness = (
                f"Partial: {len(detail.session_minutes)} of "
                f"{detail.session_count} durations retained"
            )

        code_units = "; ".join(
            f"{code.code}: {code.units:g}"
            for code in patient.modeled_code_units
        ) or "No modeled code"
        return [
            detail.patient_id,
            duration_preview,
            completeness,
            detail.qualifying_management_minutes,
            code_units,
            float(detail.reference_reimbursement),
            float(detail.expected_management_collections),
        ]
