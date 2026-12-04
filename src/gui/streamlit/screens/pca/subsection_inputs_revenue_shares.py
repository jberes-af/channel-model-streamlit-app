# subsection_inputs_revenue_shares.py

from collections.abc import Mapping
from decimal import Decimal
from types import MappingProxyType

import streamlit as st

from src.gui.streamlit.screens.pca.pca_shared import (
    to_decimal_type
)

_DESCRIPTIVE_TEXT_LOOKUP: Mapping[str, str] = MappingProxyType({
    "help_practitioner": "Provisional editable share of realized management collections.",
    "help_ccc": "Provisional 25% assumption because no deliberate CCC-share default is configured elsewhere.",
    "aleta_error": "Practitioner and CCC shares cannot exceed 100% combined.",
})


def _format_expander() -> None:
    st.html(
        """
        <style>
        .st-key-rtm_allocation_expander details {
            border: none;
        }
        .st-key-rtm_allocation_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def render_rtm_revenue_percent_allocations() -> tuple[Decimal, Decimal, Decimal]:
    # st.subheader("Allocation of RTM management collections")

    _format_expander()

    with st.expander(
            "03: RTM Collections Allocation",
            expanded=False,
            key="rtm_allocation_expander",
    ):
        practitioner_share = to_decimal_type(
            st.slider(
                "Practitioner Share (%)",
                0,
                100,
                50,
                key="pca_practitioner_share_pct",
                help=_DESCRIPTIVE_TEXT_LOOKUP["help_practitioner"],
            )) / Decimal(100)

        ccc_share = to_decimal_type(
            st.slider(
                "CCC Share (%)",
                0,
                100,
                25,
                key="pca_ccc_share_pct",
                help=_DESCRIPTIVE_TEXT_LOOKUP["help_ccc"],
            )) / Decimal(100)

        alerta_share = Decimal(1) - practitioner_share - ccc_share

        st.metric(
            "Alerta Family Share (%)",
            f"{max(Decimal(0), alerta_share) * 100:.0f}%"
            if alerta_share >= 0 else "Shares exceed 100%",
        )

        if alerta_share < 0:
            st.error(_DESCRIPTIVE_TEXT_LOOKUP["aleta_error"])

    return practitioner_share, ccc_share, alerta_share
