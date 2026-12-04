# subsection_simulation_inputs.py

from decimal import Decimal

import streamlit as st

from src.gui.streamlit.screens.pca.pca_shared import (
    to_decimal_type
)


def render_simulation_inputs() -> tuple[int, int, Decimal]:
    with st.expander(
            'Simulation Inputs',
            expanded=False
    ):
        random_seed = int(
            st.number_input(
                "Random seed",
                min_value=0,
                max_value=2_147_483_647,
                value=2026,
                step=1,
                key="pca_random_seed",
                help=
                "Same request and seed reproduce the same trial streams.",
            ))
        simulation_trials = int(
            st.number_input(
                "Simulation trials",
                min_value=1,
                max_value=5000,
                value=500,
                step=1,
                key="pca_simulation_trials",
                help="Summaries are empirical simulation percentiles, "
                     "not confidence intervals.",
            ))
        fee = to_decimal_type(
            st.number_input(
                "CCC proposed fee per active patient-month ($)",
                min_value=0.0,
                value=50.0,
                step=0.01,
                key="pca_ccc_fee",
                help=
                "Compared as an alternative to percentage-based CCC receipts; "
                "the two structures are not added together.",
            ))

        return random_seed, simulation_trials, fee
