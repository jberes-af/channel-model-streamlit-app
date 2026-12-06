# tests/test_pca_device_service_scenario.py

from decimal import Decimal as D

import pytest

from src.application.use_cases.pca.model_pca_device_service_scenario import (
    ModelPcaDeviceServiceScenario,
)
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceServiceRequest,
    PcaManagementTrialSummary,
)


def _request(**changes) -> PcaDeviceServiceRequest:
    values = dict(
        include_device_service_scenario=True,
        device_day_band_weights=(D("0.07"), D("0.43"), D("0.50")),
        device_service_eligibility=D("0.8"),
        collection_realization=D("0.9"),
        practitioner_device_collection_share=D("0"),
        ccc_device_collection_share=D("0"),
        practitioner_management_collection_share=D("0.5"),
        ccc_management_collection_share=D("0.25"),
        management_collection_factor=D("0.9"),
        code_prices={"98985": D("51.44"), "98977": D("51.44")},
        management_trials=(
            PcaManagementTrialSummary(
                trial_id=1,
                patients_admitted=100,
                code_units={"98979": D(0), "98980": D(0), "98981": D(0)},
                code_reference_amounts={
                    "98979": D(0), "98980": D(0), "98981": D(0)
                },
                reference_amount=D(1000),
                expected_collections=D(900),
            ),
        ),
    )
    values.update(changes)
    return PcaDeviceServiceRequest(**values)


def test_device_bands_apply_once_and_expected_units_match_population_weights():
    result = ModelPcaDeviceServiceScenario().execute(_request())
    trial = result.trials[0]

    assert trial.device_code_units == {"98985": D(43), "98977": D(50)}
    assert trial.device_code_reference_amounts == {
        "98985": D("2211.92"),
        "98977": D("2572.00"),
    }
    # Eligibility is applied first, then collection realization, exactly once.
    assert trial.device_expected_collections == D("3444.4224")
    assert trial.device_eligible_reference_amount == D("3827.136")
    assert trial.device_alerta_receipts == trial.device_expected_collections
    assert trial.device_practitioner_receipts == 0
    assert trial.device_ccc_receipts == 0
    assert trial.device_alerta_receipts + trial.device_ccc_receipts + trial.device_practitioner_receipts == trial.device_expected_collections


def test_excluded_device_scenario_zeroes_device_component_and_preserves_management():
    result = ModelPcaDeviceServiceScenario().execute(
        _request(
            include_device_service_scenario=False,
            device_day_band_weights=(D(0), D(0), D(0)),
            device_service_eligibility=D(0),
            practitioner_device_collection_share=D("0"),
            ccc_device_collection_share=D("0"),
            code_prices={},
        )
    )
    trial = result.trials[0]

    assert result.alerta_device_collection_share == 0
    assert trial.device_code_units == {"98985": D(0), "98977": D(0)}
    assert trial.device_code_reference_amounts == {"98985": D(0), "98977": D(0)}
    assert trial.device_code_collections == {"98985": D(0), "98977": D(0)}
    assert trial.device_reference_amount == 0
    assert trial.device_expected_collections == 0
    assert trial.device_practitioner_receipts == 0
    assert trial.device_ccc_receipts == 0
    assert trial.device_alerta_receipts == 0
    assert trial.combined_reference_amount == trial.management_reference_amount
    assert trial.combined_expected_collections == trial.management_expected_collections
    assert trial.combined_practitioner_receipts == trial.management_practitioner_receipts
    assert trial.combined_ccc_receipts == trial.management_ccc_receipts
    assert trial.combined_alerta_receipts == trial.management_alerta_receipts


@pytest.mark.parametrize(
    ("weights", "expected_98985", "expected_98977"),
    [
        ((D(1), D(0), D(0)), D(0), D(0)),
        ((D(0), D(1), D(0)), D(100), D(0)),
        ((D(0), D(0), D(1)), D(0), D(100)),
    ],
)
def test_mutually_exclusive_day_bands_select_only_their_supported_code(
    weights, expected_98985, expected_98977
):
    result = ModelPcaDeviceServiceScenario().execute(
        _request(device_day_band_weights=weights)
    )
    units = result.trials[0].device_code_units
    assert units["98985"] == expected_98985
    assert units["98977"] == expected_98977


def test_invalid_weights_and_overallocated_device_shares_are_rejected():
    service = ModelPcaDeviceServiceScenario()
    with pytest.raises(ValueError, match="sum to 1"):
        service.execute(
            _request(device_day_band_weights=(D("0.1"), D("0.5"), D("0.5")))
        )
    with pytest.raises(ValueError, match="cannot exceed 100%"):
        service.execute(
            _request(
                practitioner_device_collection_share=D("0.7"),
                ccc_device_collection_share=D("0.4"),
            )
        )


@pytest.mark.parametrize(
    "weights",
    [
        (D("-0.1"), D("0.6"), D("0.5")),
        (D("NaN"), D("0.5"), D("0.5")),
        (D("0.1"), D("0.5"), D("0.5")),
    ],
)
def test_included_mode_rejects_negative_nonfinite_or_unbalanced_weights(weights):
    with pytest.raises(ValueError):
        ModelPcaDeviceServiceScenario().execute(
            _request(device_day_band_weights=weights)
        )


@pytest.mark.parametrize(
    "changes",
    [
        {"device_day_band_weights": (D("0.1"), D("0.4"), D("0.5"))},
        {"device_service_eligibility": D("0.5")},
        {"practitioner_device_collection_share": D("0.5")},
    ],
)
def test_excluded_mode_rejects_nonzero_device_only_inputs(changes):
    excluded = {
        "include_device_service_scenario": False,
        "device_day_band_weights": (D(0), D(0), D(0)),
        "device_service_eligibility": D(0),
        "practitioner_device_collection_share": D(0),
        "ccc_device_collection_share": D(0),
        "code_prices": {},
    }
    excluded.update(changes)
    with pytest.raises(ValueError, match="Excluded device-service scenario"):
        ModelPcaDeviceServiceScenario().execute(_request(**excluded))


def test_zero_practitioner_and_ccc_device_shares_leave_all_device_receipts_to_alerta():
    result = ModelPcaDeviceServiceScenario().execute(
        _request(
            practitioner_device_collection_share=D(0),
            ccc_device_collection_share=D(0),
        )
    )
    assert result.alerta_device_collection_share == D(1)

