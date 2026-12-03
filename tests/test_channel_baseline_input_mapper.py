# tests/test_channel_baseline_input_mapper.py
from decimal import Decimal as D

import pytest

from src.application.sales_channel.calculate_channel_base_ccm_rpm_use_case import (
    ChannelBaselineRequest,
    calculate_channel_base_ccm_rpm,
)
from src.interface_adapters.controllers.channel_baseline_input_mapper import (
    allocate_customer_counts,
    minute_weight_fractions,
    percentage_remainder,
    percentage_to_fraction,
)


def test_cohort_remainder_and_largest_remainder_migrated_default():
    both = percentage_remainder((D("62.50"), D("12.50")), label="cohorts")
    assert both == D("25.00")
    assert allocate_customer_counts(1000, D("62.50"), D("12.50"), both) == (625, 125, 250)


def test_1002_customer_largest_remainder_allocation():
    assert allocate_customer_counts(1002, D("62.5"), D("12.5"), D("25")) == (626, 125, 251)


def test_tied_largest_remainders_follow_ccm_rpm_both_order():
    assert allocate_customer_counts(2, D("25"), D("25"), D("50")) == (1, 0, 1)


@pytest.mark.parametrize("total,expected", [(0, (0, 0, 0)), (1, (1, 0, 0)), (2, (1, 0, 1)), (3, (2, 0, 1))])
def test_small_and_zero_populations_reconcile(total, expected):
    counts = allocate_customer_counts(total, D("50"), D("0"), D("50"))
    assert counts == expected
    assert sum(counts) == total


def test_cohort_percentages_sum_to_100_and_reject_overage_or_invalid_values():
    assert percentage_remainder((D("60.00"), D("10.00")), label="cohorts") == D("30.00")
    for values in ((D("60"), D("40.01")), (D("-0.01"),), (D("NaN"),), (D("100.01"),)):
        with pytest.raises(ValueError):
            percentage_remainder(values, label="cohorts")
    with pytest.raises(ValueError, match="sum to 100"):
        allocate_customer_counts(5, D("50"), D("20"), D("20"))


@pytest.mark.parametrize("ccm,rpm", [(D("70"), D("30")), (D("0"), D("100")), (D("100"), D("0"))])
def test_observed_revenue_rpm_target_is_calculated_remainder(ccm, rpm):
    assert percentage_remainder((ccm,), label="observed CCM target") == rpm
    assert percentage_to_fraction(ccm, label="CCM target") + percentage_to_fraction(rpm, label="RPM target") == D("1")


def test_minute_weights_calculate_last_remainder_and_sum_exactly():
    editable = (D("5.00"), D("25.00"), D("50.00"))
    assert percentage_remainder(editable, label="weights") == D("20.00")
    fractions = minute_weight_fractions(editable)
    assert fractions == (D("0.05"), D("0.25"), D("0.50"), D("0.20"))
    assert sum(fractions) == D("1")


def test_minute_weights_support_single_band_zero_remainder_and_decimal_inputs():
    assert minute_weight_fractions(()) == (D("1"),)
    assert minute_weight_fractions((D("5"), D("25"), D("70"))) == (D("0.05"), D("0.25"), D("0.70"), D("0"))
    decimals = minute_weight_fractions((D("33.33"), D("33.33"), D("33.34")))
    assert decimals == (D("0.3333"), D("0.3333"), D("0.3334"), D("0"))
    assert sum(decimals) == D("1")


def test_minute_weights_reject_over_100_and_nonfinite_values():
    for values in ((D("50"), D("50.01")), (D("NaN"),), (D("-1"),)):
        with pytest.raises(ValueError):
            minute_weight_fractions(values)


def test_phase_one_request_contains_only_participating_cohorts():
    assert "neither" not in ChannelBaselineRequest.__dataclass_fields__
    response = calculate_channel_base_ccm_rpm(_minimal_request())
    assert not hasattr(response, "neither")


def _minimal_request():
    from src.application.sales_channel.calculate_channel_base_ccm_rpm_use_case import (
        CptPrice, MinuteBand, WeightedMonths,
    )

    prices = {code: CptPrice(D("1"), "test") for code in ("99490", "99439", "99470", "99457", "99458")}
    return ChannelBaselineRequest(
        patient_count=1, ccm_only=1, rpm_only=0, both=0,
        target_ccm_revenue_share=D("0.7"), target_rpm_revenue_share=D("0.3"),
        ccm_bands=(MinuteBand(0, 9, D("1")),), rpm_bands=(MinuteBand(0, 9, D("1")),),
        active_months=(WeightedMonths(12, D("1")),), rpm_interaction_probability=D("1"),
        prices=prices, collection_rate=D("1"), ccm_staff_cost_per_hour=D("0"), rpm_staff_cost_per_hour=D("0"),
    )


def test_cohort_percentages_are_independent_of_observed_revenue_targets():
    first_mix = allocate_customer_counts(100, D("60"), D("10"), D("30"))
    changed_target = percentage_remainder((D("70"),), label="observed CCM target")
    assert first_mix == (60, 10, 30)
    assert changed_target == D("30")
    assert allocate_customer_counts(100, D("60"), D("10"), D("30")) == first_mix


def test_cohort_percentages_are_independent_of_observed_revenue_targets():
    first_mix = allocate_customer_counts(100, D("60"), D("10"), D("30"))
    changed_target = percentage_remainder((D("70"),), label="observed CCM target")
    assert first_mix == (60, 10, 30)
    assert changed_target == D("30")
    assert allocate_customer_counts(100, D("60"), D("10"), D("30")) == first_mix
