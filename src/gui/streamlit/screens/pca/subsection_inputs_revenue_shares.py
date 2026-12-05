# src/gui/streamlit/screens/pca/subsection_inputs_revenue_shares.py

from decimal import Decimal

import streamlit as st

from src.gui.streamlit.screens.pca.pca_shared import (
    PCA_INPUTS_TEXT_NOTES_LOOKUP,
    to_decimal_type
)
from src.gui.streamlit.screens.pca.utils_pca_format import (
    _format_expander_pca_revenue_sharing
)


def render_rtm_revenue_percent_allocations() -> tuple[Decimal, Decimal, Decimal]:
    # st.subheader("Allocation of RTM management collections")

    _format_expander_pca_revenue_sharing()

    with st.expander(
            "03: RTM Collections Allocation",
            expanded=False,
            key="rtm_allocation_expander",
    ):
        col11, _ = st.columns(2, gap="medium")

        with col11:
            practitioner_share = to_decimal_type(
                st.slider(
                    "Practitioner Share (%)",
                    0,
                    100,
                    50,
                    key="pca_practitioner_share_pct",
                    help=PCA_INPUTS_TEXT_NOTES_LOOKUP["help_practitioner_rev_share"],
                )) / Decimal(100)

            ccc_share = to_decimal_type(
                st.slider(
                    "CCC Share (%)",
                    0,
                    100,
                    25,
                    key="pca_ccc_share_pct",
                    help=PCA_INPUTS_TEXT_NOTES_LOOKUP["help_ccc_rev_share"],
                )) / Decimal(100)

            alerta_share = Decimal(1) - practitioner_share - ccc_share

            st.metric(
                "Alerta Family Share (%)",
                f"{max(Decimal(0), alerta_share) * 100:.0f}%"
                if alerta_share >= 0 else "Shares exceed 100%",
            )

            if alerta_share < 0:
                st.error(PCA_INPUTS_TEXT_NOTES_LOOKUP["aleta_error_rev_share"])

            return practitioner_share, ccc_share, alerta_share
