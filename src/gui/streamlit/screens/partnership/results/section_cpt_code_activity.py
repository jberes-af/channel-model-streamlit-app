# src/gui/streamlit/screens/partnership/results/section_cpt_code_activity.py

import pandas as pd
import streamlit as st

from src.application.use_cases.partnership.partnership_model_dtos import (
    PartnershipModelResponse
)


def render_cpt_code_section(
        r: PartnershipModelResponse,
) -> None:
    st.html(
        """
        <style>
        .st-key-results_cpt_code_expander details {
            border: none;
        }
        .st-key-results_cpt_code_expander details summary p {
            font-size: 1.5rem;
            font-weight: 600;
        }
        </style>
        """
    )

    with st.expander(
            label="Expected Activity per CPT Code",
            expanded=False,
            key="results_cpt_code_expander",
    ):
        # st.markdown("#### Expected Activity per CPT Code")

        st.dataframe(pd.DataFrame(
            [
                {"Code": x.code, "Service":
                    x.description,

                 "Units / active patient-month":
                     float(x.expected_units_per_active_patient_month),

                 "Expected units over cohort horizon":
                     float(x.annual_expected_units),

                 "Allowed / unit":
                     f"${x.unit_allowed_amount:.2f}",

                 "Expected collections over horizon":
                     f"${x.annual_expected_collections:,.2f}"

                 } for x in r.code_results
            ]
        ),
            hide_index=True,
            width="stretch"
        )
