# src/gui/streamlit/screens/partnership_model_page.py
from decimal import Decimal
import pandas as pd
import streamlit as st

from src.application.partnership.partnership_model_dtos import (
    CccCostAssumptions, PartnershipCodePrice, PartnershipModelRequest, WeightedBand,
)
from src.gui.streamlit.screens.session_state_keys import PARTNERSHIP_MODEL_LAST_REQUEST_KEY
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.infrastructure.config.app_config import CPT_CODE_PRICES


class PartnershipModelPage:
    CODE_SOURCE = "CY 2026 Medicare PFS national non-facility non-QP reference, GPCI 1.0; editable scenario input."
    CODE_STATUS = "Reference only; payer, locality, QP status, coverage and contract rates vary; checked 2026-12-03."

    def __init__(self, controller, view_model_holder: SessionViewModelHolder):
        self.controller = controller
        self.view_model_holder = view_model_holder

    @staticmethod
    def _d(value):
        return Decimal(str(value))

    def _pct(self, label, default, key):
        return self._d(st.number_input(label, 0.0, 100.0, float(default), 0.25, key=key)) / Decimal(100)

    def _weights(self, label, bands, defaults, key):
        st.markdown(f"**{label}**")
        cols = st.columns(len(bands))
        weights = []
        for i, (lo, hi) in enumerate(bands[:-1]):
            with cols[i]:
                weights.append(self._pct(f"{lo}–{hi} (%)", defaults[i] * 100, f"{key}_{i}"))
        remainder = Decimal(1) - sum(weights, Decimal(0))
        with cols[-1]:
            skey = f"{key}_remainder"
            st.session_state[skey] = f"{remainder * 100:.2f}%" if remainder >= 0 else "Fix weights"
            st.text_input(f"{bands[-1][0]}–{bands[-1][1]} (%) · calculated", key=skey, disabled=True)
        return tuple(weights + [remainder])

    def render(self):
        st.title("Partnership Model")
        st.caption("AF–CCC RTM economic allocation scenario · CY 2026 reference rates · expected values")
        st.warning(
            "Economic allocation only. This does not assign billing, receivables, accounting revenue recognition, or cash timing.")
        st.subheader("Commercial assumptions and volume")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            practitioner = self._pct("Practitioner share of RTM collections (%)", 50, "pm_practitioner_pct")
        with c2:
            fee = self._d(
                st.number_input("CCC bundled fee ($/active patient-month)", min_value=0.0, value=50.0, step=1.0,
                                key="pm_fee"))
        with c3:
            collection = self._pct("Collection realization (%)", 100, "pm_collection_pct")
        with c4:
            horizon = int(st.number_input("Horizon (months)", 1, 60, 12, key="pm_horizon"))
        v1, v2, v3 = st.columns(3)
        with v1:
            initial = self._d(
                st.number_input("Initial active customers", min_value=0.0, value=1000.0, step=10.0, key="pm_initial"))
        with v2:
            activations = self._d(
                st.number_input("New activations per month", min_value=0.0, value=0.0, step=10.0, key="pm_activations"))
        with v3:
            retention = self._pct("Monthly customer retention (%)", 100, "pm_retention")
        already = st.checkbox("Initial customers already have deployed equipment", value=False, key="pm_deployed")

        st.subheader("RTM activity and 2026 reference prices")
        st.caption(self.CODE_SOURCE + " " + self.CODE_STATUS)
        m_bands = ((0, 9), (10, 19), (20, 39), (40, 59), (60, 79), (80, 99))
        m_weights = self._weights("Management minute distribution", m_bands,
                                  (Decimal(".05"), Decimal(".25"), Decimal(".50"), Decimal(".20"), Decimal(0),
                                   Decimal(0)), "pm_mw")
        d_bands = ((0, 1), (2, 15), (16, 30))
        d_weights = self._weights("Device days per modeled 30-day period", d_bands,
                                  (Decimal(".07"), Decimal(".43"), Decimal(".50")), "pm_dw")
        e1, e2, e3 = st.columns(3)
        with e1:
            mgmt_elig = self._pct("Management billable eligibility (%)", 100, "pm_mgmt_elig")
        with e2:
            interaction = self._pct("Qualifying live interaction probability (%)", 85, "pm_interaction")
        with e3:
            device_elig = self._pct("Device-data eligibility (%)", 100, "pm_device_elig")
        price_cols = st.columns(5)
        prices = {}
        for idx, code in enumerate(("98985", "98977", "98979", "98980", "98981")):
            with price_cols[idx]:
                amount = self._d(
                    st.number_input(f"{code} ($)", min_value=0.0, value=float(CPT_CODE_PRICES[code]), step=.01,
                                    key=f"pm_price_{code}"))
            prices[code] = PartnershipCodePrice(amount, self.CODE_SOURCE, self.CODE_STATUS)

        st.subheader("AF costs")
        st.caption(
            "Recurring components are per active patient-month. Enter only incremental costs; avoid overlap between support and maintenance.")
        cols = st.columns(5)
        labels = ("Cloud", "Connectivity", "Analytics", "Technical support", "Maintenance / replacement")
        keys = ("cloud", "connectivity", "analytics", "support", "maintenance")
        af = {}
        for i, (label, key) in enumerate(zip(labels, keys)):
            with cols[i]: af[key] = self._d(
                st.number_input(f"{label} ($/active month)", min_value=0.0, value=0.0, step=1.0, key=f"pm_af_{key}"))
        cols = st.columns(6)
        hlabels = (
            "Hardware", "Shipping", "Provisioning / setup", "Activation", "Installation", "Fixed monthly overhead")
        hkeys = ("hardware", "shipping", "provisioning", "activation", "installation", "fixed")
        h = {}
        for i, (label, key) in enumerate(zip(hlabels, hkeys)):
            with cols[i]: h[key] = self._d(
                st.number_input(f"{label} ($)", min_value=0.0, value=0.0, step=10.0, key=f"pm_h_{key}"))
        recovery_months = int(
            st.number_input("Hardware recovery period (months; 0 disables)", 0, 120, 12, key="pm_recovery"))

        with st.expander("Optional CCC internal costs", expanded=False):
            include_ccc = st.checkbox("Estimate CCC costs and contribution", key="pm_include_ccc")
            if include_ccc:
                ca, cb, cc, cd = st.columns(4)
                with ca:
                    hours = self._d(st.number_input("Service hours / active month", 0.0, 10.0, 0.0, key="pm_ccc_hours"))
                with cb:
                    hourly = self._d(st.number_input("Loaded hourly cost ($)", 0.0, 1000.0, 0.0, key="pm_ccc_hourly"))
                with cc:
                    other = self._d(
                        st.number_input("Other variable cost ($/active month)", 0.0, 10000.0, 0.0, key="pm_ccc_other"))
                with cd:
                    ccc_fixed = self._d(
                        st.number_input("Fixed program cost ($/month)", 0.0, 1000000.0, 0.0, key="pm_ccc_fixed"))
                ccc_costs = CccCostAssumptions(hours, hourly, other, ccc_fixed)
            else:
                ccc_costs = None

        request = None;
        errors = []
        try:
            if any(w < 0 for w in m_weights + d_weights): raise ValueError(
                "Band weights exceed 100%; reduce editable weights.")
            request = PartnershipModelRequest(2026, initial, activations, retention, horizon, already, practitioner,
                                              collection, fee,
                                              tuple(WeightedBand(lo, hi, w) for (lo, hi), w in zip(m_bands, m_weights)),
                                              tuple(WeightedBand(lo, hi, w) for (lo, hi), w in zip(d_bands, d_weights)),
                                              mgmt_elig, interaction, device_elig, prices,
                                              af["cloud"], af["connectivity"], af["analytics"], af["support"],
                                              af["maintenance"], h["fixed"], h["hardware"], h["shipping"],
                                              h["provisioning"], h["activation"], h["installation"], recovery_months,
                                              ccc_costs)
        except Exception as exc:
            errors.append(str(exc))
        if request is not None:
            from src.application.partnership.calculate_partnership_model_service import validate_request
            try:
                validate_request(request)
            except ValueError as exc:
                errors.append(str(exc))
        for err in errors: st.error(err)
        old_request = st.session_state.get(PARTNERSHIP_MODEL_LAST_REQUEST_KEY)
        stale = (old_request != request)
        clicked = st.button("Run model", type="primary", disabled=request is None or bool(errors), key="pm_run")
        if clicked:
            try:
                self.controller.calculate(request)
                st.session_state[PARTNERSHIP_MODEL_LAST_REQUEST_KEY] = request
                stale = False
            except (ValueError, ArithmeticError) as exc:
                st.error(str(exc));
                stale = True
        vm = self.view_model_holder.get()
        if vm is None: st.info("Set assumptions and run the model."); self._sources(); return
        if stale: st.warning("Showing the last successful result; draft assumptions have changed.")
        self._results(vm.response)
        self._sources()

    def _results(self, r):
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
                                    "AF costs": f"${x.af_recurring_costs + x.af_fixed_costs:,.2f}",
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

    def _sources(self):
        with st.expander("Assumptions, sources, and limitations"):
            st.markdown("""- CY 2026 national non-facility Medicare PFS references at GPCI 1.0, non-QP; editable and not payer-confirmed: [CMS RVU26D](https://www.cms.gov/medicare/payment/fee-schedules/physician/pfs-relative-value-files/rvu26d), [CY 2026 PFS final rule](https://www.govinfo.gov/content/pkg/FR-2025-11-05/pdf/2025-19787.pdf). Checked 2026-12-03. Rates vary by payer, locality and contract.
- Device codes 98985 (2–15 days) and 98977 (16–30 days) are mutually exclusive here. Management 98979 covers 10–19 minutes; 98980 is first 20 minutes, then full 20-minute 98981 increments, modeled up to 3. Codes 98979/98980/98981 require live interactive communication. See [CMS 2026 rule](https://www.govinfo.gov/content/pkg/FR-2025-11-05/pdf/2025-19787.pdf) and [CMS MUE archive](https://www.cms.gov/medicare/coding-billing/national-correct-coding-initiative-ncci-edits/medicare-ncci-medically-unlikely-edit-mue-archive).
- 98975 setup is excluded. One modeled 30-day device period is assumed per active patient-month; management is calendar-month based. No duplicated time is modeled. Eligibility and interaction inputs are expected-value scenario assumptions, not clinical compliance decisions.
- Cohort counts are fractional expected values. Initial active customers and new activations each receive a full month; monthly retention applies to next month's survivors. No replacement/downtime assumption. CCC fee applies per active month even without paid claims. Collection realization assumes immediate realization; there is no payment lag.
- AF residual = collections − practitioner retention − CCC fee and can be negative. Combined contribution excludes internal transfer of the CCC fee. AF $0 costs and CCC costs left off are not established actual costs/profits. No RPM/CCM revenue, taxes, billing costs or intra-month cash timing.""")
