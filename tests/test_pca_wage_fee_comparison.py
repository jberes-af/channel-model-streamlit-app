# tests/test_pca_wage_fee_comparison.py

from decimal import Decimal as D
from csv import DictReader
from io import StringIO

import pytest

from src.application.use_cases.pca.compare_pca_wage_and_fee_use_case import (
    ComparePcaWageAndFeeUseCase,
)
from src.application.use_cases.pca.pca_service_fee_dtos import PcaServiceFeeTrialSource
from src.application.use_cases.pca.pca_wage_fee_dtos import PcaWageFeeComparisonRequest
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceServiceRequest,
    PcaManagementTrialSummary,
)
from src.application.use_cases.pca.model_pca_device_service_scenario import (
    ModelPcaDeviceServiceScenario,
)
from src.interface_adapters.controllers.pca_analysis_controller import PcaAnalysisController
from src.gui.streamlit.screens.pca_model.results.pca_wage_fee_csv import pca_wage_fee_csv


def trial(
    trial_id: int,
    *,
    patients: int = 128,
    hours: str = "160",
    collections: str = "1000",
    practitioner_share: str = "0.5",
    zero_workload: int = 0,
) -> PcaServiceFeeTrialSource:
    return PcaServiceFeeTrialSource(
        trial_id=trial_id,
        patients_admitted=patients,
        paid_pca_hours=D(hours),
        expected_management_collections=D(collections),
        practitioner_share=D(practitioner_share),
        zero_workload_admitted_patients=zero_workload,
    )


def request(*trials: PcaServiceFeeTrialSource, incomplete: int = 0, fee: str = "50"):
    return PcaWageFeeComparisonRequest(
        source_simulation_id=4,
        random_seed=2026,
        requested_trial_count=len(trials) + incomplete,
        valid_trial_count=len(trials),
        incomplete_trial_count=incomplete,
        pca_hourly_wage=D(30),
        proposed_ccc_fee_per_patient_month=D(fee),
        trials=tuple(trials),
        device_trial_results=tuple(_device_trial(item) for item in trials),
    )


def _device_trial(source):
    management = PcaManagementTrialSummary(
        trial_id=source.trial_id,
        patients_admitted=source.patients_admitted,
        code_units={code: D(0) for code in ("98979", "98980", "98981")},
        code_reference_amounts={code: D(0) for code in ("98979", "98980", "98981")},
        reference_amount=D(0),
        expected_collections=source.expected_management_collections,
    )
    return ModelPcaDeviceServiceScenario().execute(PcaDeviceServiceRequest(
        include_device_service_scenario=False,
        device_day_band_weights=(D(0), D(0), D(0)),
        device_service_eligibility=D(0),
        collection_realization=D(1),
        practitioner_device_collection_share=D(0),
        ccc_device_collection_share=D(0),
        practitioner_management_collection_share=source.practitioner_share,
        ccc_management_collection_share=D(0),
        management_collection_factor=D(1),
        code_prices={"98985": D(0), "98977": D(0)},
        management_trials=(management,),
    )).trials[0]


def test_fixed_example_and_dollar_precision():
    result = ComparePcaWageAndFeeUseCase().execute(request(
        trial(1, patients=128, collections="10000")
    ))
    item = result.trial_comparisons[0]
    assert item.wage_expense == D(4800)
    assert item.wage_cost_per_patient == D("37.5")
    assert item.proposed_fee_receipts == D(6400)
    assert item.fee_minus_wage_cost_per_patient == D("12.5")
    assert item.ccc_receipts_per_paid_hour == D(40)
    assert item.receipts_after_wages == D(1600)


def test_trial_patient_ratios_and_post_practitioner_shortfall_are_individual():
    result = ComparePcaWageAndFeeUseCase().execute(request(
        trial(1, patients=100, hours="100", collections="2798"),
        trial(2, patients=200, hours="200", collections="2798"),
    ))
    first, second = result.trial_comparisons
    assert first.wage_cost_per_patient == D(30)
    assert second.wage_cost_per_patient == D(30)
    assert first.pool_per_patient == D("13.99")
    assert first.collections_remaining_after_fee_per_patient == D("-36.01")
    assert first.fee_covered_by_post_practitioner_pool is False
    assert first.device_expected_collections == 0
    assert first.combined_expected_collections == (
        first.expected_management_collections + first.device_expected_collections
    )
    assert first.combined_practitioner_receipts == (
        first.management_practitioner_receipts + first.device_practitioner_receipts
    )
    assert result.summaries["pool_per_patient"].sample_count == 2
    assert result.zero_patient_trial_count == 0


def test_trial_csv_keeps_management_device_and_combined_receipts_distinct():
    response = ComparePcaWageAndFeeUseCase().execute(
        request(trial(1, patients=10, collections="1000"))
    )
    row = next(DictReader(StringIO(pca_wage_fee_csv(response))))
    assert D(row["expected_management_collections"]) == D(1000)
    assert D(row["device_expected_collections"]) == 0
    assert D(row["combined_expected_collections"]) == D(1000)
    assert D(row["combined_practitioner_receipts"]) == D(500)
    assert D(row["combined_ccc_receipts"]) == D(0)


def test_zero_denominators_and_incomplete_trials_are_reported():
    result = ComparePcaWageAndFeeUseCase().execute(request(
        trial(1, patients=0, hours="0", collections="0"),
        trial(2, patients=2, hours="0", collections="0", zero_workload=2),
        incomplete=3,
    ))
    assert result.valid_trial_count == 2
    assert result.incomplete_trial_count == 3
    assert result.zero_patient_trial_count == 1
    assert result.zero_workload_admitted_patient_total == 2
    assert result.undefined_denominator_counts["patient_based"] == 1
    assert result.undefined_denominator_counts["paid_hour"] == 2
    assert result.trial_comparisons[0].wage_cost_per_patient is None
    assert result.trial_comparisons[1].ccc_receipts_per_paid_hour is None


def test_empty_valid_trial_set_is_supported_and_inconsistent_counts_rejected():
    empty = ComparePcaWageAndFeeUseCase().execute(request(incomplete=5))
    assert empty.trial_comparisons == ()
    assert empty.valid_trial_count == 0
    assert empty.incomplete_trial_count == 5
    assert empty.summaries == {}

    invalid = request(trial(1))
    invalid = PcaWageFeeComparisonRequest(
        **{**invalid.__dict__, "valid_trial_count": 0}
    )
    with pytest.raises(ValueError, match="does not match"):
        ComparePcaWageAndFeeUseCase().execute(invalid)

    with pytest.raises(ValueError, match="finite, nonnegative"):
        ComparePcaWageAndFeeUseCase().execute(
            PcaWageFeeComparisonRequest(
                **{**request(trial(1)).__dict__, "pca_hourly_wage": D("NaN")}
            )
        )


def test_failed_comparison_does_not_publish_a_new_simulation_response():
    simulated_response = object()

    class Simulation:
        def __init__(self):
            self.calls = 0

        def execute(self, submitted):
            self.calls += 1
            return simulated_response

    class Comparison:
        def calculate(self, *_args):
            raise ValueError("pca_comparison rejected")

    class Presenter:
        def __init__(self):
            self.responses = []

        def present(self, response, _comparison):
            self.responses.append(response)

    simulation = Simulation()
    presenter = Presenter()
    class DeviceController:
        def calculate(self, *_args):
            raise ValueError("pca_comparison rejected")

    controller = PcaAnalysisController(
        simulation, presenter, {}, {}, DeviceController(), Comparison(), object()
    )
    with pytest.raises(ValueError, match="pca_comparison rejected"):
        controller.calculate(object(), 5)
    assert simulation.calls == 1
    assert presenter.responses == []
