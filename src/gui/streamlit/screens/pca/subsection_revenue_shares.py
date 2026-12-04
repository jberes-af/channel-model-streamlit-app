# subsection_revenue_shares.py

from decimal import Decimal

import streamlit as st

from src.gui.streamlit.screens.pca.pca_shared import (
    to_decimal_type
)


def render_rtm_revenue_percent_allocations() -> tuple[Decimal, Decimal, Decimal]:
    # st.subheader("Allocation of RTM management collections")

    with st.expander(
            "Allocation of RTM management collections",
        expanded=False,
    ):
        practitioner_share = to_decimal_type(
            st.slider(
                "Practitioner share (%)",
                0,
                100,
                50,
                key="pca_practitioner_share_pct",
                help=
                "Provisional editable share of realized management collections.",
            )) / Decimal(100)

        ccc_share = to_decimal_type(
            st.slider(
                "CCC share (%)",
                0,
                100,
                25,
                key="pca_ccc_share_pct",
                help="Provisional 25% assumption because no deliberate "
                     "CCC-share default is configured elsewhere.",
            )) / Decimal(100)

        alerta_share = Decimal(1) - practitioner_share - ccc_share

        st.metric(
            "Alerta share (%)",
            f"{max(Decimal(0), alerta_share) * 100:.0f}%"
            if alerta_share >= 0 else "Shares exceed 100%",
        )
        if alerta_share < 0:
            st.error(
                "Practitioner and CCC shares cannot exceed 100% combined."
            )

    return practitioner_share, ccc_share, alerta_share
