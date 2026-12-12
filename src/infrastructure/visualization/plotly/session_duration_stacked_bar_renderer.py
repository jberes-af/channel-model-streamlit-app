# src/infrastructure/visualization/plotly/session_duration_stacked_bar_renderer.py

from __future__ import annotations

import plotly.graph_objects as go

from src.interface_adapters.view_models.pca_patient_sessions_view_model import (
    PatientSessionDetailViewModel,
    SessionDurationStackedBarChartViewModel,
)

MAX_SESSION_SEGMENTS = 40

from src.infrastructure.visualization.plotly.shared_plotly import (
    FONT_SIZE_AXIS,
    FONT_SIZE_NOTES,
    FONT_SIZE_TITLE,
)


class PlotlySessionDurationStackedBarRenderer:
    _SESSION_COLORS = (
        "#2563EB", "#0F766E", "#C2410C", "#7C3AED",
        "#A16207", "#BE123C", "#0E7490", "#4D7C0F",
    )

    def render(self, view_model: SessionDurationStackedBarChartViewModel) -> go.Figure:
        patients = view_model.patients
        patient_labels = [f"Patient {row.patient.patient_id}" for row in patients]
        displayed_session_count = min(
            MAX_SESSION_SEGMENTS,
            max((len(row.patient.session_minutes) for row in patients), default=0),
        )
        figure = go.Figure()

        # Keep zero-session patients on the categorical axis without adding a
        # numeric bar coordinate that could affect the stacked duration range.
        if patient_labels:
            figure.add_trace(go.Scatter(
                x=[None] * len(patients),
                y=patient_labels,
                mode="markers",
                marker={"opacity": 0},
                showlegend=False,
                hoverinfo="skip",
            ))

        for session_index in range(displayed_session_count):
            session_number = session_index + 1
            color_index = session_index % len(self._SESSION_COLORS)
            x_values: list[float | None] = []
            customdata: list[list[object]] = []
            for row in patients:
                detail = row.patient
                if session_index < len(detail.session_minutes):
                    x_values.append(float(detail.session_minutes[session_index]))
                else:
                    x_values.append(None)
                customdata.append(self._hover_data(row, session_number))

            figure.add_trace(go.Bar(
                x=x_values,
                y=patient_labels,
                orientation="h",
                name=f"Sequence color {color_index + 1}",
                legendgroup=f"session-color-{color_index + 1}",
                showlegend=session_index < len(self._SESSION_COLORS),
                marker={
                    "color": self._SESSION_COLORS[color_index],
                    "line": {"color": "rgba(255,255,255,0.75)", "width": 0.5},
                },
                customdata=customdata,
                hovertemplate=(
                    "Simulated patient ID: %{customdata[0]}<br>"
                    "Session number: %{customdata[1]}<br>"
                    "Session duration: %{customdata[2]:.3f} minutes<br>"
                    "Total monthly session minutes: %{customdata[3]:.3f}<br>"
                    "Qualifying management minutes: %{customdata[4]}<br>"
                    "Modeled CPT codes / units: %{customdata[5]}<br>"
                    "Duration detail: %{customdata[6]}"
                    "<extra></extra>"
                ),
            ))

        figure.update_layout(
            barmode="stack",
            # About 30 pixels per visible patient keeps 20-row pages legible.
            height=max(220, min(760, 90 + 30 * len(patients))),
            margin={"l": 88, "r": 12, "t": 20, "b": 58},
            bargap=0.25,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            legend={
                "orientation": "h",
                "x": 0.5,
                "xanchor": "center",
                "y": -0.2,
                "yanchor": "top",
                "font": {"size": FONT_SIZE_NOTES},
                "title": {"text": "Session sequence color"},
            },
            hovermode="closest",
        )
        figure.update_xaxes(
            title="Sum of displayed individual session durations (minutes)",
            rangemode="tozero",
            gridcolor="#E2E8F0",
            zerolinecolor="#94A3B8",
            tickfont={"size": FONT_SIZE_AXIS},
            title_font={"size": FONT_SIZE_AXIS},
        )
        figure.update_yaxes(
            type="category",
            title="Simulated patient ID",
            categoryorder="array",
            categoryarray=patient_labels,
            autorange="reversed",
            tickfont={"size": FONT_SIZE_AXIS},
            title_font={"size": FONT_SIZE_AXIS},
        )
        return figure

    @staticmethod
    def _hover_data(
            row: PatientSessionDetailViewModel,
            session_number: int,
    ) -> list[object]:
        patient = row.patient
        detail_status = (
            "Complete"
            if row.session_duration_detail_complete
            else (
                f"Partial: {len(patient.session_minutes)} of "
                f"{patient.session_count} durations retained"
            )
        )
        code_units = "; ".join(
            f"{code.code}: {code.units:g}"
            for code in row.modeled_code_units
        ) or "No modeled code"
        duration = (
            patient.session_minutes[session_number - 1]
            if session_number <= len(patient.session_minutes)
            else None
        )
        return [
            patient.patient_id,
            session_number,
            float(duration) if duration is not None else None,
            float(patient.total_session_minutes),
            patient.qualifying_management_minutes,
            code_units,
            detail_status,
        ]
