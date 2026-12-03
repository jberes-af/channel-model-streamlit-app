# tests/test_channel_baseline.py
from decimal import Decimal as D

import pytest

from src.application.sales_channel.calculate_channel_base_ccm_rpm_use_case import (
    CptPrice, ChannelBaselineRequest, MinuteBand, WeightedMonths,
    calculate_channel_base_ccm_rpm,
)


def request(*, ccm_minutes=(20, 20), rpm_minutes=(20, 20), ccm_only=1, rpm_only=1, both=0, interaction=D("1")):
    return ChannelBaselineRequest(
        patient_count=ccm_only + rpm_only + both,
        ccm_only=ccm_only, rpm_only=rpm_only, both=both,
        target_ccm_revenue_share=D("0.70"), target_rpm_revenue_share=D("0.30"),
        ccm_bands=(MinuteBand(*ccm_minutes, D("1")),),
        rpm_bands=(MinuteBand(*rpm_minutes, D("1")),),
        active_months=(WeightedMonths(12, D("1")),), rpm_interaction_probability=interaction,
        prices={code: CptPrice(D("1"), "test source") for code in ("99490", "99439", "99470", "99457", "99458")},
        collection_rate=D("1"), ccm_staff_cost_per_hour=D("0"), rpm_staff_cost_per_hour=D("0"),
    )


@pytest.mark.parametrize("minutes,base,addon", [(19, 0, 0), (20, 1, 0), (39, 1, 0), (40, 1, 1), (59, 1, 1), (60, 1, 2), (100, 1, 2)])
def test_ccm_thresholds_and_cap(minutes, base, addon):
    response = calculate_channel_base_ccm_rpm(request(ccm_minutes=(minutes, minutes), rpm_only=0))
    units = {row.code: row.expected_units for row in response.codes}
    assert units["99490"] == D(base) * 12
    assert units["99439"] == D(addon) * 12


@pytest.mark.parametrize("minutes,short,base,addon", [(9, 0, 0, 0), (10, 1, 0, 0), (19, 1, 0, 0), (20, 0, 1, 0), (39, 0, 1, 0), (40, 0, 1, 1), (79, 0, 1, 2), (80, 0, 1, 3), (120, 0, 1, 3)])
def test_rpm_thresholds_mutual_exclusion_and_cap(minutes, short, base, addon):
    response = calculate_channel_base_ccm_rpm(request(ccm_only=0, rpm_only=1, rpm_minutes=(minutes, minutes)))
    units = {row.code: row.expected_units for row in response.codes}
    assert units["99470"] == D(short) * 12
    assert units["99457"] == D(base) * 12
    assert units["99458"] == D(addon) * 12
    assert not (units["99470"] and units["99457"])


def test_rpm_communication_probability_does_not_change_ccm_eligibility():
    response = calculate_channel_base_ccm_rpm(request(ccm_only=1, rpm_only=0, interaction=D("0")))
    units = {row.code: row.expected_units for row in response.codes}
    assert units["99490"] == 12
    assert units["99457"] == 0


def test_uniform_cross_threshold_band_averages_each_integer():
    r = request(ccm_only=1, rpm_only=0)
    r = ChannelBaselineRequest(**{**r.__dict__, "ccm_bands": (MinuteBand(19, 20, D("1")),)})
    response = calculate_channel_base_ccm_rpm(r)
    assert {row.code: row.expected_units for row in response.codes}["99490"] == D("6")


def test_rpm_cross_threshold_band_keeps_short_and_base_codes_exclusive():
    r = request(ccm_only=0, rpm_only=1)
    r = ChannelBaselineRequest(**{**r.__dict__, "rpm_bands": (MinuteBand(19, 20, D("1")),)})
    response = calculate_channel_base_ccm_rpm(r)
    units = {row.code: row.expected_units for row in response.codes}
    assert units["99470"] == D("6")
    assert units["99457"] == D("6")
    assert units["99458"] == D("0")
    assert response.total_management_revenue == sum((row.revenue for row in response.codes), D("0"))


def test_mixes_are_revenue_targets_not_patient_allocations_and_realized_mix_is_unforced():
    response = calculate_channel_base_ccm_rpm(request(ccm_only=1, rpm_only=0, both=1))
    assert response.patient_count == 2
    assert response.ccm_enrollments == 2
    assert response.rpm_enrollments == 1
    assert response.realized_ccm_revenue_share != response.target_ccm_revenue_share


def test_overlapping_enrollments_and_unique_cohort_reconcile():
    response = calculate_channel_base_ccm_rpm(request(ccm_only=2, rpm_only=3, both=4))
    assert response.patient_count == 9
    assert response.ccm_enrollments == 6
    assert response.rpm_enrollments == 7


@pytest.mark.parametrize("changes", [
    {"ccm_only": 2},
    {"ccm_bands": (MinuteBand(10, 20, D("0.5")), MinuteBand(20, 40, D("0.5")))},
    {"rpm_interaction_probability": D("1.1")},
    {"target_rpm_revenue_share": D("0.4")},
    {"active_months": (WeightedMonths(13, D("1")),)},
])
def test_invalid_inputs_fail(changes):
    r = request()
    with pytest.raises(ValueError):
        calculate_channel_base_ccm_rpm(ChannelBaselineRequest(**{**r.__dict__, **changes}))


def test_zero_patients_and_safe_zero_revenue_denominators():
    response = calculate_channel_base_ccm_rpm(request(ccm_only=0, rpm_only=0))
    assert response.total_management_revenue == 0
    assert response.realized_ccm_revenue_share is None
    assert response.realized_rpm_revenue_share is None


def test_money_rounds_half_up_at_code_total_and_execution_is_reproducible():
    r = request(ccm_only=1, rpm_only=0)
    r = ChannelBaselineRequest(**{**r.__dict__, "active_months": (WeightedMonths(1, D("1")),), "prices": {**r.prices, "99490": CptPrice(D("0.005"), "scenario input")}})
    first = calculate_channel_base_ccm_rpm(r)
    second = calculate_channel_base_ccm_rpm(r)
    assert first == second
    assert next(row.revenue for row in first.codes if row.code == "99490") == D("0.01")


def test_missing_or_unlabeled_prices_are_rejected():
    r = request()
    with pytest.raises(ValueError, match="source-labeled"):
        calculate_channel_base_ccm_rpm(ChannelBaselineRequest(**{**r.__dict__, "prices": {**r.prices, "99490": CptPrice(D("1"), " ")}}))
