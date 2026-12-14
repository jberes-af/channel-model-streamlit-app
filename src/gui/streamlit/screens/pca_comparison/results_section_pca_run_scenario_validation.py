# src/gui/streamlit/screens/pca_model/pca_comparison/results_section_pca_run_scenario_validation.py

from decimal import Decimal

import streamlit as st

from src.gui.streamlit.screens.pca_shared.pca_state_keys import (
    PCA_COMPARE_VALIDATION_CHECK_EXPANDER_KEY
)
from src.gui.streamlit.screens.pca_shared.utils_pca_format import (
    format_expander_pca_comparison_validation,
    format_metric_card_pink_compare_validation_net_af,
    format_metric_card_pink_compare_validation_fee_v_receipts,
    format_metric_card_green_compare_validation_fee_v_receipts,
)
from src.interface_adapters.view_models.pca_run_scenario_validation_view_model import (
    PcaRunScenarioValidationViewModel,
)


def _money(value: Decimal | None) -> str:
    return "Not available" if value is None else f"${value:,.2f}"


def _render_run_match(view_model: PcaRunScenarioValidationViewModel) -> None:
    st.markdown(f"**Match Status:** {view_model.match_status}")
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
                "fixed-fee pca_comparison."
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
            "All collection-driving effective assumptions match. The pca_comparison "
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


def _render_sweep_fee_vs_median_receipts(
        signed_fee_minus_receipts: Decimal | None,
) -> None:
    """Render fee minus median receipts; positive is a shortfall."""
    if signed_fee_minus_receipts is None:
        st.metric(
            label="Fee pca_comparison unavailable",
            value="Not available",
            border=True,
            help="A saved sweep median or submitted fee is unavailable.",
        )
        return

    if signed_fee_minus_receipts > 0:
        label = "Shortfall: Fee v Receipts"
        value = f"Shortfall ${signed_fee_minus_receipts:,.2f}"
        format_metric_card_pink_compare_validation_fee_v_receipts()
        container_key = "pca_model-pink-metrics-compare-validation-fee-v-receipts"
    elif signed_fee_minus_receipts < 0:
        label = "Surplus: Receipts v Fee"
        value = f"Surplus ${-signed_fee_minus_receipts:,.2f}"
        format_metric_card_green_compare_validation_fee_v_receipts()
        container_key = "pca_model-green-metrics-compare-validation-fee-v-receipts"
    else:
        label = "Fee equals median receipts"
        value = "$0.00"
        format_metric_card_green_compare_validation_fee_v_receipts()
        container_key = "pca_model-green-metrics-compare-validation-fee-v-receipts"

    with st.container(key=container_key):
        st.metric(
            label=label,
            value=value,
            border=True,
            help=(
                "The signed difference is submitted sweep fee minus median CCC "
                "percentage receipts: positive is a shortfall, negative is a "
                "surplus, and zero is an exact match."
            ),
        )


def _render_fixed_fee(view_model: PcaRunScenarioValidationViewModel) -> None:
    st.markdown("##### Scenario percentage receipts vs. sweep fixed fee")

    # -- SCENARIO INFO

    scenario_cards = st.columns(4, gap="small")
    scenario_cards[0].metric(
        "Matched Scenario",
        _money(view_model.sweep_median_ccc_receipts),
        border=True,
        help="Matched scenario median CCC percentage receipts / patient-month",

    )
    scenario_cards[1].metric(
        "PCA Service Fee per Active Patient",
        _money(view_model.sweep_fixed_fee),
        border=True,
        help="Sweep submitted fixed fee per patient-month",

    )
    with scenario_cards[2]:
        _render_sweep_fee_vs_median_receipts(
            view_model.sweep_fee_shortfall_or_surplus
        )

    st.markdown("##### PCA run post-practitioner pool vs. PCA fixed fee")

    # -- POOL

    pool_cards = st.columns(4, gap="small")
    pool_cards[0].metric(
        "Net from RTM Management Time",
        _money(view_model.pca_management_post_practitioner_pool),
        border=True,
        help="Mean  amount from  time activity management "
             "minutes pool per patient-month",

    )
    pool_cards[1].metric(
        "Net from RTM Device Monitoring",
        _money(view_model.pca_device_post_practitioner_pool),
        border=True,
        help="Mean amount from  device device monitoring per patient-month",

    )
    pool_cards[2].metric(
        "Net Post-practitioner",
        _money(view_model.pca_combined_post_practitioner_pool),
        border=True,
        help="Mean combined post-practitioner pool / patient-month",
    )
    pool_cards[3].metric(
        "PCA Fee per Active Patient",
        _money(view_model.pca_fixed_fee),
        border=True,
        help="PCA fixed service fee per patient-month",

    )

    # -- FEE BALANCE

    fee_balance = view_model.pca_pool_remaining_after_fee
    bal = st.columns(4, gap="small")

    with bal[0]:
        format_metric_card_pink_compare_validation_net_af()
        with st.container(
                key="pca_model-pink-metrics-compare-validation-net-af"
        ):
            st.metric(
                "Net Available to Alerta Family",
                _money(fee_balance),
                border=True,
                help=(
                    "Mean pool balance after fixed fee, available to Alerta Family before its costs."
                    " Mean combined post-practitioner pool per admitted patient-month less the "
                    "PCA run's submitted fee. A negative value is a shortfall before Alerta costs."
                ),
            )

    # -- WAGE

    wage_cards = st.columns(4, gap="small")
    wage_cards[0].metric(
        "PCA Wage per Patient-Month",
        _money(view_model.pca_wage_cost_per_patient),
        border=True,
        help="Mean PCA wage cost / patient-month",

    )
    wage_cards[1].metric(
        "CCC Net per Patient-Month",
        _money(view_model.pca_after_wages_per_patient),
        border=True,
        help=(
            "CCC net amount after PCA wages / patient-month. PCA fixed "
            "fee less mean PCA wage cost. This amount remains available to "
            "cover other CCC costs and profit."
        ),
    )
    st.caption(
        "The fixed fee is an alternative to CCC percentage receipts. The fee pca_comparison "
        "does not subtract CCC percentage receipts again. “CCC after PCA wages” is not "
        "profit; it must also cover other CCC costs."
    )


def render_pca_run_scenario_validation_section(
        view_model: PcaRunScenarioValidationViewModel,
) -> None:
    format_expander_pca_comparison_validation()
    with st.expander(
            "Validation Check: PCA Run vs. Matching Scenario",
            expanded=False,
            key=PCA_COMPARE_VALIDATION_CHECK_EXPANDER_KEY,
    ):
        _render_run_match(view_model)
        st.divider()
        _render_receipts(view_model)
        st.divider()
        _render_fixed_fee(view_model)
