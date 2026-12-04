# src/gui/streamlit/screens/pca/subsection_inputs_pca_availability.py

from decimal import Decimal
from types import MappingProxyType
from typing import Mapping

import streamlit as st

from src.gui.streamlit.screens.pca.pca_shared import (
    to_decimal_type,
    PcaTimeAvailabilityInputs
)

_HELP_LOOKUP: Mapping[str, str] = MappingProxyType({
    "paid_hours": "PCA compensation uses all paid hours, including coordination and other activities.",
    "weeks": "A modeled-month time-budget convention, ot a multi-month projection. Use one convention consistently.",
    "productivity": "The remaining allowance includes activities outside modeled productive work.",
    "coordination": "Uses the same paid-time denominator as productivity. Coordination reduces patient-session capacity.",
})


def _format_expander() -> None:
    st.html(
        """
        <style>
        .st-key-pca_time_availability_expander details {
            border: none;
        }
        .st-key-pca_time_availability_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def render_pca_time_availability() -> PcaTimeAvailabilityInputs:
    # st.markdown("**PCA Availability**")

    _format_expander()

    with st.expander(
            "01: PCA Availability",
            expanded=False,
            key="pca_time_availability_expander",
    ):
        col1, _ = st.columns(
            [1, 2],
            gap="medium",
        )

        with col1:
            weeks = to_decimal_type(
                st.number_input(
                    "Weeks per Month",
                    min_value=0.01,
                    value=4.0,
                    step=0.1,
                    key="pca_weeks_per_month",
                    help=_HELP_LOOKUP["weeks"],
                ))

        col3, col4 = st.columns(
            [1, 2],
            gap="medium",
        )

        with col3:
            paid_hours = to_decimal_type(
                st.number_input(
                    "Paid Hours per Week",
                    min_value=0.0,
                    value=40.0,
                    step=1.0,
                    key="pca_paid_hours",
                    help=_HELP_LOOKUP["paid_hours"],
                ))

        with col4:
            productivity = to_decimal_type(
                st.slider(
                    "Productive Time as %-of-Paid-Time",
                    0,
                    100,
                    90,
                    key="pca_productivity_pct",
                    help=_HELP_LOOKUP["productivity"],
                )) / Decimal(100)

            coordination = to_decimal_type(
                st.slider(
                    "Coordination with Practitioner as %-of-Paid-Time",
                    0,
                    100,
                    10,
                    key="pca_coordination_pct",
                    help=_HELP_LOOKUP["coordination"],
                )) / Decimal(100)

    return PcaTimeAvailabilityInputs(
        weekly_paid_hours=paid_hours,
        weeks_per_month=weeks,
        productive_time_fraction=productivity,
        coordination_time_fraction=coordination,
    )
