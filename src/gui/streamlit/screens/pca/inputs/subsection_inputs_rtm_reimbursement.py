# src/gui/streamlit/screens/pca/inputs/subsection_inputs_rtm_reimbursement.py

from collections.abc import Mapping
from decimal import Decimal
from types import MappingProxyType

import streamlit as st

from src.gui.streamlit.screens.pca.pca_shared import (
    to_decimal_type
)
from src.gui.streamlit.screens.pca.utils_pca_format import (
    _format_expander_pca_rtm_reimbursement
)

_CAPTION_LOOKUP: Mapping[str, str] = MappingProxyType({
    "caption_1": "Only the modeled qualifying share of patient-session "
                 "time is considered. Eligibility and collections remain "
                 "expected-value multipliers; the PCA title alone does "
                 "not establish qualifying work."
})


def render_rtm_reimbursement_assumptions(
) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    # st.subheader("RTM management reimbursement assumptions")

    _format_expander_pca_rtm_reimbursement()

    with st.expander(
            "04: RTM Reimbursement Assumptions",
            expanded=False,
            key="rtm_reimbursement_expander",
    ):
        col13, _ = st.columns(2, gap="medium")

        with col13:
            qualifying_share = to_decimal_type(
                st.slider(
                    "Session Time Qualifying for Management (%)",
                    0,
                    100,
                    95,
                    key="pca_qualifying_share_pct",
                    help=
                    "Provisional 95% assumption. Fractional qualifying minutes are "
                    "rounded down before monthly code selection.",
                )) / Decimal(100)
            management_eligibility = to_decimal_type(
                st.slider(
                    "Management-service Eligibility (%)",
                    0,
                    100,
                    100,
                    key="pca_management_eligibility_pct",
                    help=
                    "Provisional assumption; actual coverage and eligibility vary.",
                )) / Decimal(100)
            live_eligibility = to_decimal_type(
                st.slider(
                    "Qualifying Interaction Eligibility (%)",
                    0,
                    100,
                    95,
                    key="pca_live_eligibility_pct",
                    help=
                    "Provisional assumption consistent with the existing Partnership Model.",
                )) / Decimal(100)
            collection = to_decimal_type(
                st.slider(
                    "Collection realization (%)",
                    0,
                    100,
                    100,
                    key="pca_collection_pct",
                    help=
                    "Expected-value collection factor, not a random event in each trial.",
                )) / Decimal(100)

            st.caption(_CAPTION_LOOKUP["caption_1"])

            return qualifying_share, management_eligibility, live_eligibility, collection
