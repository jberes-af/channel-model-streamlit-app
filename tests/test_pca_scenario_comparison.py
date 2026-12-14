# tests/test_pca_scenario_comparison.py

from dataclasses import replace
from decimal import Decimal as D

import pytest

from src.application.use_cases.pca.compare_pca_scenarios_use_case import (
    ComparePcaScenariosUseCase,
)
from src.application.use_cases.pca.model_pca_device_service_scenario import (
    ModelPcaDeviceServiceScenario,
)
from src.application.use_cases.pca.pca_analysis_dtos import PcaAnalysisRequest
from src.application.use_cases.pca.pca_analysis_use_case import RunPcaAnalysisUseCase
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioAllocation,
    PcaScenarioComparisonRequest,
)
from src.infrastructure.config.app_config import CPT_CODE_PRICES
from src.infrastructure.config.app_config import PCA_SCENARIO_COMPARISON_SETTINGS


def _base_request(**changes) -> PcaAnalysisRequest:
    request = PcaAnalysisRequest(
        weekly_paid_hours=D(40), weeks_per_month=D(4),
        productive_time_fraction=D(".9"), coordination_time_fraction=D(".1"),
        minimum_sessions_per_patient_month=3, mode_sessions_per_patient_month=3,
        maximum_sessions_per_patient_month=3,
        minimum_minutes_per_session=D(20), mode_minutes_per_session=D(20),
        maximum_minutes_per_session=D(20), random_seed=2026, simulation_trials=5,
        bundled_fee_per_patient_month=D(50), pca_hourly_wage=D(30),
        practitioner_collection_share=D(".5"), ccc_collection_share=D(".25"),
        qualifying_management_time_share=D(".5"),
        management_service_eligibility=D(1),
        qualifying_live_interaction_eligibility=D(1),
        collection_realization=D(1),
        management_code_prices={code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")},
        include_device_service_scenario=True,
        device_day_band_weights=(D(".07"), D(".43"), D(".50")),
        device_service_eligibility=D(1),
        practitioner_device_collection_share=D(".5"),
        ccc_device_collection_share=D(".25"),
        device_code_prices={code: CPT_CODE_PRICES[code] for code in ("98985", "98977")},
    )
    return replace(request, **changes)


def _comparison_request(
    base: PcaAnalysisRequest,
    *,
    device_modes=("both",),
    management=(PcaScenarioAllocation(D(".5"), D(".25")),),
    device=(PcaScenarioAllocation(D(".5"), D(".25")),),
    weights=(D(".07"), D(".43"), D(".50")),
):
    return PcaScenarioComparisonRequest(
        base_request=base,
        session_count_modes=(base.mode_sessions_per_patient_month,),
        session_duration_modes=(base.mode_minutes_per_session,),
        device_mode_candidates=device_modes,
        management_allocations=management,
        device_allocations=device,
        device_day_band_weights=weights,
        device_service_eligibility=D(1),
        trials_per_scenario=base.simulation_trials,
        maximum_scenarios=20,
        fixed_fee_candidates=(D("20"), D("25"), D("30")),
        maximum_payment_arrangements=100,
        payment_benchmark_fee=D("50"),
    )


def test_aligned_scenario_reconciles_to_normal_model_run():
    base = _base_request(simulation_trials=500)
    primary = RunPcaAnalysisUseCase().execute(base)
    primary_device = ModelPcaDeviceServiceScenario().execute(
        _device_request(base, primary)
    )
    scenario = ComparePcaScenariosUseCase().execute(_comparison_request(base))
    result = scenario.scenarios[0]
    source = [trial for trial in primary_device.trials if trial.patients_admitted]
    expected = sum(
        (trial.combined_expected_collections / D(trial.patients_admitted) for trial in source),
        D(0),
    ) / D(len(source))
    assert result.valid_trial_count == primary.valid_trial_count
    assert result.mean_patients_served == primary.summaries["admitted_patients"].mean
    assert result.combined_collections_per_patient_mean == expected


def test_matching_mode_override_reconciles_every_trial_with_pca_analysis():
    base = _base_request(
        minimum_sessions_per_patient_month=1,
        mode_sessions_per_patient_month=4,
        maximum_sessions_per_patient_month=5,
        minimum_minutes_per_session=D("5"),
        mode_minutes_per_session=D("12"),
        maximum_minutes_per_session=D("20"),
        random_seed=2026,
        simulation_trials=500,
        bundled_fee_per_patient_month=D("25"),
        practitioner_collection_share=D(".50"),
        ccc_collection_share=D(".15"),
        include_device_service_scenario=True,
        device_day_band_weights=(D(".07"), D(".43"), D(".50")),
        device_service_eligibility=D("1"),
        practitioner_device_collection_share=D("0"),
        ccc_device_collection_share=D(".10"),
    )
    primary = RunPcaAnalysisUseCase().execute(base)
    primary_device = ModelPcaDeviceServiceScenario().execute(
        _device_request(base, primary)
    )

    class CapturingSimulator:
        def __init__(self):
            self.requests = []
            self.responses = []
            self.delegate = RunPcaAnalysisUseCase()

        def execute(self, request):
            self.requests.append(request)
            response = self.delegate.execute(request)
            self.responses.append(response)
            return response

    class CapturingDeviceService:
        def __init__(self):
            self.requests = []
            self.responses = []
            self.delegate = ModelPcaDeviceServiceScenario()

        def execute(self, request):
            self.requests.append(request)
            response = self.delegate.execute(request)
            self.responses.append(response)
            return response

    simulator = CapturingSimulator()
    device_service = CapturingDeviceService()
    request = replace(
        _comparison_request(
            base,
            device_modes=("on",),
            management=(PcaScenarioAllocation(D(".50"), D(".15")),),
            device=(PcaScenarioAllocation(D("0"), D(".10")),),
            weights=base.device_day_band_weights,
        ),
        session_count_modes=(4,),
        session_duration_modes=(D("10"), D("12")),
        fixed_fee_candidates=(D("25"),),
        trials_per_scenario=500,
        payment_benchmark_fee=D("50"),
    )
    comparison = ComparePcaScenariosUseCase(
        simulator=simulator,
        device_service=device_service,
    ).execute(request)
    arrangement = next(
        item for item in comparison.payment_comparison.arrangements
        if not item.is_benchmark
        and item.fixed_fee == D("25")
        and item.session_duration_mode == D("12")
    )

    assert D("12") in PCA_SCENARIO_COMPARISON_SETTINGS.session_duration_modes
    assert len(simulator.requests) == 2
    effective_by_mode = {
        request.mode_minutes_per_session: request
        for request in simulator.requests
    }
    effective = effective_by_mode[D("12")]
    assert (
        effective.minimum_sessions_per_patient_month,
        effective.mode_sessions_per_patient_month,
        effective.maximum_sessions_per_patient_month,
    ) == (1, 4, 5)
    assert (
        effective.minimum_minutes_per_session,
        effective.mode_minutes_per_session,
        effective.maximum_minutes_per_session,
    ) == (D("5"), D("12"), D("20"))
    response_by_mode = {
        request.mode_minutes_per_session: response
        for request, response in zip(
            simulator.requests, simulator.responses, strict=True
        )
    }
    assert response_by_mode[D("12")].management_trial_summaries == (
        primary.management_trial_summaries
    )
    assert any(
        response.trials == primary_device.trials
        for response in device_service.responses
    )
    assert arrangement.mean_sessions_per_patient_month == (
        primary.summaries["average_sessions_per_patient"].mean
    )
    assert arrangement.mean_minutes_per_session == (
        primary.summaries["average_minutes_per_session"].mean
    )
    assert arrangement.mean_total_patient_session_minutes_per_pca_month == (
        primary.summaries["used_minutes"].mean
    )
    primary_minutes_per_patient = sum(
        (
            trial.total_patient_session_minutes / D(trial.patients_admitted)
            for trial in primary.management_trial_summaries
            if trial.patients_admitted > 0
        ),
        D(0),
    ) / D(sum(
        trial.patients_admitted > 0
        for trial in primary.management_trial_summaries
    ))
    assert abs(
        arrangement.mean_patient_session_minutes_per_patient_month
        - primary_minutes_per_patient
    ) < D("1e-20")
    lower_mode = next(
        item for item in comparison.payment_comparison.arrangements
        if not item.is_benchmark
        and item.fixed_fee == D("25")
        and item.session_duration_mode == D("10")
    )
    assert lower_mode.session_duration_mode == D("10")
    assert (
        lower_mode.mean_patient_session_minutes_per_patient_month
        < arrangement.mean_patient_session_minutes_per_patient_month
    )

    primary_workload = {
        trial.trial_id: trial for trial in primary.management_trial_summaries
    }
    primary_device_by_id = {
        trial.trial_id: trial for trial in primary_device.trials
    }
    payment_by_id = {trial.trial_id: trial for trial in arrangement.trial_measures}
    assert len(payment_by_id) == primary.valid_trial_count == 500
    for trial_id, payment in payment_by_id.items():
        workload = primary_workload[trial_id]
        device = primary_device_by_id[trial_id]
        assert payment.patients_admitted == workload.patients_admitted
        assert payment.delivered_sessions == workload.delivered_sessions
        assert payment.total_patient_session_minutes == workload.total_patient_session_minutes
        assert payment.available_patient_session_minutes == (
            workload.available_patient_session_minutes
        )
        assert payment.management_collections == device.management_expected_collections
        assert payment.device_collections == device.device_expected_collections
        assert payment.practitioner_receipts == (
            device.management_practitioner_receipts
            + device.device_practitioner_receipts
        )
        assert payment.ccc_management_receipts == device.management_ccc_receipts
        assert payment.ccc_device_receipts == device.device_ccc_receipts
        assert payment.fixed_fee_payment == D("25") * payment.patients_admitted
        assert payment.pca_wage_expense == (
            base.weekly_paid_hours * base.weeks_per_month * base.pca_hourly_wage
        )
        assert payment.ccc_total_payment == (
            payment.ccc_management_receipts
            + payment.ccc_device_receipts
            + payment.fixed_fee_payment
        )
        assert payment.alerta_available_collections == (
            device.combined_expected_collections
            - payment.practitioner_receipts
            - payment.ccc_total_payment
        )


def _device_request(base, response):
    from src.application.use_cases.pca.pca_device_service_dtos import PcaDeviceServiceRequest

    return PcaDeviceServiceRequest(
        include_device_service_scenario=base.include_device_service_scenario,
        device_day_band_weights=base.device_day_band_weights,
        device_service_eligibility=base.device_service_eligibility,
        collection_realization=base.collection_realization,
        practitioner_device_collection_share=base.practitioner_device_collection_share,
        ccc_device_collection_share=base.ccc_device_collection_share,
        practitioner_management_collection_share=base.practitioner_collection_share,
        ccc_management_collection_share=base.ccc_collection_share,
        management_collection_factor=D(1),
        code_prices=base.device_code_prices,
        management_trials=response.management_trial_summaries,
    )


def test_split_changes_allocations_without_changing_workload_or_gross_collections():
    base = _base_request()
    candidates = (
        PcaScenarioAllocation(D(".5"), D(".25")),
        PcaScenarioAllocation(D(".6"), D(".2")),
    )
    comparison = ComparePcaScenariosUseCase().execute(
        _comparison_request(
            base,
            device_modes=("off",),
            management=candidates,
            device=(PcaScenarioAllocation(D("0"), D("0")),),
        )
    )
    first, second = comparison.scenarios
    assert first.mean_patients_served == second.mean_patients_served
    assert first.management_collections_per_patient_mean == second.management_collections_per_patient_mean
    assert first.combined_collections_per_patient_mean == second.combined_collections_per_patient_mean
    assert first.ccc_management_receipts_per_patient_mean != second.ccc_management_receipts_per_patient_mean


def test_off_variant_is_generated_once_and_matches_management_only():
    base = _base_request()
    allocations = (
        PcaScenarioAllocation(D(".5"), D(".25")),
        PcaScenarioAllocation(D(".4"), D(".3")),
    )
    request = _comparison_request(base, device_modes=("both",), management=allocations)
    use_case = ComparePcaScenariosUseCase()
    assert use_case.count_scenarios(request) == 4
    response = use_case.execute(request)
    off = [item for item in response.scenarios if item.device_monitoring == "Off"]
    assert len(off) == len(allocations)
    for item in off:
        assert item.ccc_device_receipts_per_patient_mean == D(0)
        assert item.device_collections_per_patient_mean == D(0)
        assert item.combined_collections_per_patient_mean == item.management_collections_per_patient_mean


def test_off_only_does_not_require_unused_device_allocations_and_is_repeatable():
    request = _comparison_request(
        _base_request(), device_modes=("off",), device=()
    )
    use_case = ComparePcaScenariosUseCase()
    assert use_case.execute(request) == use_case.execute(request)


@pytest.mark.parametrize(
    "changes",
    [
        {"device_day_band_weights": (D("-.1"), D(".5"), D(".6"))},
        {"device_day_band_weights": (D("NaN"), D("0"), D("0"))},
        {"device_day_band_weights": (D(".1"), D(".2"), D(".3"))},
    ],
)
def test_invalid_device_scenario_weights_are_rejected(changes):
    request = replace(_comparison_request(_base_request()), **changes)
    with pytest.raises(ValueError):
        ComparePcaScenariosUseCase().execute(request)


def test_zero_capacity_excludes_zero_patient_trials_from_fee_coverage():
    request = _comparison_request(
        _base_request(weekly_paid_hours=D(0)), device_modes=("off",), device=()
    )
    result = ComparePcaScenariosUseCase().execute(request).scenarios[0]
    assert result.valid_trial_count == 5
    assert result.zero_patient_trial_count == 5
    assert result.evaluable_trial_count == 0
    assert result.fee_coverage_fraction is None
    assert result.ccc_funding_per_patient_summary is None


def test_zero_fee_is_covered_without_dividing_by_the_fee():
    request = _comparison_request(
        _base_request(bundled_fee_per_patient_month=D(0)),
        device_modes=("off",),
        device=(),
    )
    result = ComparePcaScenariosUseCase().execute(request).scenarios[0]
    assert result.fee_coverage_fraction == D(1)
    assert result.fee_covered_trial_count == result.evaluable_trial_count


def test_candidate_mode_outside_current_distribution_bounds_is_rejected():
    request = replace(
        _comparison_request(_base_request()),
        session_count_modes=(4,),
    )
    with pytest.raises(ValueError, match="fall within current bounds"):
        ComparePcaScenariosUseCase().execute(request)


def test_fee_variants_pair_to_share_zero_benchmark_and_reuse_workload_trials():
    class CountingSimulator:
        def __init__(self):
            self.calls = 0
            self.delegate = RunPcaAnalysisUseCase()

        def execute(self, request):
            self.calls += 1
            return self.delegate.execute(request)

    simulator = CountingSimulator()
    request = _comparison_request(
        _base_request(simulation_trials=4),
        device_modes=("off",),
        management=(PcaScenarioAllocation(D(".5"), D(".1")),),
        device=(),
    )
    request = replace(
        request,
        fixed_fee_candidates=(D("20"), D("30")),
        maximum_payment_arrangements=10,
    )
    result = ComparePcaScenariosUseCase(simulator=simulator).execute(request)

    assert simulator.calls == 1
    payment = result.payment_comparison
    assert payment is not None
    assert payment.candidate_arrangement_count == 2
    assert payment.unique_benchmark_count == 1
    assert payment.total_distinct_arrangement_count == 3
    assert len(payment.arrangements) == 3
    benchmark = next(item for item in payment.arrangements if item.is_benchmark)
    assert benchmark.fixed_fee == D("50")
    assert benchmark.management_practitioner_share == D(".5")
    assert benchmark.management_ccc_share == D(0)
    assert benchmark.device_monitoring == "Off"
    assert benchmark.device_ccc_share == D(0)

    by_fee = {
        item.fixed_fee: item
        for item in payment.arrangements
        if not item.is_benchmark
    }
    lower = by_fee[D("20")]
    higher = by_fee[D("30")]
    assert lower.benchmark_id == higher.benchmark_id == benchmark.arrangement_id
    assert lower.ccc_management_receipts_per_patient_mean == higher.ccc_management_receipts_per_patient_mean
    assert lower.mean_patients_served == higher.mean_patients_served
    assert len(lower.trial_measures) == len(higher.trial_measures) == 4
    for lower_trial, higher_trial in zip(
        lower.trial_measures, higher.trial_measures, strict=True
    ):
        assert lower_trial.trial_id == higher_trial.trial_id
        assert higher_trial.ccc_total_payment_per_patient - lower_trial.ccc_total_payment_per_patient == D("10")
        assert higher_trial.alerta_available_per_patient - lower_trial.alerta_available_per_patient == D("-10")


def test_benchmarks_deduplicate_across_ccc_shares_and_candidate_match_is_single_row():
    base = _base_request(simulation_trials=2)
    allocations = (
        PcaScenarioAllocation(D(".5"), D("0")),
        PcaScenarioAllocation(D(".5"), D(".1")),
        PcaScenarioAllocation(D(".5"), D(".2")),
    )
    request = replace(
        _comparison_request(
            base,
            device_modes=("off",),
            management=allocations,
            device=(),
        ),
        fixed_fee_candidates=(D("20"), D("50")),
        maximum_payment_arrangements=20,
    )
    use_case = ComparePcaScenariosUseCase()
    assert use_case.count_payment_arrangements(request) == (6, 1, 6, 1)
    result = use_case.execute(request).payment_comparison
    assert result is not None
    assert result.candidate_arrangement_count == 6
    assert result.unique_benchmark_count == 1
    assert result.total_distinct_arrangement_count == 6
    assert sum(item.is_benchmark for item in result.arrangements) == 1
    assert sum(item.is_candidate_benchmark for item in result.arrangements) == 1


def test_benchmarks_preserve_and_deduplicate_management_and_device_practitioner_shares():
    request = _comparison_request(
        _base_request(simulation_trials=2),
        device_modes=("on",),
        management=(
            PcaScenarioAllocation(D(".5"), D(".1")),
            PcaScenarioAllocation(D(".6"), D(".1")),
        ),
        device=(
            PcaScenarioAllocation(D(".2"), D(".1")),
            PcaScenarioAllocation(D(".3"), D(".1")),
        ),
    )
    request = replace(
        request,
        fixed_fee_candidates=(D("20"),),
        maximum_payment_arrangements=20,
    )
    comparison = ComparePcaScenariosUseCase()
    assert comparison.count_scenarios(request) == 4
    assert comparison.count_payment_arrangements(request) == (4, 4, 8, 0)
    payment = comparison.execute(request).payment_comparison
    assert payment is not None
    benchmarks = [item for item in payment.arrangements if item.is_benchmark]
    assert len(benchmarks) == 4
    assert {
        (item.management_practitioner_share, item.device_practitioner_share)
        for item in benchmarks
    } == {
        (D(".5"), D(".2")),
        (D(".5"), D(".3")),
        (D(".6"), D(".2")),
        (D(".6"), D(".3")),
    }
    assert all(item.management_ccc_share == 0 for item in benchmarks)
    assert all(item.device_ccc_share == 0 for item in benchmarks)


def test_invalid_fee_candidates_and_arrangement_limit_are_rejected_before_simulation():
    base = _base_request(simulation_trials=1)
    request = _comparison_request(base, device_modes=("off",), device=())
    for fees in ((), (D("-1"),), (D("20"), D("20"))):
        with pytest.raises(ValueError):
            ComparePcaScenariosUseCase().count_scenarios(
                replace(request, fixed_fee_candidates=fees)
            )

    request = replace(request, maximum_payment_arrangements=1)
    simulator_calls = []

    class CountingSimulator:
        def execute(self, simulation_request):
            simulator_calls.append(simulation_request)
            return RunPcaAnalysisUseCase().execute(simulation_request)

    with pytest.raises(ValueError, match="Payment arrangement grid"):
        ComparePcaScenariosUseCase(simulator=CountingSimulator()).execute(request)
    assert simulator_calls == []
