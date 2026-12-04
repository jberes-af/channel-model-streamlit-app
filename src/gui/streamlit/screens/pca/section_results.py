# src/gui/streamlit/screens/pca/section_results.py

from decimal import Decimal

import streamlit as st

from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel


COUNT_METRICS = {
    "admitted_patients": "Patients admitted",
    "total_sessions": "Patient sessions delivered",
    "zero_workload_patients": "Zero-workload patient-months admitted",
    "qualifying_patients": "Patients with qualifying management activity",
    "qualifying_minutes": "Qualifying management minutes",
}
TIME_METRICS = {
    "used_minutes": "Used patient-session minutes",
    "unused_minutes": "Unused patient-session minutes",
    "utilization": "Capacity utilization",
    "average_sessions_per_patient": "Realized sessions per admitted patient",
    "average_minutes_per_session": "Realized minutes per session",
}
REIMBURSEMENT_METRICS = {
    "reference_reimbursement": "Reference CPT reimbursement",
    "management_collections": "Expected RTM management collections",
    "practitioner_receipts": "Practitioner receipts",
    "ccc_share_receipts": "CCC percentage-share receipts",
    "alerta_receipts": "Alerta receipts",
}
FEE_METRICS = {
    "fixed_fee_receipts": "CCC fixed-fee alternative receipts",
    "ccc_receipts_difference": "CCC percentage receipts minus fixed-fee receipts",
    "required_ccc_share": "CCC share needed to match fixed fee",
    "required_share_exceeds_pool": "Trials where required CCC share exceeds post-practitioner pool",
    "post_practitioner_shortfall": "Shortfall after practitioner share vs. fixed fee",
    "ccc_share_receipts_per_patient": "CCC share receipts per admitted patient-month",
    "fixed_fee_receipts_per_patient": "Fixed-fee receipts per admitted patient-month",
    "ccc_share_receipts_per_paid_hour": "CCC share receipts per paid PCA hour",
    "fixed_fee_receipts_per_paid_hour": "Fixed-fee receipts per paid PCA hour",
}


def _number(value: Decimal, *, percent: bool = False) -> str:
    return f"{value:.1%}" if percent else f"{value:,.3f}"


def _metric_table(
    summaries: dict[str, SimulationMetricSummary],
    labels: dict[str, str],
    *,
    money_fields: set[str] | None = None,
    percent_fields: set[str] | None = None,
) -> list[dict[str, str | int]]:
    rows = []
    for name, label in labels.items():
        summary = summaries.get(name)
        if summary is None:
            rows.append({
                "Measure": label,
                "Mean": "Unavailable",
                "Median": "Unavailable",
                "P10 (simulation percentile)": "Unavailable",
                "P90 (simulation percentile)": "Unavailable",
                "Minimum": "Unavailable",
                "Maximum": "Unavailable",
                "Trials": 0,
            })
            continue
        if money_fields and name in money_fields:
            fmt = lambda value: f"${value:,.2f}"
        elif percent_fields and name in percent_fields:
            fmt = lambda value: f"{value:.1%}"
        else:
            fmt = lambda value: _number(value)
        rows.append({
            "Measure": label,
            "Mean": fmt(summary.mean),
            "Median": fmt(summary.median),
            "P10 (simulation percentile)": fmt(summary.p10),
            "P90 (simulation percentile)": fmt(summary.p90),
            "Minimum": fmt(summary.minimum),
            "Maximum": fmt(summary.maximum),
            "Trials": summary.sample_count,
        })
    return rows


def render_results_section(view_model: PcaAnalysisViewModel | None) -> None:
    st.header("Results")
    if view_model is None:
        st.info("Enter assumptions and select **Run Model** to simulate one PCA-month.")
        return
    result = view_model.response

    st.subheader("One PCA’s modeled-month time budget")
    time_cols = st.columns(4)
    time_cols[0].metric("Paid hours", f"{result.paid_hours:,.2f}")
    time_cols[1].metric("Paid minutes", f"{result.paid_minutes:,.3f}")
    time_cols[2].metric("Productive minutes", f"{result.productive_minutes:,.3f}")
    time_cols[3].metric("Available patient-session minutes", f"{result.available_patient_minutes:,.3f}")
    st.caption(
        f"Coordination uses {result.coordination_minutes:,.3f} paid minutes. "
        f"Seed {result.random_seed}; summaries are for this one modeled month."
    )
    st.write(
        f"Simulation status: **{result.simulation_status}**. "
        f"Valid trials: **{result.valid_trial_count} / {result.requested_trial_count}**; "
        f"incomplete safety-limited trials: **{result.incomplete_trial_count}**."
    )
    if result.zero_workload_assumption and result.available_patient_minutes > 0:
        st.warning("Capacity is not estimable because the entered distributions necessarily produce zero monthly workload.")
    if result.valid_trial_count == 0:
        st.info("No valid trial summaries are available for this request.")
        return

    st.subheader("Capacity and delivered workload")
    st.caption("Each admitted patient-month is complete. Simulation stops at the first candidate that does not fit; it does not redraw for a smaller workload. Used minutes never exceed the available time budget.")
    st.dataframe(_metric_table(dict(result.summaries), COUNT_METRICS), hide_index=True, width="stretch")
    st.dataframe(
        _metric_table(
            dict(result.summaries), TIME_METRICS,
            percent_fields={"utilization"},
        ),
        hide_index=True,
        width="stretch",
    )

    st.subheader("Patient-level RTM management activity")
    st.caption("Monthly minutes are aggregated per admitted patient before code selection. Displayed amounts are management-only and are not total RTM collections. Eligibility and collection factors are expected-value multipliers.")
    code_rows = []
    for code, summary in result.code_unit_summaries.items():
        amount = result.code_reference_summaries.get(code)
        code_rows.append({
            "Code": code,
            "Mean units per PCA-month": _number(summary.mean),
            "P10 units": _number(summary.p10),
            "P90 units": _number(summary.p90),
            "Mean reference amount": "Unavailable" if amount is None else f"${amount.mean:,.2f}",
            "P10 reference amount": "Unavailable" if amount is None else f"${amount.p10:,.2f}",
            "P90 reference amount": "Unavailable" if amount is None else f"${amount.p90:,.2f}",
        })
    if code_rows:
        st.dataframe(code_rows, hide_index=True, width="stretch")
    st.dataframe(
        _metric_table(
            dict(result.summaries), REIMBURSEMENT_METRICS,
            money_fields=set(REIMBURSEMENT_METRICS),
        ),
        hide_index=True,
        width="stretch",
    )

    st.subheader("Collection allocation and CCC fee comparison")
    st.write({
        "Practitioner share": f"{result.practitioner_collection_share:.1%}",
        "CCC share": f"{result.ccc_collection_share:.1%}",
        "Alerta share (remainder)": f"{result.alerta_collection_share:.1%}",
        "Share total": f"{result.practitioner_collection_share + result.ccc_collection_share + result.alerta_collection_share:.1%}",
        "CCC fee benchmark": f"${result.bundled_fee_per_patient_month:,.2f} per admitted active patient-month",
    })
    st.caption("Percentage allocation and fixed fee are alternatives, not additive receipts. No profit or cost-coverage claim is made.")
    st.dataframe(
        _metric_table(
            dict(result.summaries),
            FEE_METRICS,
            money_fields={
                "fixed_fee_receipts", "ccc_receipts_difference",
                "post_practitioner_shortfall", "ccc_share_receipts_per_patient",
                "fixed_fee_receipts_per_patient", "ccc_share_receipts_per_paid_hour",
                "fixed_fee_receipts_per_paid_hour",
            },
            percent_fields={"required_ccc_share", "required_share_exceeds_pool"},
        ),
        hide_index=True,
        width="stretch",
    )

    if result.selected_trial_number is not None:
        with st.expander(f"Patient detail: reproducible trial {result.selected_trial_number}"):
            st.caption("The selected trial is the first valid trial in the seeded sequence. Detail is bounded to 500 patients and 5,000 session-duration values.")
            detail_rows = []
            for patient in result.selected_trial_patients:
                detail_rows.append({
                    "PCA": "PCA-1",
                    "Patient ID": patient.patient_id,
                    "Sessions": patient.session_count,
                    "Session durations (minutes)": ", ".join(f"{value:.3f}" for value in patient.session_minutes),
                    "Total monthly minutes": f"{patient.total_session_minutes:.3f}",
                    "Qualifying management minutes": patient.qualifying_management_minutes,
                    "Codes / units": ", ".join(f"{code}: {units:g}" for code, units in patient.code_units.items() if units),
                    "Reference reimbursement": f"${patient.reference_reimbursement:,.2f}",
                    "Expected management collections": f"${patient.expected_management_collections:,.2f}",
                })
            if detail_rows:
                st.dataframe(detail_rows, hide_index=True, width="stretch")
            if result.selected_trial_detail_truncated:
                st.warning("Detail rows or stored session durations were truncated to keep output bounded.")

    st.subheader("Assumptions and limitations")
    st.write(
        "Each trial is one PCA during one modeled month. Candidate patients arrive in generated order; this sequential admission method is not an optimal scheduling algorithm. "
        "Unused time is the residual after the first nonfitting complete patient-month and is not guaranteed to be small. "
        "Practitioner clinical-staff coordination consumes PCA capacity and remains separate practice labor. "
        "Simulation capacity does not establish that PCA work is professionally authorized, clinically appropriate, documented, covered, or eligible for reimbursement."
    )
