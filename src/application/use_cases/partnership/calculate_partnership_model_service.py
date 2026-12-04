# src/application/use_cases/partnership/calculate_partnership_model_service.py
from decimal import Decimal

from src.application.use_cases.partnership.partnership_model_dtos import (
    PartnershipModelRequest, PartnershipModelResponse, PartnershipCodeResult,
    MonthlyPartnershipResult, PractitionerShareSensitivity,
)

ZERO = Decimal("0")
ONE = Decimal("1")
CODE_INFO = {
    "98985": "MSK device data, 2–15 days per 30-day period",
    "98977": "MSK device data, 16–30 days per 30-day period",
    "98979": "RTM management, 10–19 minutes with live interaction",
    "98980": "RTM management, first 20 minutes with live interaction",
    "98981": "RTM management, each additional full 20 minutes (max 3 modeled)",
}


def _finite_nonnegative(label, value):
    if not isinstance(value, Decimal) or not value.is_finite() or value < ZERO:
        raise ValueError(f"{label} must be a finite nonnegative decimal")


def _probability(label, value):
    _finite_nonnegative(label, value)
    if value > ONE:
        raise ValueError(f"{label} must be between 0 and 1")


def validate_request(r: PartnershipModelRequest):
    for label, val in (("initial active customers", r.initial_active_customers),
                       ("new activations", r.new_activations_per_month)):
        _finite_nonnegative(label, val)
    for label, val in (("monthly retention", r.monthly_retention),
                       ("practitioner share of RTM collections", r.practitioner_share_of_rtm_collections),
                       ("collection realization", r.collection_realization),
                       ("management eligibility", r.management_eligibility),
                       ("interaction probability", r.interaction_probability),
                       ("device eligibility", r.device_eligibility)):
        _probability(label, val)
    if r.horizon_months < 1 or r.recovery_months < 0:
        raise ValueError("Horizon must be positive and recovery months nonnegative")
    if r.ccc_fee_per_active_patient_month < ZERO or not r.ccc_fee_per_active_patient_month.is_finite():
        raise ValueError("CCC fee must be finite and nonnegative")
    for group_name, bands in (("management", r.management_bands), ("device", r.device_day_bands)):
        if not bands or any(b.weight < ZERO or not b.weight.is_finite() for b in bands):
            raise ValueError(f"{group_name} band weights must be finite and nonnegative")
        if any(b.minimum < 0 or b.maximum < b.minimum for b in bands):
            raise ValueError(f"{group_name} bands must have nonnegative ordered bounds")
        ordered = sorted(bands, key=lambda b: b.minimum)
        if any(left.maximum >= right.minimum for left, right in zip(ordered, ordered[1:])):
            raise ValueError(f"{group_name} bands must not overlap")
        if sum((b.weight for b in bands), ZERO) != ONE:
            raise ValueError(f"{group_name} band weights must sum to 1")
    for code in CODE_INFO:
        if code not in r.code_prices:
            raise ValueError(f"Missing price for RTM code {code}")
        _finite_nonnegative(f"price {code}", r.code_prices[code].amount)
    for name in ("af_cloud_cost", "af_connectivity_cost", "af_analytics_cost",
                 "af_technical_support_cost", "af_maintenance_allowance",
                 "af_fixed_monthly_overhead", "hardware_cost_per_activation",
                 "shipping_cost_per_activation", "provisioning_cost_per_activation",
                 "activation_cost_per_activation", "installation_cost_per_activation"):
        _finite_nonnegative(name, getattr(r, name))
    if r.ccc_costs:
        for name, value in vars(r.ccc_costs).items():
            _finite_nonnegative(name, value)


def _management_units(minutes: int):
    if 10 <= minutes <= 19:
        return {"98979": Decimal(1)}
    if minutes >= 20:
        return {"98980": Decimal(1), "98981": Decimal(min(3, (minutes - 20) // 20))}
    return {}


def _code_units(r):
    units = {code: ZERO for code in CODE_INFO}
    # One mutually exclusive device service per modeled patient-month.
    for band in r.device_day_bands:
        n = band.maximum - band.minimum + 1
        for days in range(band.minimum, band.maximum + 1):
            if 2 <= days <= 15:
                units["98985"] += band.weight / Decimal(n) * r.device_eligibility
            elif 16 <= days <= 30:
                units["98977"] += band.weight / Decimal(n) * r.device_eligibility
    for band in r.management_bands:
        n = band.maximum - band.minimum + 1
        if n <= 0:
            raise ValueError("Band maximum must be >= minimum")
        for minute in range(band.minimum, band.maximum + 1):
            for code, count in _management_units(minute).items():
                units[code] += band.weight * Decimal(count) / Decimal(n) * r.management_eligibility * r.interaction_probability
    return units


def _break_even(numerator, practitioner_share):
    if practitioner_share == ONE:
        return (None, "Unattainable at 100% practitioner share") if numerator > ZERO else (ZERO, "Zero-cost case at 100% practitioner share")
    return numerator / (ONE - practitioner_share), "Available"


def calculate_partnership_model(r: PartnershipModelRequest) -> PartnershipModelResponse:
    validate_request(r)
    units = _code_units(r)
    volume_active_months = ZERO
    volume_cursor = r.initial_active_customers
    for _ in range(r.horizon_months):
        volume_active_months += volume_cursor + r.new_activations_per_month
        volume_cursor = (volume_cursor + r.new_activations_per_month) * r.monthly_retention
    code_results = []
    per_code_collection = {}
    for code, per_month in units.items():
        price = r.code_prices[code]
        allowed_month = per_month * price.amount
        collected_month = allowed_month * r.collection_realization
        per_code_collection[code] = collected_month
        code_results.append(PartnershipCodeResult(
            code, CODE_INFO[code], per_month, per_month * volume_active_months,
            price.amount, allowed_month * volume_active_months,
            collected_month * volume_active_months, price.source, price.status))
    mgmt = (per_code_collection["98979"] + per_code_collection["98980"] + per_code_collection["98981"])
    device = per_code_collection["98985"] + per_code_collection["98977"]
    total = mgmt + device
    practitioner_share = r.practitioner_share_of_rtm_collections
    fee = r.ccc_fee_per_active_patient_month
    af_cost = r.af_cloud_cost + r.af_connectivity_cost + r.af_analytics_cost + r.af_technical_support_cost + r.af_maintenance_allowance
    residual = total * (ONE - practitioner_share) - fee
    op = residual - af_cost
    initial_h = sum((r.hardware_cost_per_activation, r.shipping_cost_per_activation,
                     r.provisioning_cost_per_activation, r.activation_cost_per_activation,
                     r.installation_cost_per_activation), ZERO)
    ccc_cost_pm = None if r.ccc_costs is None else (r.ccc_costs.service_hours_per_active_patient_month * r.ccc_costs.loaded_hourly_cost + r.ccc_costs.other_variable_cost_per_active_patient_month)
    rows = []
    active = r.initial_active_customers
    cumulative = ZERO
    min_cumulative = ZERO
    cohort_balance = -initial_h
    cohort_payback = 0 if initial_h == ZERO else None
    program_payback = None
    total_active_months = total_acts = total_exits = total_collections = total_practitioner = total_fee = total_af_cost = total_fixed = total_spend = ZERO
    for month in range(1, r.horizon_months + 1):
        opening = active
        activations = r.new_activations_per_month
        active = opening + activations
        exits = active * (ONE - r.monthly_retention)
        survivors = active - exits
        collections = active * total
        pract = collections * practitioner_share
        ccc_fee = active * fee
        af_resid = collections - pract - ccc_fee
        recurring = active * af_cost
        op_contrib = af_resid - recurring
        fixed = r.af_fixed_monthly_overhead
        spending = activations * initial_h
        if month == 1 and not r.initial_equipment_already_deployed:
            spending += r.initial_active_customers * initial_h
        program = op_contrib - fixed
        cash = program - spending
        cumulative += cash
        min_cumulative = min(min_cumulative, cumulative)
        if program_payback is None and cumulative >= ZERO:
            program_payback = month
        if cohort_payback is None:
            cohort_balance += (r.monthly_retention ** Decimal(month - 1)) * op
            if cohort_balance >= ZERO:
                cohort_payback = month
        ccc_internal = None if ccc_cost_pm is None else active * ccc_cost_pm + (r.ccc_costs.fixed_monthly_cost if r.ccc_costs else ZERO)
        ccc_contrib = None if ccc_internal is None else ccc_fee - ccc_internal
        combined = None if ccc_internal is None else collections - pract - recurring - fixed - spending - ccc_internal
        rows.append(MonthlyPartnershipResult(month, opening, activations, active, exits, survivors,
            active * mgmt, active * device, collections, pract, ccc_fee, af_resid, recurring,
            op_contrib, fixed, program, spending, cash, cumulative, ccc_internal,
            ccc_contrib, combined))
        total_active_months += active; total_acts += activations; total_exits += exits
        total_collections += collections; total_practitioner += pract; total_fee += ccc_fee
        total_af_cost += recurring; total_fixed += fixed; total_spend += spending
        active = survivors
    op_be, op_status = _break_even(fee + af_cost, practitioner_share)
    recovery = initial_h / Decimal(r.recovery_months) if r.recovery_months else None
    economic_be, econ_status = (None, "Recovery period not supplied") if recovery is None else _break_even(fee + af_cost + recovery, practitioner_share)
    sensitivity = []
    for share in sorted(set((ZERO, practitioner_share, Decimal("0.5"), Decimal("0.75"), ONE))):
        be, status = _break_even(fee + af_cost, share)
        sensitivity.append(PractitionerShareSensitivity(share, total * (ONE-share)-fee, total*(ONE-share)-fee-af_cost, be, status))
    ccc_total_cost = None if ccc_cost_pm is None else total_active_months * ccc_cost_pm + r.ccc_costs.fixed_monthly_cost * Decimal(r.horizon_months)
    ccc_total_contribution = None if ccc_total_cost is None else total_fee - ccc_total_cost
    return PartnershipModelResponse(
        r.year, tuple(code_results), tuple(rows), mgmt, device, total, total*practitioner_share, fee, residual,
        af_cost, op, None if ccc_cost_pm is None else total * (ONE-practitioner_share) - af_cost - ccc_cost_pm,
        total_active_months, total_acts, total_exits, total_collections, total_practitioner,
        total_fee, total_af_cost, total_fixed, total_spend, cumulative, -min_cumulative,
        total_fee, ccc_total_cost, ccc_total_contribution, op_be, op_status, economic_be,
        econ_status, recovery, cohort_payback,
        ("No upfront investment" if initial_h == ZERO else ("Recovered within horizon" if cohort_payback else "Not reached within horizon")),
        program_payback, ("Recovered within horizon" if program_payback else "Not reached within horizon"), tuple(sensitivity))
