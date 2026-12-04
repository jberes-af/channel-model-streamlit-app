# src/gui/streamlit/screens/partnership/results/section_practitioner_share_sensitivity.py

import pandas as pd
import streamlit as st

from src.application.use_cases.partnership.partnership_model_dtos import (
    PartnershipModelResponse
)


def render_practitioner_share_sensitivity_section(
        r: PartnershipModelResponse,
):
    st.html(
        """
        <style>
        .st-key-results_practitioner_sensitivity_expander details {
            border: none;
        }
        .st-key-results_practitioner_sensitivity_expander details summary p {
            font-size: 1.5rem;
            font-weight: 600;
        }
        </style>
        """
    )

    with st.expander(
            label="Practitioner Share Sensitivity",
            expanded=False,
            key="results_practitioner_sensitivity_expander",
    ):
        # st.markdown("#### Practitioner Share Sensitivity")
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Practitioner share of RTM collections":
                            f"{x.practitioner_share_of_rtm_collections:.0%}",

                        "AF residual / active month":
                            f"${x.af_residual_per_active_patient_month:,.2f}",

                        "AF operating contribution":
                            f"${x.af_operating_contribution_per_active_patient_month:,.2f}",

                        "Break-even": (
                            "Unattainable"
                            if x.operating_break_even_collections is None
                            else f"${x.operating_break_even_collections:,.2f}"
                        )
                    }

                    for x in r.practitioner_share_sensitivity]
            ),
            hide_index=True,
            width="stretch",
        )
