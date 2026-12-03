# src/application/use_cases/sales_channel/calculate_channel_base_ccm_rpm_use_case.py
"""Deterministic annual CCM/RPM management-services baseline (CY 2026)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Mapping

ZERO = Decimal("0")
CENT = Decimal("0.01")


@dataclass(frozen=True)
class MinuteBand:
    minimum: int
    maximum: int
    weight: Decimal


@dataclass(frozen=True)
class WeightedMonths:
    months: int
    weight: Decimal


@dataclass(frozen=True)
class CptPrice:
    amount: Decimal
    source: str


@dataclass(frozen=True)
class ChannelBaselineRequest:
    patient_count: int
    ccm_only: int
    rpm_only: int
    both: int
    target_ccm_revenue_share: Decimal
    target_rpm_revenue_share: Decimal
    ccm_bands: tuple[MinuteBand, ...]
    rpm_bands: tuple[MinuteBand, ...]
    active_months: tuple[WeightedMonths, ...]
    rpm_interaction_probability: Decimal
    prices: Mapping[str, CptPrice]
    collection_rate: Decimal
    ccm_staff_cost_per_hour: Decimal
    rpm_staff_cost_per_hour: Decimal
    year: int = 2026


@dataclass(frozen=True)
class CodeResult:
    code: str
    description: str
    expected_units: Decimal
    unit_price: Decimal
    revenue: Decimal


@dataclass(frozen=True)
class ChannelBaselineResponse:
    year: int
    patient_count: int
    ccm_enrollments: int
    rpm_enrollments: int
    expected_active_months_per_patient: Decimal
    ccm_active_patient_months: Decimal
    rpm_active_patient_months: Decimal
    expected_ccm_minutes_per_active_month: Decimal
    expected_rpm_minutes_per_active_month: Decimal
    ccm_management_minutes: Decimal
    rpm_management_minutes: Decimal
    ccm_revenue: Decimal
    rpm_revenue: Decimal
    total_management_revenue: Decimal
    realized_ccm_revenue_share: Decimal | None
    realized_rpm_revenue_share: Decimal | None
    target_ccm_revenue_share: Decimal
    target_rpm_revenue_share: Decimal
    codes: tuple[CodeResult, ...]
    modeled_allowed_revenue: Decimal
    expected_collections: Decimal
    direct_staff_cost: Decimal
    contribution_after_direct_staff_cost: Decimal


CODE_DESCRIPTIONS = {
    "99490": "CCM: first 20 minutes of clinical-staff time per calendar month",
    "99439": "CCM: each additional full 20 minutes with 99490 (max 2 units)",
    "99470": "RPM: 10–19 minutes with interactive communication",
    "99457": "RPM: first 20 minutes with interactive communication",
    "99458": "RPM: each additional full 20 minutes with 99457 (max 3 units)",
}
CODE_ORDER = ("99490", "99439", "99470", "99457", "99458")


def _probability(value: Decimal, name: str) -> None:
    if not value.is_finite() or not ZERO <= value <= Decimal("1"):
        raise ValueError(f"{name} must be finite and between 0 and 1")


def _validate_distribution(bands: tuple[MinuteBand, ...], name: str) -> None:
    if not bands:
        raise ValueError(f"{name} minute bands are required")
    previous_max = -1
    for band in bands:
        if not isinstance(band.minimum, int) or not isinstance(band.maximum, int) or band.minimum < 0 or band.maximum < band.minimum:
            raise ValueError(f"{name} minute bands must be non-negative inclusive ranges")
        if band.minimum <= previous_max:
            raise ValueError(f"{name} minute bands must not overlap or be unsorted")
        _probability(band.weight, f"{name} band weight")
        previous_max = band.maximum
    if sum((b.weight for b in bands), ZERO) != Decimal("1"):
        raise ValueError(f"{name} minute-band weights must sum to 1")


def validate_channel_baseline_request(request: ChannelBaselineRequest) -> None:
    if request.year != 2026:
        raise ValueError("Only the explicitly modeled 2026 rules and rates are available")
    counts = (request.patient_count, request.ccm_only, request.rpm_only, request.both)
    if any(not isinstance(n, int) or n < 0 for n in counts):
        raise ValueError("Patient counts must be non-negative integers")
    if request.ccm_only + request.rpm_only + request.both != request.patient_count:
        raise ValueError("CCM-only, RPM-only, and both cohorts must reconcile to unique customers")
    _probability(request.target_ccm_revenue_share, "CCM target revenue share")
    _probability(request.target_rpm_revenue_share, "RPM target revenue share")
    if request.target_ccm_revenue_share + request.target_rpm_revenue_share != Decimal("1"):
        raise ValueError("CCM and RPM target revenue shares must sum to 1")
    _probability(request.rpm_interaction_probability, "RPM interaction probability")
    _probability(request.collection_rate, "Collection rate")
    _validate_distribution(request.ccm_bands, "CCM")
    _validate_distribution(request.rpm_bands, "RPM")
    if not request.active_months:
        raise ValueError("Active-month distribution is required")
    month_values = [item.months for item in request.active_months]
    if any(not isinstance(m, int) or m < 0 or m > 12 for m in month_values) or len(month_values) != len(set(month_values)):
        raise ValueError("Active-month values must be unique integers from 0 to 12")
    for item in request.active_months:
        _probability(item.weight, "Active-month weight")
    if sum((item.weight for item in request.active_months), ZERO) != Decimal("1"):
        raise ValueError("Active-month weights must sum to 1")
    for value, name in ((request.ccm_staff_cost_per_hour, "CCM staff cost"), (request.rpm_staff_cost_per_hour, "RPM staff cost")):
        if not value.is_finite() or value < ZERO:
            raise ValueError(f"{name} must be finite and non-negative")
    missing = set(CODE_ORDER) - set(request.prices)
    if missing:
        raise ValueError(f"Source-labeled prices are required for: {', '.join(sorted(missing))}")
    for code, price in request.prices.items():
        if not price.amount.is_finite() or price.amount < ZERO or not price.source.strip():
            raise ValueError(f"{code} price must be finite, non-negative, and source-labeled")


def _units(minutes: int, channel: str) -> dict[str, int]:
    if channel == "CCM":
        base = int(minutes >= 20)
        return {"99490": base, "99439": min(2, max(0, (minutes - 20) // 20)) if base else 0}
    return {
        "99470": int(10 <= minutes < 20),
        "99457": int(minutes >= 20),
        "99458": min(3, max(0, (minutes - 20) // 20)) if minutes >= 20 else 0,
    }


def _expected_month(bands: tuple[MinuteBand, ...], channel: str, interaction: Decimal = Decimal("1")) -> tuple[Decimal, dict[str, Decimal]]:
    minutes = ZERO
    units = {code: ZERO for code in CODE_ORDER}
    for band in bands:
        count = band.maximum - band.minimum + 1
        weight_per_integer = band.weight / Decimal(count)
        for minute in range(band.minimum, band.maximum + 1):
            probability = weight_per_integer
            minutes += probability * Decimal(minute)
            for code, unit_count in _units(minute, channel).items():
                units[code] += probability * interaction * Decimal(unit_count)
    return minutes, units


def _money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def calculate_channel_base_ccm_rpm(request: ChannelBaselineRequest) -> ChannelBaselineResponse:
    """Return expected annual units/revenue; no randomness, Streamlit, or config reads."""
    validate_channel_baseline_request(request)
    expected_months = sum((Decimal(item.months) * item.weight for item in request.active_months), ZERO)
    ccm_enrolled = request.ccm_only + request.both
    rpm_enrolled = request.rpm_only + request.both
    ccm_months = Decimal(ccm_enrolled) * expected_months
    rpm_months = Decimal(rpm_enrolled) * expected_months
    ccm_minutes_month, ccm_unit_month = _expected_month(request.ccm_bands, "CCM")
    rpm_minutes_month, rpm_unit_month = _expected_month(request.rpm_bands, "RPM", request.rpm_interaction_probability)

    units = {code: ZERO for code in CODE_ORDER}
    for code, value in ccm_unit_month.items():
        units[code] += value * ccm_months
    for code, value in rpm_unit_month.items():
        units[code] += value * rpm_months
    codes = tuple(
        CodeResult(code, CODE_DESCRIPTIONS[code], units[code], request.prices[code].amount, _money(units[code] * request.prices[code].amount))
        for code in CODE_ORDER
    )
    ccm_revenue = sum((row.revenue for row in codes if row.code in ("99490", "99439")), ZERO)
    rpm_revenue = sum((row.revenue for row in codes if row.code in ("99470", "99457", "99458")), ZERO)
    total = ccm_revenue + rpm_revenue
    ccm_total_minutes = ccm_months * ccm_minutes_month
    rpm_total_minutes = rpm_months * rpm_minutes_month
    allowed = total
    collections = _money(allowed * request.collection_rate)
    costs = _money((ccm_total_minutes / Decimal(60) * request.ccm_staff_cost_per_hour) + (rpm_total_minutes / Decimal(60) * request.rpm_staff_cost_per_hour))
    return ChannelBaselineResponse(
        year=request.year, patient_count=request.patient_count, ccm_enrollments=ccm_enrolled, rpm_enrollments=rpm_enrolled,
        expected_active_months_per_patient=expected_months, ccm_active_patient_months=ccm_months, rpm_active_patient_months=rpm_months,
        expected_ccm_minutes_per_active_month=ccm_minutes_month, expected_rpm_minutes_per_active_month=rpm_minutes_month,
        ccm_management_minutes=ccm_total_minutes, rpm_management_minutes=rpm_total_minutes,
        ccm_revenue=ccm_revenue, rpm_revenue=rpm_revenue, total_management_revenue=total,
        realized_ccm_revenue_share=ccm_revenue / total if total else None,
        realized_rpm_revenue_share=rpm_revenue / total if total else None,
        target_ccm_revenue_share=request.target_ccm_revenue_share, target_rpm_revenue_share=request.target_rpm_revenue_share,
        codes=codes, modeled_allowed_revenue=allowed, expected_collections=collections, direct_staff_cost=costs,
        contribution_after_direct_staff_cost=collections - costs,
    )


class CalculateChannelBaseCcmRpmUseCase:
    def execute(self, request: ChannelBaselineRequest) -> ChannelBaselineResponse:
        return calculate_channel_base_ccm_rpm(request)
