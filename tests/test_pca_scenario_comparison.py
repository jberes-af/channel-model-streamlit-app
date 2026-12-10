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
