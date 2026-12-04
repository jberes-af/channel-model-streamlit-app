# src/gui/streamlit/screens/ccc_model/render_channel_baseline.py

from decimal import Decimal

import pandas as pd
import streamlit as st

from src.application.use_cases.sales_channel.calculate_channel_base_ccm_rpm_use_case import (
    CptPrice,
    ChannelBaselineRequest,
    MinuteBand,
    WeightedMonths,
    validate_channel_baseline_request,
)
from src.gui.streamlit.screens.session_state_keys import (
    CHANNEL_BASELINE_LAST_REQUEST_KEY
)
from src.interface_adapters.presenters.channel_baseline_presenter import (
    ChannelBaselineViewModel,
)
from src.infrastructure.config.app_config import (
    CHANNEL_CPT_PRICE_SOURCE,
    load_app_config
)
from src.interface_adapters.controllers.channel_baseline_input_mapper import (
    allocate_customer_counts,
    minute_weight_fractions,
    percentage_remainder,
    percentage_to_fraction,
)
from src.gui.streamlit.state.session_view_model_holder import (
    SessionViewModelHolder
)


def _decimal(value) -> Decimal:
    return Decimal(str(value))


def _set_readonly_value(key: str, value: str, label: str) -> None:
    # Set before constructing the disabled widget so its displayed value follows
    # the current draft, while the value returned by the widget is never used.
    st.session_state[key] = value
    st.text_input(label, key=key, disabled=True)


def _percent_input(label: str, default: Decimal, key: str, help_text: str | None = None) -> Decimal:
    return _decimal(st.number_input(
        label,
        min_value=0.0,
        max_value=100.0,
        value=float(default),
        step=0.01,
        format="%.2f",
        key=key,
        help=help_text,
    ))


def _render_weight_group(title: str, bands: tuple[tuple[int, int], ...], defaults: tuple[Decimal, ...],
                         key_prefix: str) -> tuple[tuple[Decimal, ...] | None, str | None]:
    st.markdown(f"**{title}**")
    if not bands:
        st.error(f"{title}: at least one minute band is required.")
        return None, "At least one minute band is required"
    columns = st.columns(max(1, len(bands)))
    entered: list[Decimal] = []
    for index, (low, high) in enumerate(bands[:-1]):
        entered.append(_percent_input(
            f"{low}–{high} min (%)",
            defaults[index] * 100,
            f"{key_prefix}_v2_band_{index}",
        ))
    try:
        final_weight = percentage_remainder(tuple(entered), label=f"{title} editable weights")
        fractions = minute_weight_fractions(tuple(entered))
        final_text = f"{final_weight:.2f}%"
        error = None
    except ValueError as exc:
        fractions = None
        final_text = "Fix editable weights"
        error = str(exc)
    final_low, final_high = bands[-1]
    with columns[-1]:
        _set_readonly_value(
            f"{key_prefix}_v2_final_band_display",
            final_text,
            f"{final_low}–{final_high} min (%) · calculated",
        )
    return fractions, error


def _render_results(vm) -> None:
    response = vm.response
    st.subheader("Annual management-services baseline")
    st.dataframe(pd.DataFrame([
        {"Population measure": "Unique revenue-generating customers (initial annual cohort)", "CCM": "—", "RPM": "—",
         "Total": response.patient_count},
        {"Population measure": "Service enrollments", "CCM": response.ccm_enrollments, "RPM": response.rpm_enrollments,
         "Total": "Overlap through Both"},
        {"Population measure": "Expected active patient-months", "CCM": response.ccm_active_patient_months,
         "RPM": response.rpm_active_patient_months, "Total": "Service months; not unique customers"},
        {"Population measure": "Expected management minutes", "CCM": response.ccm_management_minutes,
         "RPM": response.rpm_management_minutes,
         "Total": response.ccm_management_minutes + response.rpm_management_minutes},
    ]).astype(str), hide_index=True, width="stretch")
    st.dataframe(pd.DataFrame([
        {"Revenue measure": "Modeled allowed revenue", "CCM": f"${response.ccm_revenue:,.2f}",
         "RPM": f"${response.rpm_revenue:,.2f}", "Total": f"${response.total_management_revenue:,.2f}"},
        {"Revenue measure": "Realized revenue share", "CCM": _pct(response.realized_ccm_revenue_share),
         "RPM": _pct(response.realized_rpm_revenue_share),
         "Total": "100%" if response.total_management_revenue else "—"},
        {"Revenue measure": "Observed target share", "CCM": _pct(response.target_ccm_revenue_share),
         "RPM": _pct(response.target_rpm_revenue_share), "Total": "100%"},
        {"Revenue measure": f"Revenue per unique customer-year (denominator: {response.patient_count} customers)",
         "CCM": "—", "RPM": "—", "Total": _money(vm.per_unique_patient_year)},
        {
            "Revenue measure": f"Revenue per active service-month (denominator: {response.ccm_active_patient_months + response.rpm_active_patient_months} CCM + RPM service-months)",
            "CCM": "—", "RPM": "—", "Total": _money(vm.per_active_service_month)},
    ]).astype(str), hide_index=True, width="stretch")
    st.markdown("**Annual code table**")
    st.dataframe(pd.DataFrame([
        {"Code": row.code, "Description": row.description, "Expected units": f"{row.expected_units:,.3f}",
         "Price / unit": f"${row.unit_price:,.2f}", "Expected revenue": f"${row.revenue:,.2f}"}
        for row in response.codes
    ]), hide_index=True, width="stretch")
    st.markdown("**Financial bridge**")
    st.dataframe(pd.DataFrame([
        {"Measure": "Modeled allowed revenue", "Annual amount": f"${response.modeled_allowed_revenue:,.2f}"},
        {"Measure": "Expected collections (editable collection rate)",
         "Annual amount": f"${response.expected_collections:,.2f}"},
        {"Measure": "Direct management staff cost", "Annual amount": f"${response.direct_staff_cost:,.2f}"},
        {"Measure": "Contribution after direct staff cost",
         "Annual amount": f"${response.contribution_after_direct_staff_cost:,.2f}"},
    ]).astype(str), hide_index=True, width="stretch")


def _pct(value):
    return "—" if value is None else f"{value:.1%}"


def _money(value):
    return "—" if value is None else f"${value:,.2f}"


def _limitations():
    with st.expander("Assumptions, sources, and exclusions", expanded=False):
        st.markdown("""
        - **Provisional cohort migration:** the historical 500/100/200/200 scenario becomes 62.50% CCM-only, 12.50% RPM-only, and 25.00% Both by dividing participating cohorts by 800. The 1,000-customer setting is unchanged and now represents enrolled customers; Neither is outside phase 1.
        - **Cohort allocation:** displayed proportions are rounded to whole customers using largest remainder. Ties go in fixed order: CCM-only, RPM-only, Both. Every customer is assigned to exactly one cohort.
        - **Observed mix:** 70% CCM / 30% RPM are observed target revenue shares only. RPM is calculated as the remainder from the editable CCM target. Results report modeled mix without calibration or patient allocation from revenue targets.
        - **Time:** CCM/RPM minute weights are independent; each active service month uses one uniform integer minute draw inside the inclusive band. The final minute-band weight is calculated from the preceding weights. RPM communication probability remains separate. No contact count multiplies management minutes.
        - **Other provisional inputs:** 85% RPM interaction probability, 100% expected collections, and $0/hour direct staff costs. Zero costs omit labor from contribution. Prices are editable source-labeled national non-facility 2026 references; locality, QP status, payer contracts, eligibility, sequestration, and actual allowed amounts vary.
        - **Population:** customer count is the initial annual cohort; no growth or churn engine. Active-month weights summarize expected annual activity; month-level timing is not modeled.
        - **Rules (effective CY 2026; checked 2026-12-02):** CCM 99490 first 20 minutes; 99439 full additional 20-minute increments capped at two units. RPM 99470 covers 10–19 minutes; 99457 starts at 20 minutes; 99458 full additional 20-minute increments capped at three units. RPM requires qualifying interactive communication; CCM does not inherit that requirement. Sources: [CMS CY 2026 PFS final rule](https://www.govinfo.gov/content/pkg/FR-2025-11-05/pdf/2025-19787.pdf) and [CMS 2026 practitioner MUE file archive](https://www.cms.gov/medicare/coding-billing/national-correct-coding-initiative-ncci-edits/medicare-ncci-medically-unlikely-edit-mue-archive).
        - **Excluded:** complex/practitioner-only CCM, RPM device/setup fees, RTM, Alerta, hardware, tenant, ownership and partnership pricing. Company-wide observed mix may include omitted services. Operating, billing, platform, acquisition, overhead, taxes, denials, practitioner allocation and other costs are not estimated. No practitioner/CCC split or billing fee is presumed. Money rounds half-up to cents at code revenue and collection/cost totals; expected units remain fractional.
        """)


def render_channel_baseline(
        controller,
        view_model_holder: SessionViewModelHolder[ChannelBaselineViewModel],
) -> None:
    render_channel_baseline2(controller, view_model_holder)


def render_channel_baseline2(
        controller,
        view_model_holder: SessionViewModelHolder[ChannelBaselineViewModel],
) -> None:
    config = load_app_config()
    st.title("CCC Business Model")
    st.caption("CY 2026 CCM/RPM management-services scenario before RTM")
    st.warning(
        "This is a partial management-services baseline, not total company sales, profit, or EBITDA. Missing revenues and costs are listed below.")

    st.subheader("Population and revenue-mix targets")
    patient_count = int(st.number_input(
        "Unique revenue-generating customers in initial annual cohort",
        min_value=0,
        value=config.channel_patient_count,
        step=1,
        key="cb_v2_patient_count",
        help="Customers enrolled in at least one modeled service; enrollment does not guarantee a paid claim every month.",
    ))
    cohort_help = (
        "CCM-only + RPM-only + Both proportions sum to 100%. Both is calculated. "
        "Service enrollment overlaps through Both. Observed revenue mix does not determine patient allocation."
    )
    st.caption(cohort_help)
    cohort_columns = st.columns(3)
    with cohort_columns[0]:
        ccm_only_pct = _percent_input(
            "CCM only (%)", config.channel_provisional_cohort_shares[0] * 100,
            "cb_v2_ccm_only_percent", cohort_help,
        )
    with cohort_columns[1]:
        rpm_only_pct = _percent_input(
            "RPM only (%)", config.channel_provisional_cohort_shares[1] * 100,
            "cb_v2_rpm_only_percent", cohort_help,
        )
    both_pct: Decimal | None
    cohort_error: str | None = None
    try:
        both_pct = percentage_remainder((ccm_only_pct, rpm_only_pct), label="Cohort percentages")
    except ValueError as exc:
        both_pct = None
        cohort_error = str(exc)
    with cohort_columns[2]:
        _set_readonly_value(
            "cb_v2_both_percent_display",
            f"{both_pct:.2f}%" if both_pct is not None else "Fix cohort percentages",
            "Both CCM and RPM (%) · calculated",
        )

    mix_columns = st.columns(2)
    with mix_columns[0]:
        ccm_target_pct = _percent_input(
            "Observed CCM revenue share target (%)",
            config.channel_current_sales_pct_ccm * 100,
            "cb_v2_ccm_target_percent",
        )
    rpm_target_pct: Decimal | None
    target_error: str | None = None
    try:
        rpm_target_pct = percentage_remainder((ccm_target_pct,), label="Observed CCM revenue share target")
    except ValueError as exc:
        rpm_target_pct = None
        target_error = str(exc)
    with mix_columns[1]:
        _set_readonly_value(
            "cb_v2_rpm_target_display",
            f"{rpm_target_pct:.2f}%" if rpm_target_pct is not None else "Fix CCM target",
            "Observed RPM revenue share target (%) · calculated",
        )

    st.subheader("Monthly management-time distributions")
    st.caption(
        "Each active service month draws one integer minute value uniformly within its selected inclusive band. CCM and RPM weights are independent. Contact frequency is not multiplied into CPT time.")
    st.caption(
        "For customers enrolled in both cohorts, CCM and RPM minute inputs must describe distinct work; the same minutes cannot count toward both services.")
    weight_columns = st.columns(2)
    with weight_columns[0]:
        ccm_weight_fractions, ccm_weight_error = _render_weight_group(
            "CCM minute-band weights",
            config.channel_minute_bands,
            config.channel_ccm_minute_weights,
            "cb_v2_ccm",
        )
    with weight_columns[1]:
        rpm_weight_fractions, rpm_weight_error = _render_weight_group(
            "RPM minute-band weights",
            config.channel_minute_bands,
            config.channel_rpm_minute_weights,
            "cb_v2_rpm",
        )

    st.subheader("Other assumptions and source-labeled prices")
    st.caption(CHANNEL_CPT_PRICE_SOURCE)
    active_columns = st.columns(max(1, len(config.channel_active_month_counts)))
    active_month_weights = tuple(
        _decimal(active_columns[index].number_input(
            f"Active months: {months} (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(config.channel_active_month_weights[index] * 100),
            step=0.01,
            format="%.2f",
            key=f"cb_v2_active_weight_{index}",
        )) / Decimal("100")
        for index, months in enumerate(config.channel_active_month_counts)
    )
    assumption_columns = st.columns(4)
    with assumption_columns[0]:
        interaction_pct = _percent_input(
            "RPM months with qualifying interactive communication (%)",
            config.channel_rpm_interaction_probability * 100,
            "cb_v2_interaction_percent",
        )
    with assumption_columns[1]:
        collection_pct = _percent_input(
            "Expected collection rate (%)", config.channel_collection_rate * 100,
            "cb_v2_collection_percent",
        )
    code_labels = ("99490", "99439", "99470", "99457", "99458")
    price_columns = st.columns(5)
    prices = {
        code: CptPrice(
            _decimal(price_columns[index].number_input(
                f"{code} price ($)", min_value=0.0,
                value=float(config.channel_cpt_prices[code]), step=0.01,
                key=f"cb_v2_price_{code}",
            )),
            CHANNEL_CPT_PRICE_SOURCE,
        )
        for index, code in enumerate(code_labels)
    }
    with assumption_columns[2]:
        ccm_staff_cost = _decimal(st.number_input(
            "CCM direct staff cost ($/hour)", min_value=0.0,
            value=float(config.channel_ccm_staff_cost_per_hour), step=1.0,
            key="cb_v2_ccm_cost",
        ))
    with assumption_columns[3]:
        rpm_staff_cost = _decimal(st.number_input(
            "RPM direct staff cost ($/hour)", min_value=0.0,
            value=float(config.channel_rpm_staff_cost_per_hour), step=1.0,
            key="cb_v2_rpm_cost",
        ))

    request: ChannelBaselineRequest | None = None
    input_errors: list[str] = []
    if cohort_error is None and both_pct is not None:
        cohort_counts = allocate_customer_counts(
            patient_count,
            ccm_only_pct,
            rpm_only_pct,
            both_pct,
        )
    else:
        cohort_counts = None
    if cohort_error:
        input_errors.append(f"Cohort percentages: {cohort_error}")
    if target_error:
        input_errors.append(f"Observed revenue mix: {target_error}")
    if ccm_weight_error:
        input_errors.append(f"CCM minute-band weights: {ccm_weight_error}")
    if rpm_weight_error:
        input_errors.append(f"RPM minute-band weights: {rpm_weight_error}")
    if cohort_counts is not None and rpm_target_pct is not None and ccm_weight_fractions is not None and rpm_weight_fractions is not None:
        request = ChannelBaselineRequest(
            patient_count=patient_count,
            ccm_only=cohort_counts[0],
            rpm_only=cohort_counts[1],
            both=cohort_counts[2],
            target_ccm_revenue_share=percentage_to_fraction(ccm_target_pct, label="Observed CCM target"),
            target_rpm_revenue_share=percentage_to_fraction(rpm_target_pct, label="Observed RPM target"),
            ccm_bands=tuple(
                MinuteBand(low, high, weight)
                for (low, high), weight in zip(config.channel_minute_bands, ccm_weight_fractions)
            ),
            rpm_bands=tuple(
                MinuteBand(low, high, weight)
                for (low, high), weight in zip(config.channel_minute_bands, rpm_weight_fractions)
            ),
            active_months=tuple(
                WeightedMonths(months, weight)
                for months, weight in zip(config.channel_active_month_counts, active_month_weights)
            ),
            rpm_interaction_probability=percentage_to_fraction(interaction_pct, label="RPM interaction probability"),
            prices=prices,
            collection_rate=percentage_to_fraction(collection_pct, label="Collection rate"),
            ccm_staff_cost_per_hour=ccm_staff_cost,
            rpm_staff_cost_per_hour=rpm_staff_cost,
            year=config.channel_year,
        )
        try:
            validate_channel_baseline_request(request)
        except (ValueError, ArithmeticError) as exc:
            input_errors.append(str(exc))
    elif not input_errors:
        input_errors.append("Complete all percentage inputs before calculating.")

    if request is not None and input_errors:
        request = None
    for error in dict.fromkeys(input_errors):
        st.error(error)

    if cohort_counts is not None:
        st.caption(
            "Draft cohort preview (configured proportions rounded to whole customers): "
            f"CCM-only {cohort_counts[0]:,}; RPM-only {cohort_counts[1]:,}; "
            f"Both {cohort_counts[2]:,}. CCM enrollment = CCM-only + Both; "
            "RPM enrollment = RPM-only + Both."
        )
    else:
        st.caption("Draft cohort preview is unavailable until the cohort percentages are valid.")

    last_request = st.session_state.get(CHANNEL_BASELINE_LAST_REQUEST_KEY)
    is_stale = request is None or (last_request is not None and request != last_request)
    if request is not None and last_request is None and view_model_holder.get() is not None:
        is_stale = True
    calculate_clicked = st.button(
        "Calculate baseline",
        type="primary",
        disabled=request is None,
        key="cb_v2_calculate",
    )
    if calculate_clicked and request is not None:
        try:
            controller.calculate(request)
            st.session_state[CHANNEL_BASELINE_LAST_REQUEST_KEY] = request
            is_stale = False
        except (ValueError, ArithmeticError) as exc:
            is_stale = True
            st.error(f"Could not calculate this draft: {exc}")

    vm = view_model_holder.get()
    if vm is None:
        st.info("Review the assumptions above and calculate the baseline.")
        _limitations()
        return
    if is_stale:
        st.warning(
            "Showing the last successful result. Draft inputs have changed or failed validation; these results do not represent the current draft.")
    _render_results(vm)
    _limitations()
