# tests/test_pca_analysis_model.py

from dataclasses import fields, replace
from decimal import Decimal as D
import random

import pytest

from src.application.use_cases.pca import PcaAnalysisRequest, RunPcaAnalysisUseCase
from src.application.use_cases.pca.pca_analysis_use_case import (
    _PatientCandidate,
    _sample_session_count,
    _sample_triangular_decimal,
    _simulate_trial,
    validate_request,
)
from src.infrastructure.config.app_config import CPT_CODE_PRICES
from src.interface_adapters.controllers.pca_analysis_controller import PcaAnalysisController
from src.interface_adapters.controllers.pca_analysis_inputs import (
    DistributionInputs,
    PcaAnalysisInputs,
)


def request(**changes) -> PcaAnalysisRequest:
    base = PcaAnalysisRequest(
        weekly_paid_hours=D(40), weeks_per_month=D(4),
        productive_time_fraction=D(".9"), coordination_time_fraction=D(".1"),
        minimum_sessions_per_patient_month=3,
        mode_sessions_per_patient_month=3,
        maximum_sessions_per_patient_month=3,
        minimum_minutes_per_session=D(20),
        mode_minutes_per_session=D(20),
        maximum_minutes_per_session=D(20),
        random_seed=2026, simulation_trials=10,
        bundled_fee_per_patient_month=D(50),
        pca_hourly_wage=D(30),
        practitioner_collection_share=D(".5"),
        ccc_collection_share=D(".25"),
        qualifying_management_time_share=D(".5"),
        management_service_eligibility=D(1),
        qualifying_live_interaction_eligibility=D(".85"),
        collection_realization=D(1),
        include_device_service_scenario=True,
        device_day_band_weights=(D("0.07"), D("0.43"), D("0.50")),
        device_service_eligibility=D(1),
        practitioner_device_collection_share=D("0.5"),
        ccc_device_collection_share=D("0.25"),
        management_code_prices={
            code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")
        },
        device_code_prices={code: CPT_CODE_PRICES[code] for code in ("98985", "98977")},
    )
    return replace(base, **changes)


def test_controller_maps_inputs_preserves_decimals_and_snapshots_configured_prices():
    configured_prices = {
        code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")
    }
    device_prices = {code: CPT_CODE_PRICES[code] for code in ("98985", "98977")}

    class UseCase:
        def __init__(self):
            self.calls = 0

        def execute(self, request):
            self.calls += 1

    use_case = UseCase()
    controller = PcaAnalysisController(
        use_case,
        object(),
        configured_prices,
        device_prices,
        object(),
        object(),
        object(),
    )
    inputs = PcaAnalysisInputs(
        weekly_paid_hours=D("40.125"),
        weeks_per_month=D("4.0"),
        productive_time_fraction=D("0.9"),
        coordination_time_fraction=D("0.1"),
        session_count_distribution=DistributionInputs(D(1), D(3), D(5)),
        session_duration_distribution=DistributionInputs(D("10.25"), D(15), D(30)),
        random_seed=12,
        simulation_trials=20,
        bundled_fee_per_patient_month=D("50.00"),
        pca_hourly_wage=D("30.00"),
        practitioner_minutes_collection_share=D("0.50"),
        ccc_minutes_collection_share=D("0.25"),
        qualifying_management_time_share=D("0.5"),
        management_service_eligibility=D(1),
        qualifying_live_interaction_eligibility=D("0.85"),
        collection_realization=D("0.95"),
        practitioner_device_collection_share=D("0.50"),
        ccc_device_collection_share=D("0.25"),
        include_device_service_scenario=True,
        device_day_band_weights=(D("0.07"), D("0.43"), D("0.50")),
        device_service_eligibility=D(1),
    )

    prepared = controller.prepare_request(inputs)
    configured_prices["98979"] = D("999.99")

    assert prepared.weekly_paid_hours == D("40.125")
    assert prepared.minimum_sessions_per_patient_month == 1
    assert prepared.mode_sessions_per_patient_month == 3
    assert prepared.minimum_minutes_per_session == D("10.25")
    assert prepared.collection_realization == D("0.95")
    assert prepared.bundled_fee_per_patient_month == D("50.00")
    assert prepared.management_code_prices["98979"] == CPT_CODE_PRICES["98979"]
    assert prepared.device_code_prices["98985"] == CPT_CODE_PRICES["98985"]
    assert use_case.calls == 0
    with pytest.raises(TypeError):
        prepared.management_code_prices["98979"] = D(0)

    revised_prices = dict(CPT_CODE_PRICES)
    revised_prices["98979"] += D("0.01")
    revised_controller = PcaAnalysisController(
        UseCase(), object(), revised_prices, device_prices, object(), object(), object()
    )
    assert revised_controller.prepare_request(inputs) != prepared


def test_controller_rejects_fractional_session_count_instead_of_truncating():
    class UseCase:
        def execute(self, request):
            raise AssertionError("Request preparation must not execute the use case")

    controller = PcaAnalysisController(
        UseCase(), object(), CPT_CODE_PRICES,
        {code: CPT_CODE_PRICES[code] for code in ("98985", "98977")},
        object(), object(),
        object(),
    )
    inputs = PcaAnalysisInputs(
        weekly_paid_hours=D(40), weeks_per_month=D(4),
        productive_time_fraction=D("0.9"), coordination_time_fraction=D("0.1"),
        session_count_distribution=DistributionInputs(D(1), D("2.5"), D(5)),
        session_duration_distribution=DistributionInputs(D(10), D(15), D(20)),
        random_seed=1, simulation_trials=1,
        bundled_fee_per_patient_month=D(50),
        pca_hourly_wage=D(30),
        practitioner_minutes_collection_share=D("0.5"), ccc_minutes_collection_share=D("0.25"),
        qualifying_management_time_share=D("0.5"),
        management_service_eligibility=D(1),
        qualifying_live_interaction_eligibility=D("0.85"),
        collection_realization=D(1),
        practitioner_device_collection_share=D(0),
        ccc_device_collection_share=D(0),
        include_device_service_scenario=False,
        device_day_band_weights=(D("0.07"), D("0.43"), D("0.50")),
        device_service_eligibility=D(1),
    )

    with pytest.raises(ValueError, match="must be integers"):
        controller.prepare_request(inputs)


def test_fixed_example_produces_128_patients_384_sessions_and_6400_fee():
    result = RunPcaAnalysisUseCase().execute(request())
    assert result.paid_hours == D(160)
    assert result.paid_minutes == D(9600)
    assert result.productive_minutes == D(8640)
    assert result.coordination_minutes == D(960)
    assert result.available_patient_minutes == D(7680)
    assert result.valid_trial_count == 10
    assert result.summaries["admitted_patients"].mean == D(128)
    assert result.summaries["total_sessions"].mean == D(384)
    assert result.summaries["used_minutes"].mean == D(7680)
    assert result.summaries["unused_minutes"].mean == 0
    assert result.summaries["fixed_fee_receipts"].mean == D(6400)
    assert result.selected_trial_patients[0].session_minutes == (D(20), D(20), D(20))
    workload_trial = result.management_trial_summaries[0]
    assert workload_trial.delivered_sessions == 384
    assert workload_trial.total_patient_session_minutes == D(7680)
    assert workload_trial.available_patient_session_minutes == D(7680)
    assert len(result.ccc_fee_funding_trials) == result.valid_trial_count
    assert [trial.trial_number for trial in result.ccc_fee_funding_trials] == list(
        range(1, 11)
    )
    assert result.ccc_fee_funding_trials[0].patient_count == 128
    assert result.ccc_fee_funding_trials[0].expected_management_collections == (
        D("45.9935") * D(128)
    )
    assert result.ccc_fee_funding_trials[0].practitioner_receipts == (
        D("45.9935") * D(128) * D("0.5")
    )
    assert len(result.service_fee_trials) == result.valid_trial_count
    assert result.service_fee_trials[0].trial_id == 1
    assert result.service_fee_trials[0].patients_admitted == 128
    assert result.service_fee_trials[0].paid_pca_hours == D(160)
    assert result.service_fee_trials[0].expected_management_collections == (
        D("45.9935") * D(128)
    )
    assert result.service_fee_trials[0].practitioner_share == D("0.5")
    assert result.service_fee_trials[0].zero_workload_admitted_patients == 0


def test_management_only_request_with_three_zero_device_weights_runs():
    model = RunPcaAnalysisUseCase()
    included = model.execute(request(simulation_trials=2))
    result = model.execute(request(
        include_device_service_scenario=False,
        device_day_band_weights=(D(0), D(0), D(0)),
        device_service_eligibility=D(0),
        practitioner_device_collection_share=D(0),
        ccc_device_collection_share=D(0),
        device_code_prices={},
        simulation_trials=2,
    ))
    assert result.valid_trial_count == 2
    assert result.summaries["admitted_patients"].mean == D(128)
    assert result.summaries["total_sessions"].mean == D(384)
    assert result.code_unit_summaries == included.code_unit_summaries
    assert result.selected_trial_patients == included.selected_trial_patients


@pytest.mark.parametrize(
    "weights",
    [
        (D("-0.1"), D("0.6"), D("0.5")),
        (D("NaN"), D("0.5"), D("0.5")),
        (D("0.1"), D("0.5"), D("0.5")),
    ],
)
def test_main_application_validator_rejects_invalid_included_device_weights(weights):
    with pytest.raises(ValueError):
        RunPcaAnalysisUseCase().execute(
            request(device_day_band_weights=weights)
        )


@pytest.mark.parametrize(
    "changes",
    [
        {"device_day_band_weights": (D("0.1"), D("0.4"), D("0.5"))},
        {"device_service_eligibility": D("0.5")},
        {"ccc_device_collection_share": D("0.1")},
    ],
)
def test_management_only_request_rejects_nonzero_device_fields(changes):
    request_changes = dict(
        include_device_service_scenario=False,
        device_day_band_weights=(D(0), D(0), D(0)),
        device_service_eligibility=D(0),
        practitioner_device_collection_share=D(0),
        ccc_device_collection_share=D(0),
    )
    request_changes.update(changes)
    with pytest.raises(ValueError, match="Excluded device-service scenario"):
        RunPcaAnalysisUseCase().execute(request(**request_changes))


def test_same_request_and_seed_reproduce_identical_results_without_global_rng_mutation():
    before = random.getstate()
    model = RunPcaAnalysisUseCase()
    first = model.execute(request(simulation_trials=20))
    after = random.getstate()
    second = model.execute(request(simulation_trials=20))
    assert first == second
    assert before == after


def test_hourly_wage_does_not_change_simulated_workload_or_collections():
    model = RunPcaAnalysisUseCase()
    baseline = model.execute(request())
    wage_changed = model.execute(request(pca_hourly_wage=D(45)))
    assert wage_changed == baseline


def test_mode_is_passed_to_count_and_duration_triangular_sampler():
    class StubRandom:
        def __init__(self):
            self.calls = []

        def triangular(self, low, high, mode):
            self.calls.append((low, high, mode))
            return mode

    rng = StubRandom()
    count = _sample_session_count(rng, request(
        minimum_sessions_per_patient_month=1,
        mode_sessions_per_patient_month=3,
        maximum_sessions_per_patient_month=5,
    ))
    duration = _sample_triangular_decimal(rng, D(10), D(15), D(30))
    assert count == 3
    assert duration == D(15)
    assert rng.calls == [(1, 5, 3), (10.0, 30.0, 15.0)]


def test_count_rounding_is_half_up_and_fixed_values_skip_sampling():
    class StubRandom:
        def triangular(self, low, high, mode):
            return 2.5

    assert _sample_session_count(StubRandom(), request(
        minimum_sessions_per_patient_month=1,
        mode_sessions_per_patient_month=2,
        maximum_sessions_per_patient_month=4,
    )) == 3

    class MustNotDraw:
        def triangular(self, *args):
            raise AssertionError("fixed triangle should not draw")

    assert _sample_session_count(MustNotDraw(), request()) == 3
    assert _sample_triangular_decimal(MustNotDraw(), D(20), D(20), D(20)) == D(20)


def test_endpoint_modes_are_supported():
    class StubRandom:
        def __init__(self, value):
            self.value = value

        def triangular(self, low, high, mode):
            assert mode in (low, high)
            return self.value

    assert _sample_triangular_decimal(StubRandom(0), D(0), D(0), D(10)) == D(0)
    assert _sample_triangular_decimal(StubRandom(10), D(0), D(10), D(10)) == D(10)


def test_invalid_ordering_nonfinite_values_and_overallocated_shares_are_rejected():
    for invalid in (
        request(mode_sessions_per_patient_month=4),
        request(mode_minutes_per_session=D(21)),
        request(minimum_minutes_per_session=D("NaN")),
        request(maximum_minutes_per_session=D("Infinity")),
        request(minimum_sessions_per_patient_month=D(3)),
        request(practitioner_collection_share=D(".8"), ccc_collection_share=D(".3")),
        request(coordination_time_fraction=D(".95")),
    ):
        with pytest.raises(ValueError):
            validate_request(invalid)


@pytest.mark.parametrize(
    "fee",
    [D("-0.01"), D("NaN"), D("Infinity")],
)
def test_canonical_ccc_fee_must_be_finite_and_nonnegative(fee):
    with pytest.raises(ValueError):
        validate_request(request(
            bundled_fee_per_patient_month=fee,
        ))


def test_admission_requires_complete_patient_and_stops_at_first_nonfitting_candidate():
    candidates = iter((
        _PatientCandidate(2, (D(20), D(20)), D(40)),
        _PatientCandidate(1, (D(61),), D(61)),
        _PatientCandidate(1, (D(20),), D(20)),
    ))
    calls = []

    def sampler(rng, req, remaining):
        calls.append(remaining)
        return next(candidates)

    outcome = _simulate_trial(
        request(), 1, D(100), capture_detail=True, patient_month_sampler=sampler,
    )
    assert outcome.complete
    assert outcome.admitted_patients == 1
    assert outcome.session_count == 2
    assert outcome.used_minutes == D(40)
    assert outcome.unused_minutes == D(60)
    assert len(calls) == 2  # The later smaller candidate was not redrawn to fit.
    assert outcome.detail[0].session_minutes == (D(20), D(20))


def test_zero_capacity_zero_workload_and_candidate_safety_limit_are_explicit(monkeypatch):
    zero_capacity = RunPcaAnalysisUseCase().execute(request(
        weekly_paid_hours=D(0), simulation_trials=3,
    ))
    assert zero_capacity.valid_trial_count == 3
    assert "zero service capacity" in zero_capacity.simulation_status
    assert zero_capacity.summaries["admitted_patients"].maximum == 0
    assert zero_capacity.summaries.get("utilization") is None

    zero_work = RunPcaAnalysisUseCase().execute(request(
        minimum_sessions_per_patient_month=0,
        mode_sessions_per_patient_month=0,
        maximum_sessions_per_patient_month=0,
    ))
    assert zero_work.valid_trial_count == 0
    assert zero_work.zero_workload_assumption
    assert "not estimable" in zero_work.simulation_status.lower()

    monkeypatch.setattr("src.application.use_cases.pca_model.pca_analysis_use_case.MAX_CANDIDATES_PER_TRIAL", 2)
    occasional_zero = _simulate_trial(
        request(minimum_sessions_per_patient_month=1,
                mode_sessions_per_patient_month=1,
                maximum_sessions_per_patient_month=1),
        1, D(10), capture_detail=False,
        patient_month_sampler=lambda rng, req, remaining: _PatientCandidate(1, (D(0),), D(0)),
    )
    assert not occasional_zero.complete
    assert occasional_zero.admitted_patients == 2
    assert occasional_zero.zero_workload_patients == 2


def test_patient_level_code_selection_allocation_and_fixed_fee_comparison():
    result = RunPcaAnalysisUseCase().execute(request())
    patient = result.selected_trial_patients[0]
    assert patient.total_session_minutes == D(60)
    assert patient.qualifying_management_minutes == 30
    assert patient.code_units["98980"] == D(1)
    assert patient.code_units["98981"] == D(0)
    assert patient.reference_reimbursement == D("54.11")
    assert patient.expected_management_collections == D("45.9935")
    assert result.code_reference_summaries["98980"].mean == D("54.11") * D(128)
    assert result.practitioner_collection_share + result.ccc_collection_share + result.alerta_collection_share == 1
    metrics = result.summaries
    assert metrics["ccc_share_receipts"].mean == metrics["management_collections"].mean * D(".25")
    assert metrics["fixed_fee_receipts"].mean == D(6400)
    assert metrics["ccc_receipts_difference"].mean == metrics["ccc_share_receipts"].mean - D(6400)
    assert metrics["required_share_exceeds_pool"].mean == 1
    assert metrics["fixed_fee_receipts_per_patient"].mean == D(50)
    assert metrics["ccc_share_receipts_per_patient"].mean == D("45.9935") * D(".25")


def test_zero_hour_and_zero_patient_denominators_are_unavailable():
    result = RunPcaAnalysisUseCase().execute(request(
        weekly_paid_hours=D(0), simulation_trials=2,
    ))
    assert result.summaries.get("ccc_share_receipts_per_paid_hour") is None
    assert result.summaries.get("fixed_fee_receipts_per_paid_hour") is None
    assert result.summaries.get("ccc_share_receipts_per_patient") is None
    assert result.summaries.get("fixed_fee_receipts_per_patient") is None
    assert result.summaries.get("required_ccc_share") is None
    assert result.summaries.get("required_share_exceeds_pool") is None


def test_cost_and_target_margin_fields_are_not_in_the_request_contract():
    request_fields = {field.name for field in fields(PcaAnalysisRequest)}
    assert not any("cost" in name or "margin" in name for name in request_fields)
    assert "number_of_pcas" not in request_fields
    assert "planned_active_rtm_patients" not in request_fields

