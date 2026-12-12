# tests/test_pca_collection_splits.py

from decimal import Decimal as D

import pytest

from src.application.use_cases.pca.calculate_pca_collection_splits_use_case import (
    CalculatePcaCollectionSplitsUseCase,
)
from src.application.use_cases.pca.pca_collection_splits_dtos import (
    PcaCollectionSplitsRequest,
)
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceTrialResult,
    PcaManagementTrialSummary,
)


def _management_trial(
    *,
    trial_id: int = 1,
    patients: int = 100,
    collections: D = D("10000"),
) -> PcaManagementTrialSummary:
    return PcaManagementTrialSummary(
        trial_id=trial_id,
        patients_admitted=patients,
        code_units={},
        code_reference_amounts={},
        reference_amount=collections,
        expected_collections=collections,
    )


def _device_trial(
    *,
    trial_id: int = 1,
    patients: int = 100,
    management: D = D("10000"),
    device: D = D("5000"),
    management_practitioner: D = D("5000"),
    management_ccc: D = D("2500"),
    device_practitioner: D = D("0"),
    device_ccc: D = D("1250"),
) -> PcaDeviceTrialResult:
    management_alerta = management - management_practitioner - management_ccc
    device_alerta = device - device_practitioner - device_ccc
    return PcaDeviceTrialResult(
        trial_id=trial_id,
        patients_admitted=patients,
        management_code_units={},
        management_code_reference_amounts={},
        management_code_collections={},
        management_reference_amount=management,
        management_expected_collections=management,
        management_practitioner_receipts=management_practitioner,
        management_ccc_receipts=management_ccc,
        management_alerta_receipts=management_alerta,
        management_post_practitioner_pool=management - management_practitioner,
        management_post_practitioner_pool_per_patient=(
            (management - management_practitioner) / D(patients)
            if patients else None
        ),
        device_code_units={},
        device_code_reference_amounts={},
        device_code_collections={},
        device_reference_amount=device,
        device_eligible_reference_amount=device,
        device_expected_collections=device,
        device_practitioner_receipts=device_practitioner,
        device_ccc_receipts=device_ccc,
        device_alerta_receipts=device_alerta,
        device_post_practitioner_pool=device - device_practitioner,
        device_post_practitioner_pool_per_patient=(
            (device - device_practitioner) / D(patients)
            if patients else None
        ),
        combined_reference_amount=management + device,
        combined_expected_collections=management + device,
        combined_practitioner_receipts=(
            management_practitioner + device_practitioner
        ),
        combined_ccc_receipts=management_ccc + device_ccc,
        combined_alerta_receipts=management_alerta + device_alerta,
        combined_post_practitioner_pool=(
            management + device - management_practitioner - device_practitioner
        ),
        combined_post_practitioner_pool_per_patient=(
            (management + device - management_practitioner - device_practitioner)
            / D(patients) if patients else None
        ),
    )


def _request(
    *,
    fee: D = D("10"),
    management_trials: tuple[PcaManagementTrialSummary, ...] | None = None,
    device_trials: tuple[PcaDeviceTrialResult, ...] | None = None,
    valid: int = 1,
    incomplete: int = 0,
    requested: int = 1,
    include_device: bool = True,
) -> PcaCollectionSplitsRequest:
    return PcaCollectionSplitsRequest(
        source_simulation_id=9,
        random_seed=21,
        requested_trial_count=requested,
        valid_trial_count=valid,
        incomplete_trial_count=incomplete,
        include_device_service_scenario=include_device,
        fixed_ccc_fee_per_patient_month=fee,
        management_trials=management_trials or (_management_trial(),),
        device_trials=device_trials or (_device_trial(),),
    )


def test_fixed_fee_adds_to_both_component_percentage_allocations():
    result = CalculatePcaCollectionSplitsUseCase().execute(_request())
    per_patient = result.trials[0].per_patient
    assert per_patient is not None
    assert per_patient.management_collections == D("100")
    assert per_patient.device_collections == D("50")
    assert per_patient.practitioner_receipts == D("50")
    assert per_patient.post_practitioner_pool == D("100")
    assert per_patient.ccc_management_percentage_receipts == D("25")
    assert per_patient.ccc_device_percentage_receipts == D("12.5")
    assert per_patient.ccc_variable_receipts == D("37.5")
    assert per_patient.fixed_ccc_fee == D("10")
    assert per_patient.ccc_total_payment == D("47.5")
    assert per_patient.alerta_available_collections == D("52.5")
    assert result.trials[0].reconciliation_difference == D("0")
    assert (
        per_patient.fixed_fee_as_post_practitioner_pool_percentage
        == D("0.1")
    )


def test_canonical_50_fee_reconciles_unrounded_component_trial_receipts():
    management = _management_trial(patients=100, collections=D("10000"))
    device = _device_trial(
        patients=100,
        management=D("10000"),
        device=D("6376"),
        management_practitioner=D("5000"),
        management_ccc=D("2898"),
        device_practitioner=D("3188"),
        device_ccc=D("0"),
    )
    response = CalculatePcaCollectionSplitsUseCase().execute(_request(
        fee=D("50"),
        management_trials=(management,),
        device_trials=(device,),
    ))

    per_patient = response.per_patient_summaries
    assert per_patient["ccc_variable_receipts"].mean == D("28.98")
    assert per_patient["fixed_ccc_fee"].mean == D("50")
    assert per_patient["ccc_total_payment"].mean == D("78.98")
    assert per_patient["alerta_available_collections"].mean == D("2.90")


def test_zero_fee_reconciles_to_existing_allocations_and_negative_balance_is_retained():
    use_case = CalculatePcaCollectionSplitsUseCase()
    percentage_only = use_case.execute(_request(fee=D("0"))).trials[0]
    assert percentage_only.ccc_total_payment == D("3750")
    assert percentage_only.alerta_available_collections == (
        percentage_only.alerta_percentage_receipts
    )

    shortfall = use_case.execute(_request(fee=D("70"))).trials[0].per_patient
    assert shortfall is not None
    assert shortfall.alerta_available_collections == D("-7.5")


def test_canonical_fixed_fee_increase_shifts_ccc_and_alerta_by_same_amount():
    use_case = CalculatePcaCollectionSplitsUseCase()
    fee_50 = use_case.execute(_request(fee=D("50"))).trials[0].per_patient
    fee_60 = use_case.execute(_request(fee=D("60"))).trials[0].per_patient
    assert fee_50 is not None and fee_60 is not None
    assert fee_60.ccc_total_payment - fee_50.ccc_total_payment == D("10")
    assert fee_60.alerta_available_collections - fee_50.alerta_available_collections == D("-10")


def test_device_off_preserves_management_and_fixed_fee_results():
    management = _management_trial()
    device = _device_trial(
        device=D("0"), device_practitioner=D("0"), device_ccc=D("0")
    )
    result = CalculatePcaCollectionSplitsUseCase().execute(_request(
        management_trials=(management,),
        device_trials=(device,),
        include_device=False,
    ))
    per_patient = result.trials[0].per_patient
    assert per_patient is not None
    assert per_patient.device_collections == D("0")
    assert per_patient.ccc_device_percentage_receipts == D("0")
    assert per_patient.fixed_ccc_fee == D("10")
    assert per_patient.alerta_available_collections == D("15")


def test_zero_collection_patients_still_receive_fixed_fee_and_zero_pool_is_excluded_from_ratio():
    management = _management_trial(collections=D("0"))
    device = _device_trial(
        management=D("0"),
        device=D("0"),
        management_practitioner=D("0"),
        management_ccc=D("0"),
        device_practitioner=D("0"),
        device_ccc=D("0"),
    )
    result = CalculatePcaCollectionSplitsUseCase().execute(_request(
        management_trials=(management,), device_trials=(device,),
    ))
    per_patient = result.trials[0].per_patient
    assert per_patient is not None
    assert per_patient.fixed_ccc_fee == D("10")
    assert per_patient.ccc_total_payment == D("10")
    assert per_patient.alerta_available_collections == D("-10")
    assert result.fixed_fee_pool_ratio_summary is None
    assert result.fixed_fee_pool_ratio_excluded_trial_count == 1


def test_zero_patient_monthly_amounts_are_kept_but_omitted_from_per_patient_summaries():
    zero_management = _management_trial(
        trial_id=4, patients=0, collections=D("20"),
    )
    zero_device = _device_trial(
        trial_id=4, patients=0, management=D("20"), device=D("6"),
        management_practitioner=D("10"), management_ccc=D("5"),
        device_practitioner=D("0"), device_ccc=D("2"),
    )
    positive_management = _management_trial(trial_id=8)
    positive_device = _device_trial(trial_id=8)
    result = CalculatePcaCollectionSplitsUseCase().execute(_request(
        management_trials=(zero_management, positive_management),
        device_trials=(zero_device, positive_device),
        valid=2,
        incomplete=1,
        requested=3,
    ))

    assert result.zero_patient_trial_count == 1
    assert result.incomplete_trial_count == 1
    assert result.trials[0].trial_id == 4
    assert result.trials[0].combined_collections == D("26")
    assert result.trials[0].per_patient is None
    assert result.per_patient_summaries["combined_collections"].sample_count == 1


def test_trial_identity_and_invalid_canonical_fee_are_rejected():
    with pytest.raises(ValueError, match="matching trial IDs"):
        CalculatePcaCollectionSplitsUseCase().execute(_request(
            management_trials=(_management_trial(trial_id=1),),
            device_trials=(_device_trial(trial_id=2),),
        ))
    for invalid in (D("-1"), D("NaN"), D("Infinity")):
        with pytest.raises(ValueError, match="finite and nonnegative"):
            CalculatePcaCollectionSplitsUseCase().execute(_request(fee=invalid))
