# tests/test_partnership_model.py
from dataclasses import replace
from decimal import Decimal as D

import pytest

from src.application.use_cases.partnership.calculate_partnership_model_service import calculate_partnership_model
from src.application.use_cases.partnership.partnership_model_dtos import (
    PartnershipCodePrice, PartnershipModelRequest, WeightedBand,
)


def request(**changes):
    prices = {code: PartnershipCodePrice(D("0"), "test", "test") for code in ("98985", "98977", "98979", "98980", "98981")}
    prices["98979"] = PartnershipCodePrice(D("200"), "test", "test")
    base = PartnershipModelRequest(
        2026, D("1"), D("0"), D("1"), 1, True, D(".5"), D("1"), D("50"),
        (WeightedBand(10,19,D("1")),),
        (WeightedBand(0,1,D(".07")),WeightedBand(2,15,D(".43")),WeightedBand(16,30,D(".50"))),
        D("1"),D("1"),D("0"),prices,
        D("0"),D("0"),D("0"),D("0"),D("0"),D("0"),
        D("0"),D("0"),D("0"),D("0"),D("0"),0,None,
    )
    return replace(base, **changes)


def test_required_allocation_example_and_break_even():
    r=calculate_partnership_model(request(af_cloud_cost=D("25")))
    assert r.expected_total_collections_per_active_patient_month == D("200")
    assert r.practitioner_allocation_per_active_patient_month == D("100.0")
    assert r.ccc_fee_per_active_patient_month == D("50")
    assert r.af_residual_per_active_patient_month == D("50.0")
    assert r.af_operating_contribution_per_active_patient_month == D("25.0")
    assert r.operating_break_even_collections == D("150")


def test_hardware_recovery_is_analytical_and_cash_spent_once():
    r=calculate_partnership_model(request(
        initial_active_customers=D("1"), initial_equipment_already_deployed=False,
        hardware_cost_per_activation=D("240"), recovery_months=12,
        horizon_months=1, af_cloud_cost=D("25")))
    assert r.economic_break_even_collections == D("190")
    assert r.monthly_results[0].one_time_spending == D("240")
    assert r.total_upfront_spending == D("240")


def test_no_revenue_month_still_charges_active_month_fee():
    prices={code:PartnershipCodePrice(D(0),"test","test") for code in ("98985","98977","98979","98980","98981")}
    r=calculate_partnership_model(request(code_prices=prices))
    assert r.total_collections == 0
    assert r.total_ccc_fee == D("50")
    assert r.af_residual_per_active_patient_month == D("-50")


def test_cohort_retention_activations_and_cost_once():
    r=calculate_partnership_model(request(
        initial_active_customers=D("2"),new_activations_per_month=D("1"),monthly_retention=D(".5"),
        horizon_months=3,initial_equipment_already_deployed=False,hardware_cost_per_activation=D("10")))
    assert [x.active_customers for x in r.monthly_results] == [D("3"),D("2.5"),D("2.25")]
    assert [x.exits for x in r.monthly_results] == [D("1.5"),D("1.25"),D("1.125")]
    assert [x.one_time_spending for x in r.monthly_results] == [D("30"),D("10"),D("10")]
    assert r.total_activations == D("3")


def test_percentage_100_is_categorical_and_safe():
    r=calculate_partnership_model(request(practitioner_share_of_rtm_collections=D("1")))
    assert r.operating_break_even_collections is None
    assert "Unattainable" in r.operating_break_even_status


def test_management_codes_do_not_stack_and_require_interaction():
    r=calculate_partnership_model(request(
        management_bands=(WeightedBand(20,39,D(1)),),
        interaction_probability=D(0)))
    assert all(x.expected_units_per_active_patient_month == 0 for x in r.code_results if x.code in ("98979","98980","98981"))
    r=calculate_partnership_model(request(management_bands=(WeightedBand(40,59,D(1)),)))
    by_code={x.code:x.expected_units_per_active_patient_month for x in r.code_results}
    assert by_code["98979"] == 0
    assert by_code["98980"] == 1
    assert by_code["98981"] == 1


def test_invalid_probability_sum_and_weights_rejected():
    with pytest.raises(ValueError): calculate_partnership_model(request(practitioner_share_of_rtm_collections=D("1.1")))
    with pytest.raises(ValueError): calculate_partnership_model(request(device_day_bands=(WeightedBand(2,15,D(".5")),)))


def test_deterministic_and_ccc_unknown_is_not_zero_profit():
    first=calculate_partnership_model(request())
    second=calculate_partnership_model(request())
    assert first == second
    assert first.ccc_costs is None and first.ccc_contribution is None
