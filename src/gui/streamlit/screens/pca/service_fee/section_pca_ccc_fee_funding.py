# src/gui/streamlit/screens/pca/section_pca_ccc_fee_funding.py

import streamlit as st

from src.infrastructure.visualization.plotly.ccc_fee_funding_renderer import (
    PlotlyCccFeeFundingRenderer,
)
from src.interface_adapters.view_models.pca_ccc_fee_funding_view_model import (
    PcaCccFeeFundingViewModel,
)


def _money(value) -> str:
    return f"${value:,.2f}"


def _percent(value) -> str:
    return f"{value:.1%}"


def _render_required_allocation(result) -> None:
    positive_trials = result.positive_patient_trial_count
    summary = result.required_allocation_summary

    if positive_trials == 0:
        st.metric("Median required CCC allocation", "Unavailable")
        return
    if summary is None:
        st.metric("Median required CCC allocation", "Unavailable")
        return
    st.metric(
        "Median required CCC allocation",
        "Unbounded" if summary.median is None else _percent(summary.median),
        help="Calculated per trial as fee × admitted patients ÷ post-practitioner pool.",
    )
    def allocation_label(value):
        return "Unbounded" if value is None else _percent(value)

    percentile_text = (
        "Trial-level required allocation P10–P90: "
        f"{allocation_label(summary.p10)}–{allocation_label(summary.p90)} "
        f"({summary.finite_trial_count + summary.unbounded_trial_count} trials: "
        f"{summary.finite_trial_count} finite, "
        f"{summary.unbounded_trial_count} unbounded)."
    )
    if summary.unbounded_trial_count:
        percentile_text += (
            f" Unbounded in {summary.unbounded_trial_count} trials; selected "
            "percentiles include those trials as unbounded values."
        )
    st.caption(percentile_text + " Values above 100% exceed the available pool.")


def render_ccc_fee_funding_analysis(
    view_model: PcaCccFeeFundingViewModel,
) -> None:
    result = view_model.analysis
    with st.expander(
        "CCC fee funding analysis",
        expanded=False,
        key="pca_ccc_fee_funding_analysis_expander",
    ):
        basis_columns = st.columns(3)
        basis_columns[0].metric(
            "Configured CCC fee benchmark",
            f"{_money(result.fee_per_patient_month)} / patient-month",
        )
        basis_columns[1].metric(
            "Valid positive-patient trials",
            result.positive_patient_trial_count,
            help="Funding denominator includes every valid trial with one or more admitted patients, including zero-pool trials.",
        )
        basis_columns[2].metric(
            "Fundable at 100% of remaining pool",
            (
                _percent(result.fundable_trial_percentage)
                if result.fundable_trial_percentage is not None
                else "Unavailable"
            ),
            help=(
                f"{result.fundable_trial_count} of "
                f"{result.positive_patient_trial_count} positive-patient trials."
            ),
        )
        st.caption(
            "Fee basis: admitted patients in each trial (used by the existing "
            "fixed-fee calculation; a separate contractual active-patient "
            "definition is not modeled). Available-pool percentage uses "
            "management collections remaining after practitioner receipts."
        )

        if result.zero_patient_trial_count:
            st.caption(
                f"Excluded from per-patient metrics: "
                f"{result.zero_patient_trial_count} valid trials with zero admitted patients."
            )
        if result.incomplete_trial_count:
            st.caption(
                f"Excluded incomplete trials: {result.incomplete_trial_count}."
            )

        summary_columns = st.columns(2)
        available_summary = result.available_pool_per_patient_summary
        summary_columns[0].metric(
            "Median post-practitioner pool per active patient",
            _money(available_summary.median)
            if available_summary is not None
            else "Unavailable",
        )
        with summary_columns[1]:
            _render_required_allocation(result)

        if result.positive_patient_trial_count == 0:
            st.info(
                "No usable positive-patient valid trials are available for this analysis."
            )
        else:
            figure = PlotlyCccFeeFundingRenderer().render(view_model.chart)
            st.plotly_chart(
                figure,
                width="stretch",
                key="pca_ccc_fee_funding_analysis_chart",
                config={"displayModeBar": False},
            )
            st.caption(
                "The shaded band shows P10–P90 simulation percentiles, not a "
                "confidence interval. The median line intersection with the "
                "fee is distinct from the median of trial-level required allocations."
            )

        st.caption(
            "At 100%, CCC receives all management collections remaining after "
            "the practitioner share, leaving Alerta zero from that pool. A fee "
            "requiring more than 100% exceeds the available pool under these "
            "modeled assumptions. This is a receipts comparison; it does not "
            "include costs or establish profitability."
        )
