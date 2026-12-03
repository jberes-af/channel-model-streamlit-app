# src/gui/streamlit/screens/partnership/section_results.py

import pandas as pd
import streamlit as st

from src.interface_adapters.presenters.partnership_model_presenter import (
    PartnershipModelViewModel,
)


def render_results_section(view_model: PartnershipModelViewModel | None) -> None:
    if view_model is None:
        st.info("Set assumptions and run the model.")
        return

    r = view_model.response
    st.subheader("Per active patient-month economics")
    metrics = st.columns(5)
    values = (("RTM collections", r.expected_total_collections_per_active_patient_month),
              ("Practitioner allocation", r.practitioner_allocation_per_active_patient_month),
              ("CCC bundled fee", r.ccc_fee_per_active_patient_month),
              ("AF residual receipts", r.af_residual_per_active_patient_month),
              ("AF operating contribution", r.af_operating_contribution_per_active_patient_month))
    for col, (label, val) in zip(metrics, values): col.metric(label, f"${val:,.2f}")
    st.caption(
        f"Management ${r.expected_management_collections_per_active_patient_month:,.2f}; device ${r.expected_device_collections_per_active_patient_month:,.2f}. CCC costs: {'not estimated' if r.ccc_costs is None else f'${r.ccc_costs:,.2f}'}.")
    st.caption(
        f"Horizon totals: collections ${r.total_collections:,.2f}; AF recurring costs ${r.total_af_recurring_costs:,.2f}; AF fixed costs ${r.total_af_fixed_costs:,.2f}; CCC service revenue ${r.ccc_revenue:,.2f}; CCC costs {'not estimated' if r.ccc_costs is None else f'${r.ccc_costs:,.2f}'}.")
    if r.ccc_costs is not None:
        st.caption(
            f"CCC estimated contribution over horizon: ${r.ccc_contribution:,.2f} (includes optional fixed program cost).")
    st.write(
        f"Operating break-even collections: {'unattainable' if r.operating_break_even_collections is None else f'${r.operating_break_even_collections:,.2f}'} per active month. {r.operating_break_even_status}.")
    if r.economic_break_even_collections is not None:
        st.write(
            f"Economic break-even including hardware recovery allowance: ${r.economic_break_even_collections:,.2f}/active month; allowance ${r.hardware_recovery_allowance_per_active_patient_month:,.2f} is analytical, not monthly cash spending.")
    else:
        st.write(f"Economic break-even: {r.economic_break_even_status}.")
    st.write(
        f"Total one-time AF activation spending over the horizon ${r.total_upfront_spending:,.2f}; maximum funding need ${r.maximum_funding_need:,.2f}; cohort payback: {r.cohort_payback_status}; program payback: {r.program_payback_status}.")
    st.subheader("Per-code expected activity")
    st.dataframe(pd.DataFrame([{"Code": x.code, "Service": x.description,
                                "Units / active patient-month": float(x.expected_units_per_active_patient_month),
                                "Expected units over cohort horizon": float(x.annual_expected_units),
                                "Allowed / unit": f"${x.unit_allowed_amount:.2f}",
                                "Expected collections over horizon": f"${x.annual_expected_collections:,.2f}"} for x
                               in r.code_results]), hide_index=True, width="stretch")
    st.subheader("Monthly cohort and allocation schedule")
    st.dataframe(pd.DataFrame([{"Month": x.month, "Opening customers": float(x.opening_customers),
                                "Activations": float(x.new_activations), "Active": float(x.active_customers),
                                "Exits": float(x.exits), "Survivors": float(x.surviving_customers),
                                "Collections": f"${x.total_collections:,.2f}",
                                "Practitioner": f"${x.practitioner_allocation:,.2f}",
                                "CCC service revenue": f"${x.ccc_fee:,.2f}", "CCC internal costs": (
            "Not estimated" if x.ccc_internal_costs is None else f"${x.ccc_internal_costs:,.2f}"),
                                "CCC contribution": (
                                    "Not estimated" if x.ccc_contribution is None else f"${x.ccc_contribution:,.2f}"),
                                "AF residual": f"${x.af_residual_receipts:,.2f}",
                                "AF recurring costs": f"${x.af_recurring_costs:,.2f}",
                                "AF fixed costs": f"${x.af_fixed_costs:,.2f}",
                                "One-time spend": f"${x.one_time_spending:,.2f}",
                                "AF cash flow": f"${x.af_cash_flow:,.2f}",
                                "Cumulative AF cash": f"${x.cumulative_af_cash:,.2f}"} for x in r.monthly_results]),
                 hide_index=True, width="stretch")
    st.subheader("Practitioner-retention sensitivity")
    st.dataframe(pd.DataFrame([{"Retention": f"{x.practitioner_retention:.0%}",
                                "AF residual / active month": f"${x.af_residual_per_active_patient_month:,.2f}",
                                "AF operating contribution": f"${x.af_operating_contribution_per_active_patient_month:,.2f}",
                                "Break-even": (
                                    "Unattainable" if x.operating_break_even_collections is None else f"${x.operating_break_even_collections:,.2f}")}
                               for x in r.retention_sensitivity]), hide_index=True, width="stretch")
