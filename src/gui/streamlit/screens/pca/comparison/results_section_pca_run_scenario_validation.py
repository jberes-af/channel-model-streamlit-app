# src/gui/streamlit/screens/pca/comparison/results_section_pca_run_scenario_validation.py

from decimal import Decimal

import streamlit as st

from src.interface_adapters.view_models.pca_run_scenario_validation_view_model import (
    PcaRunScenarioValidationViewModel,
)

EXPANDER_KEY = "pca_run_vs_matching_scenario_validation_expander"


def _money(value: Decimal | None) -> str:
    return "Not available" if value is None else f"${value:,.2f}"


def _balance(value: Decimal | None) -> str:
    if value is None:
        return "Not available"
    if value > 0:
        return f"Shortfall {_money(value)}"
    if value < 0:
        return f"Surplus {_money(-value)}"
    return "Matches exactly ($0.00)"


def _render_run_match(view_model: PcaRunScenarioValidationViewModel) -> None:
    st.markdown(f"**Match status:** {view_model.match_status}")
    st.caption(view_model.match_detail)
    if view_model.trial_data_note:
        st.warning(view_model.trial_data_note)
    if view_model.matched_scenario_label:
        st.caption(f"Matched scenario: {view_model.matched_scenario_label}")

    pca_run = (
        f"PCA Analysis run {view_model.pca_run_id} · seed {view_model.pca_seed} · "
        f"{view_model.pca_trial_count} requested trials"
        if view_model.pca_run_saved else "PCA Analysis run: Not available"
    )
    sweep_run = (
        f"Published sweep · seed {view_model.sweep_seed} · "
        f"{view_model.sweep_trial_count} trials per scenario"
        if view_model.comparison_saved else "Published sweep: Not available"
    )
    first, second = st.columns(2, gap="small")
    first.caption(pca_run)
    second.caption(sweep_run)

    if view_model.pca_fixed_fee is not None and view_model.sweep_fixed_fee is not None:
        fee_difference = view_model.sweep_fixed_fee - view_model.pca_fixed_fee
        if fee_difference:
            st.caption(
                f"Submitted fixed fees differ: PCA Analysis {_money(view_model.pca_fixed_fee)}; "
                f"scenario sweep {_money(view_model.sweep_fixed_fee)}. Fee differences do "
                "not change percentage-receipt parity. Each fee is used only in its own "
                "fixed-fee comparison."
            )
        else:
            st.caption(
                f"Both submitted fixed fees are {_money(view_model.pca_fixed_fee)} per "
                "admitted patient-month."
            )

    if view_model.missing_match_settings:
        st.dataframe(
            [{"Published sweep match check": detail}
             for detail in view_model.missing_match_settings],
            hide_index=True,
            width="stretch",
        )
    elif view_model.assumption_differences:
        st.dataframe(
            [{
                "Effective assumption": item.field,
                "PCA Analysis": item.pca_analysis_value,
                "Matched scenario": item.scenario_value,
            } for item in view_model.assumption_differences],
            hide_index=True,
            width="stretch",
        )
    elif view_model.assumptions_match:
        st.caption(
            "All collection-driving effective assumptions match. The comparison "
            "uses effective row overrides, including the sweep's trial count and "
            "device assumptions."
        )


def _render_receipts(view_model: PcaRunScenarioValidationViewModel) -> None:
    status = view_model.receipt_status
    st.markdown(f"**Percentage receipts status: {status}**")
    st.caption(
        "All amounts are mean percentage-based CCC receipts per admitted "
        "patient-month. Each mean averages trial-level receipts divided by that "
        "trial's admitted patient count; zero-patient trials are excluded."
    )
    st.dataframe(
        [{
            "Metric": metric.metric,
            "PCA Analysis": _money(metric.pca_analysis),
            "Matched scenario": _money(metric.matched_scenario),
            "Difference (scenario − PCA)": _money(metric.difference),
        } for metric in view_model.receipt_metrics],
        hide_index=True,
        width="stretch",
    )


def _render_fixed_fee(view_model: PcaRunScenarioValidationViewModel) -> None:
    st.markdown("#### Scenario percentage receipts vs. sweep fixed fee")
    scenario_cards = st.columns(3, gap="small")
    scenario_cards[0].metric(
        "Matched scenario median CCC percentage receipts / patient-month",
        _money(view_model.sweep_median_ccc_receipts),
        border=True,
    )
    scenario_cards[1].metric(
        "Sweep submitted fixed fee / patient-month",
        _money(view_model.sweep_fixed_fee),
        border=True,
    )
    scenario_cards[2].metric(
        "Sweep fee vs. median receipts",
        _balance(view_model.sweep_fee_shortfall_or_surplus),
        border=True,
        help="Positive means the fixed fee exceeds median CCC percentage receipts.",
    )

    st.markdown("#### PCA run post-practitioner pool vs. PCA fixed fee")
    pool_cards = st.columns(4, gap="small")
    pool_cards[0].metric(
        "Mean management pool / patient-month",
        _money(view_model.pca_management_post_practitioner_pool),
        border=True,
    )
    pool_cards[1].metric(
        "Mean device pool / patient-month",
        _money(view_model.pca_device_post_practitioner_pool),
        border=True,
    )
    pool_cards[2].metric(
        "Mean combined post-practitioner pool / patient-month",
        _money(view_model.pca_combined_post_practitioner_pool),
        border=True,
    )
    pool_cards[3].metric(
        "PCA run submitted fixed fee / patient-month",
        _money(view_model.pca_fixed_fee),
        border=True,
    )
    fee_balance = view_model.pca_pool_remaining_after_fee
    st.metric(
        "Mean pool balance after fixed fee, available to Alerta before its costs",
        _money(fee_balance),
        border=True,
        help=(
            "Mean combined post-practitioner pool per admitted patient-month less the "
            "PCA run's submitted fee. A negative value is a shortfall before Alerta costs."
        ),
    )

    wage_cards = st.columns(2, gap="small")
    wage_cards[0].metric(
        "Mean PCA wage cost / patient-month",
        _money(view_model.pca_wage_cost_per_patient),
        border=True,
    )
    wage_cards[1].metric(
        "CCC after PCA wages / patient-month",
        _money(view_model.pca_after_wages_per_patient),
        border=True,
        help=(
            "PCA fixed fee less mean PCA wage cost. This amount remains available to "
            "cover other CCC costs and profit."
        ),
    )
    st.caption(
        "The fixed fee is an alternative to CCC percentage receipts. The fee comparison "
        "does not subtract CCC percentage receipts again. “CCC after PCA wages” is not "
        "profit; it must also cover other CCC costs."
    )


def render_pca_run_scenario_validation_section(
    view_model: PcaRunScenarioValidationViewModel,
) -> None:
    with st.expander(
        "Validation Check: PCA Run vs. Matching Scenario",
        expanded=False,
        key=EXPANDER_KEY,
    ):
        _render_run_match(view_model)
        st.divider()
        _render_receipts(view_model)
        st.divider()
        _render_fixed_fee(view_model)
