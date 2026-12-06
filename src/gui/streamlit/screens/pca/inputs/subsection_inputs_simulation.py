# src/gui/streamlit/screens/pca/inputs/subsection_inputs_simulation.py

from decimal import Decimal

import streamlit as st

from src.gui.streamlit.screens.pca.pca_shared import (
    to_decimal_type
)
from src.gui.streamlit.screens.pca.utils_pca_format import (
    _format_expander_pca_simulation
)


def render_simulation_inputs(
        title: str,
) -> tuple[int, int, Decimal, Decimal]:
    _format_expander_pca_simulation()

    with st.expander(
            label=title,
            expanded=False,
            key="simulation_inputs_expander",
    ):
        col, _ = st.columns([1, 3])

        with col:
            random_seed = int(
                st.number_input(
                    "Random Seed",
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
                    "Simulation Trials",
                    min_value=1,
                    max_value=5000,
                    value=500,
                    step=1,
                    key="pca_simulation_trials",
                    help="Summaries are empirical simulation percentiles, "
                         "not confidence intervals.",
                ))
            # fee_col, wage_col = st.columns(2)
            # with fee_col:
            fee = to_decimal_type(st.number_input(
                "CCC Fee per Patient-Month ($)",
                min_value=0.0,
                value=50.0,
                step=0.01,
                key="pca_ccc_fee",
                help=
                "Proposed CCC fee per active patient-month. Compared as an alternative to percentage-based CCC receipts; "
                "the two structures are not added together.",
            ))
            # with wage_col:
            pca_hourly_wage = to_decimal_type(st.number_input(
                "PCA Hourly Wage ($)",
                min_value=0.0,
                value=30.0,
                step=0.50,
                key="pca_hourly_wage",
                help="Assumed value; not a verified market wage.",
            ))

            return random_seed, simulation_trials, fee, pca_hourly_wage
