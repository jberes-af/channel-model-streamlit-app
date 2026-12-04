# src/gui/streamlit/screens/partnership/results/section_monthly.py

import pandas as pd
import streamlit as st

from src.application.use_cases.partnership.partnership_model_dtos import (
    PartnershipModelResponse
)


def render_monthly_allocation_section(
        r: PartnershipModelResponse,
) -> None:
    st.html(
        """
        <style>
        .st-key-results_monthly_allocation_expander details {
            border: none;
        }
        .st-key-results_monthly_allocation_expander details summary p {
            font-size: 1.5rem;
            font-weight: 600;
        }
        </style>
        """
    )

    with st.expander(
            label="Monthly Schedule",
            expanded=False,
            key="results_monthly_allocation_expander",
    ):
        # st.markdown("#### Monthly cohort and allocation schedule")

        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Month": x.month,
                        "Opening customers": float(x.opening_customers),
                        "Activations": float(x.new_activations),
                        "Active": float(x.active_customers),
                        "Exits": float(x.exits),
                        "Survivors": float(x.surviving_customers),
                        "Collections": f"${x.total_collections:,.2f}",
                        "Practitioner": f"${x.practitioner_allocation:,.2f}",
                        "CCC service revenue": f"${x.ccc_fee:,.2f}",

                        "CCC internal costs": (
                            "Not estimated"
                            if x.ccc_internal_costs is None
                            else f"${x.ccc_internal_costs:,.2f}"
                        ),

                        "CCC contribution": (
                            "Not estimated"
                            if x.ccc_contribution is None
                            else f"${x.ccc_contribution:,.2f}"
                        ),

                        "AF residual": f"${x.af_residual_receipts:,.2f}",
                        "AF recurring costs": f"${x.af_recurring_costs:,.2f}",
                        "AF fixed costs": f"${x.af_fixed_costs:,.2f}",
                        "One-time spend": f"${x.one_time_spending:,.2f}",
                        "AF cash flow": f"${x.af_cash_flow:,.2f}",
                        "Cumulative AF cash": f"${x.cumulative_af_cash:,.2f}",
                    }
                    for x in r.monthly_results
                ]
            ),
            hide_index=True, width="stretch"
        )
