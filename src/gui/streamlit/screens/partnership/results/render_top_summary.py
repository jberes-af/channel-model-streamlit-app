# src/gui/streamlit/screens/partnership/results/render_top_summary.py

import pandas as pd
import streamlit as st

from src.application.use_cases.partnership.partnership_model_dtos import (
    PartnershipModelResponse
)


def render_results_top_summary(
        r: PartnershipModelResponse,
) -> None:
    st.markdown("#### Summary per Active Patient-month")

    metrics = st.columns(5)

    values = (
        ("RTM collections", r.expected_total_collections_per_active_patient_month),
        ("Practitioner allocation", r.practitioner_allocation_per_active_patient_month),
        ("CCC bundled fee", r.ccc_fee_per_active_patient_month),
        ("AF residual receipts", r.af_residual_per_active_patient_month),
        ("AF operating contribution", r.af_operating_contribution_per_active_patient_month)
    )

    for col, (label, val) in zip(metrics, values):
        col.metric(label, f"${val:,.2f}")

    st.caption(
        f"Management ${r.expected_management_collections_per_active_patient_month:,.2f}; "
        f"device ${r.expected_device_collections_per_active_patient_month:,.2f}. "
        f"CCC costs: {'not estimated' if r.ccc_costs is None else f'${r.ccc_costs:,.2f}'}."
    )

    st.caption(
        f"Horizon totals: collections ${r.total_collections:,.2f}; "
        f"AF recurring costs ${r.total_af_recurring_costs:,.2f}; "
        f"AF fixed costs ${r.total_af_fixed_costs:,.2f}; "
        f"CCC service revenue ${r.ccc_revenue:,.2f}; "
        f"CCC costs {'not estimated' if r.ccc_costs is None else f'${r.ccc_costs:,.2f}'}."
    )

    if r.ccc_costs is not None:
        st.caption(
            f"CCC estimated contribution over horizon: ${r.ccc_contribution:,.2f} "
            f"(includes optional fixed program cost)."
        )

    st.write(
        f"Operating break-even collections: "
        f"{'unattainable'
        if r.operating_break_even_collections is None
        else f'${r.operating_break_even_collections:,.2f}'} per active month. "
        f"{r.operating_break_even_status}."
    )

    if r.economic_break_even_collections is not None:
        st.write(
            f"Economic break-even including hardware recovery allowance:"
            f" ${r.economic_break_even_collections:,.2f}/active month; "
            f"allowance ${r.hardware_recovery_allowance_per_active_patient_month:,.2f} "
            f"is analytical, not monthly cash spending."
        )

    else:
        st.write(f"Economic break-even: {r.economic_break_even_status}.")

    st.write(
        f"Total one-time AF activation spending over the horizon ${r.total_upfront_spending:,.2f};"
        f" maximum funding need ${r.maximum_funding_need:,.2f};"
        f" cohort payback: {r.cohort_payback_status};"
        f" program payback: {r.program_payback_status}."
    )
