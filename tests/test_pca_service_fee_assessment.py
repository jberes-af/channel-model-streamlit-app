# tests/test_pca_service_fee_assessment.py

from decimal import Decimal as D

import pytest

from src.application.use_cases.pca.assess_pca_service_fee_use_case import (
    AssessPcaServiceFeeUseCase,
)
from src.application.use_cases.pca.pca_service_fee_dtos import (
    PcaServiceFeeAssessmentRequest,
    PcaServiceFeeTrialSource,
)
from src.interface_adapters.presenters.pca_service_fee_csv_exporter import (
    build_pca_service_fee_csv,
)


def source(
    trial_id: int = 1,
    patients: int = 128,
    hours: str = "160",
    collections: str = "10000",
    practitioner_share: str = "0.5",
) -> PcaServiceFeeTrialSource:
    return PcaServiceFeeTrialSource(
        trial_id=trial_id,
        patients_admitted=patients,
        paid_pca_hours=D(hours),
        expected_management_collections=D(collections),
        practitioner_share=D(practitioner_share),
        zero_workload_admitted_patients=0,
    )


def request(
    trials: tuple[PcaServiceFeeTrialSource, ...],
    *,
    burden: D | None = D(0),
    variable: D | None = D(0),
    fixed: D | None = D(0),
    target: D = D("0.2"),
    proposed: D = D(50),
    af_cost: D | None = D(0),
    af_contribution: D | None = D(0),
) -> PcaServiceFeeAssessmentRequest:
    return PcaServiceFeeAssessmentRequest(
        source_simulation_id=3,
        source_simulation_random_seed=2026,
        source_simulation_requested_trial_count=len(trials),
        source_simulation_valid_trial_count=len(trials),
        source_simulation_incomplete_trial_count=0,
        source_simulation_fee_benchmark=D(50),
        source_trials=trials,
        pca_hourly_wage=D(30),
        labor_burden_fraction=burden,
        other_ccc_variable_cost_per_patient=variable,
        other_ccc_fixed_monthly_cost=fixed,
        ccc_target_margin=target,
        proposed_ccc_fee_per_patient=proposed,
        alerta_delivery_cost_per_patient=af_cost,
        alerta_required_contribution_per_patient=af_contribution,
    )


def test_fixed_example_uses_paid_hours_and_exact_decimal_fee_math():
    result = AssessPcaServiceFeeUseCase().execute(request((source(),)))
    trial = result.trial_assessments[0]
    assert trial.wage_expense == D(4800)
    assert trial.wage_only_cost_per_patient == D("37.5")
    assert trial.proposed_fee_minus_wage_only_cost_per_patient == D("12.5")
    assert trial.proposed_fee_receipts == D(6400)
    assert trial.proposed_fee_receipts_per_paid_hour == D(40)
    assert trial.receipts_after_wages == D(1600)
    assert trial.ccc_cost_per_patient == D("37.5")
    assert trial.cost_supported_fee == D("46.875")
    assert trial.proposed_fee_minus_cost_supported_fee == D("3.125")
    assert trial.alerta_affordable_fee == D("39.0625")
    assert trial.proposed_fee_minus_alerta_affordable_fee == D("10.9375")
    assert trial.ccc_contribution == D(1600)
    assert trial.ccc_contribution_margin == D("0.25")


def test_unknown_costs_leave_wage_only_results_without_profitability_claim():
    result = AssessPcaServiceFeeUseCase().execute(
        request((source(),), burden=None, variable=None, fixed=None)
    )
    trial = result.trial_assessments[0]
    assert trial.wage_only_cost_per_patient == D("37.5")
    assert trial.ccc_total_cost is None
    assert trial.cost_supported_fee is None
    assert trial.ccc_contribution is None
    assert result.ccc_cost_coverage_percentage is None
    assert result.ccc_target_margin_percentage is None


def test_per_trial_patient_counts_and_summaries_preserve_trial_relationships():
    result = AssessPcaServiceFeeUseCase().execute(request((
        source(1, 100, "100", "10000"),
        source(2, 200, "200", "20000"),
    )))
    assert [item.wage_only_cost_per_patient for item in result.trial_assessments] == [
        D(30), D(30)
    ]
    assert result.metric_summaries["wage_only_cost_per_patient"].sample_count == 2
    assert result.trial_assessments[0].proposed_fee_receipts == D(5000)
    assert result.trial_assessments[1].proposed_fee_receipts == D(10000)


def test_zero_denominators_100_percent_margin_and_negative_af_ceiling():
    result = AssessPcaServiceFeeUseCase().execute(request((
        source(1, 0, "0", "0"),
        source(2, 5, "0", "0"),
    ), target=D(1), af_cost=D(10), af_contribution=D(5)))
    first, second = result.trial_assessments
    assert first.wage_only_cost_per_patient is None
    assert first.proposed_fee_receipts_per_paid_hour is None
    assert second.wage_only_cost_per_patient == D(0)
    assert second.cost_supported_fee is None
    assert second.ccc_contribution_margin == D(1)
    assert second.alerta_affordable_fee == D(-15)
    assert second.alerta_residual_after_proposed_fee == D(-60)
    assert result.undefined_denominator_counts["wage_only_cost_per_patient"] == 1


def test_frequencies_use_each_trials_own_cost_and_affordability():
    result = AssessPcaServiceFeeUseCase().execute(request((
        source(1, 128, "160", "20000"),
        source(2, 128, "320", "1000"),
    ), af_cost=D(20), af_contribution=D(5)))
    assert result.ccc_cost_coverage_percentage == D("0.5")
    assert result.ccc_target_margin_percentage == D("0.5")
    assert result.alerta_contribution_percentage == D("0.5")
    assert result.both_parties_requirements_percentage == D("0.5")
    assert result.cost_supported_fee_within_alerta_ceiling_percentage == D("0.5")


def test_invalid_margin_and_nonfinite_trial_inputs_are_rejected():
    with pytest.raises(ValueError, match="CCC target margin"):
        AssessPcaServiceFeeUseCase().execute(request((source(),), target=D("1.01")))
    invalid_share = PcaServiceFeeTrialSource(
        trial_id=1,
        patients_admitted=1,
        paid_pca_hours=D(1),
        expected_management_collections=D(100),
        practitioner_share=D("1.01"),
        zero_workload_admitted_patients=0,
    )
    with pytest.raises(ValueError, match="Practitioner share"):
        AssessPcaServiceFeeUseCase().execute(request((invalid_share,)))
    invalid = source()
    invalid = PcaServiceFeeTrialSource(
        trial_id=invalid.trial_id,
        patients_admitted=invalid.patients_admitted,
        paid_pca_hours=D("NaN"),
        expected_management_collections=invalid.expected_management_collections,
        practitioner_share=invalid.practitioner_share,
        zero_workload_admitted_patients=0,
    )
    with pytest.raises(ValueError, match="Paid PCA hours"):
        AssessPcaServiceFeeUseCase().execute(request((invalid,)))


def test_zero_fee_and_zero_receipts_keep_margin_undefined_not_infinite():
    result = AssessPcaServiceFeeUseCase().execute(
        request((source(1, 1, "1", "0"),), proposed=D(0))
    )
    trial = result.trial_assessments[0]
    assert trial.proposed_fee_receipts == D(0)
    assert trial.receipts_after_wages == D(-30)
    assert trial.ccc_contribution_margin is None
    assert result.ccc_target_margin_percentage is None
    assert result.undefined_denominator_counts["ccc_contribution_margin"] == 1


def test_csv_contains_trial_values_assumptions_and_status_fields():
    result = AssessPcaServiceFeeUseCase().execute(
        request((source(),), burden=None, variable=None, fixed=None)
    )
    csv_text = build_pca_service_fee_csv(result)
    assert "source_simulation_id,trial_id,patients_admitted" in csv_text
    assert "3,1,128,160" in csv_text
    assert "additional CCC costs not fully estimated" in csv_text
