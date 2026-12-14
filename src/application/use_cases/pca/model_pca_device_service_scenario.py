# src/application/use_cases/pca_model/model_pca_device_service_scenario.py

from decimal import Decimal
from types import MappingProxyType

from src.application.use_cases.pca.pca_analysis_use_case import (
    summarize_simulation_values,
)
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceServiceRequest,
    PcaDeviceServiceResponse,
    PcaDeviceTrialResult,
    PcaManagementTrialSummary,
)

ZERO = Decimal("0")
ONE = Decimal("1")
MANAGEMENT_CODES = ("98979", "98980", "98981")
DEVICE_CODES = ("98985", "98977")
ALL_CODES = MANAGEMENT_CODES + DEVICE_CODES


class ModelPcaDeviceServiceScenario:
    """Apply population-level device-day weights to existing PCA trial results."""

    def execute(self, request: PcaDeviceServiceRequest) -> PcaDeviceServiceResponse:
        _validate(request)
        device_practitioner_share = (
            request.practitioner_device_collection_share
            if request.include_device_service_scenario else ZERO
        )
        device_ccc_share = (
            request.ccc_device_collection_share
            if request.include_device_service_scenario else ZERO
        )
        device_alerta_share = (
            ONE - device_practitioner_share - device_ccc_share
            if request.include_device_service_scenario else ZERO
        )

        trial_results = tuple(
            _model_trial(
                trial,
                request=request,
                device_practitioner_share=device_practitioner_share,
                device_ccc_share=device_ccc_share,
                device_alerta_share=device_alerta_share,
            )
            for trial in request.management_trials
        )
        metric_values: dict[str, list[Decimal]] = {}
        code_units: dict[str, list[Decimal]] = {code: [] for code in ALL_CODES}
        code_reference: dict[str, list[Decimal]] = {code: [] for code in ALL_CODES}
        code_collections: dict[str, list[Decimal]] = {code: [] for code in ALL_CODES}

        for trial in trial_results:
            _validate_trial_result(trial, request.include_device_service_scenario)
            _record(metric_values, "management_reference_amount", trial.management_reference_amount)
            _record(metric_values, "management_expected_collections", trial.management_expected_collections)
            _record(metric_values, "management_practitioner_receipts", trial.management_practitioner_receipts)
            _record(metric_values, "management_ccc_receipts", trial.management_ccc_receipts)
            _record(metric_values, "management_alerta_receipts", trial.management_alerta_receipts)
            _record(metric_values, "management_post_practitioner_pool", trial.management_post_practitioner_pool)
            _record_optional(metric_values, "management_post_practitioner_pool_per_patient", trial.management_post_practitioner_pool_per_patient)
            _record(metric_values, "device_reference_amount", trial.device_reference_amount)
            _record(metric_values, "device_expected_collections", trial.device_expected_collections)
            _record(metric_values, "device_practitioner_receipts", trial.device_practitioner_receipts)
            _record(metric_values, "device_ccc_receipts", trial.device_ccc_receipts)
            _record(metric_values, "device_alerta_receipts", trial.device_alerta_receipts)
            _record(metric_values, "device_post_practitioner_pool", trial.device_post_practitioner_pool)
            _record_optional(metric_values, "device_post_practitioner_pool_per_patient", trial.device_post_practitioner_pool_per_patient)
            _record(metric_values, "combined_reference_amount", trial.combined_reference_amount)
            _record(metric_values, "combined_expected_collections", trial.combined_expected_collections)
            _record(metric_values, "combined_practitioner_receipts", trial.combined_practitioner_receipts)
            _record(metric_values, "combined_ccc_receipts", trial.combined_ccc_receipts)
            _record(metric_values, "combined_alerta_receipts", trial.combined_alerta_receipts)
            _record(metric_values, "combined_post_practitioner_pool", trial.combined_post_practitioner_pool)
            _record_optional(metric_values, "combined_post_practitioner_pool_per_patient", trial.combined_post_practitioner_pool_per_patient)
            for code in MANAGEMENT_CODES:
                code_units[code].append(trial.management_code_units[code])
                code_reference[code].append(trial.management_code_reference_amounts[code])
                code_collections[code].append(trial.management_code_collections[code])
            for code in DEVICE_CODES:
                code_units[code].append(trial.device_code_units[code])
                code_reference[code].append(trial.device_code_reference_amounts[code])
                code_collections[code].append(trial.device_code_collections[code])

        return PcaDeviceServiceResponse(
            include_device_service_scenario=request.include_device_service_scenario,
            device_day_band_weights=request.device_day_band_weights,
            device_service_eligibility=request.device_service_eligibility,
            practitioner_device_collection_share=device_practitioner_share,
            ccc_device_collection_share=device_ccc_share,
            alerta_device_collection_share=device_alerta_share,
            trials=trial_results,
            summaries=_summaries(metric_values),
            code_unit_summaries=_summaries(code_units),
            code_reference_summaries=_summaries(code_reference),
            code_collection_summaries=_summaries(code_collections),
        )


def _model_trial(
    trial: PcaManagementTrialSummary,
    *,
    request: PcaDeviceServiceRequest,
    device_practitioner_share: Decimal,
    device_ccc_share: Decimal,
    device_alerta_share: Decimal,
) -> PcaDeviceTrialResult:
    management_practitioner = (
        trial.expected_collections * request.practitioner_management_collection_share
    )
    management_ccc = trial.expected_collections * request.ccc_management_collection_share
    management_alerta = trial.expected_collections - management_practitioner - management_ccc

    if request.include_device_service_scenario:
        weight_2_15 = request.device_day_band_weights[1]
        weight_16_30 = request.device_day_band_weights[2]
        units = {
            "98985": Decimal(trial.patients_admitted) * weight_2_15,
            "98977": Decimal(trial.patients_admitted) * weight_16_30,
        }
        references = {
            code: units[code] * request.code_prices[code]
            for code in DEVICE_CODES
        }
        device_reference = sum(references.values(), ZERO)
        eligible_reference = device_reference * request.device_service_eligibility
        device_collections = eligible_reference * request.collection_realization
        practitioner_device = device_collections * device_practitioner_share
        ccc_device = device_collections * device_ccc_share
        alerta_device = device_collections - practitioner_device - ccc_device
        device_collection_by_code = {
            code: references[code]
            * request.device_service_eligibility
            * request.collection_realization
            for code in DEVICE_CODES
        }
    else:
        units = {code: ZERO for code in DEVICE_CODES}
        references = {code: ZERO for code in DEVICE_CODES}
        device_reference = ZERO
        eligible_reference = ZERO
        device_collections = ZERO
        practitioner_device = ZERO
        ccc_device = ZERO
        alerta_device = ZERO
        device_collection_by_code = {code: ZERO for code in DEVICE_CODES}
    management_collections_by_code = {
        code: trial.code_reference_amounts[code] * request.management_collection_factor
        for code in MANAGEMENT_CODES
    }
    management_units = {code: trial.code_units[code] for code in MANAGEMENT_CODES}
    combined_practitioner = management_practitioner + practitioner_device
    combined_ccc = management_ccc + ccc_device
    combined_alerta = management_alerta + alerta_device
    return PcaDeviceTrialResult(
        trial_id=trial.trial_id,
        patients_admitted=trial.patients_admitted,
        management_code_units=MappingProxyType(management_units),
        management_code_reference_amounts=MappingProxyType(dict(trial.code_reference_amounts)),
        management_code_collections=MappingProxyType(management_collections_by_code),
        management_reference_amount=trial.reference_amount,
        management_expected_collections=trial.expected_collections,
        management_practitioner_receipts=management_practitioner,
        management_ccc_receipts=management_ccc,
        management_alerta_receipts=management_alerta,
        management_post_practitioner_pool=(
            trial.expected_collections - management_practitioner
        ),
        management_post_practitioner_pool_per_patient=(
            (trial.expected_collections - management_practitioner)
            / Decimal(trial.patients_admitted)
            if trial.patients_admitted else None
        ),
        device_code_units=MappingProxyType(units),
        device_code_reference_amounts=MappingProxyType(references),
        device_code_collections=MappingProxyType(device_collection_by_code),
        device_reference_amount=device_reference,
        device_eligible_reference_amount=eligible_reference,
        device_expected_collections=device_collections,
        device_practitioner_receipts=practitioner_device,
        device_ccc_receipts=ccc_device,
        device_alerta_receipts=alerta_device,
        device_post_practitioner_pool=device_collections - practitioner_device,
        device_post_practitioner_pool_per_patient=(
            (device_collections - practitioner_device)
            / Decimal(trial.patients_admitted)
            if trial.patients_admitted else None
        ),
        combined_reference_amount=trial.reference_amount + device_reference,
        combined_expected_collections=trial.expected_collections + device_collections,
        combined_practitioner_receipts=combined_practitioner,
        combined_ccc_receipts=combined_ccc,
        combined_alerta_receipts=combined_alerta,
        combined_post_practitioner_pool=(
            trial.expected_collections + device_collections - combined_practitioner
        ),
        combined_post_practitioner_pool_per_patient=(
            (trial.expected_collections + device_collections - combined_practitioner)
            / Decimal(trial.patients_admitted)
            if trial.patients_admitted else None
        ),
    )


def _record(values: dict[str, list[Decimal]], key: str, value: Decimal) -> None:
    values.setdefault(key, []).append(value)


def _record_optional(
    values: dict[str, list[Decimal]], key: str, value: Decimal | None
) -> None:
    if value is not None:
        values.setdefault(key, []).append(value)


def _summaries(values: dict[str, list[Decimal]]):
    return {
        name: summary
        for name, items in values.items()
        if (summary := summarize_simulation_values(items)) is not None
    }


def _validate_trial_result(
    trial: PcaDeviceTrialResult,
    include_device_service_scenario: bool,
) -> None:
    if (
        trial.management_practitioner_receipts
        + trial.management_ccc_receipts
        + trial.management_alerta_receipts
        != trial.management_expected_collections
    ):
        raise ArithmeticError("Management allocations do not reconcile to collections.")
    if (
        trial.device_practitioner_receipts
        + trial.device_ccc_receipts
        + trial.device_alerta_receipts
        != trial.device_expected_collections
    ):
        raise ArithmeticError("Device allocations do not reconcile to collections.")
    if (
        trial.combined_reference_amount
        != trial.management_reference_amount + trial.device_reference_amount
        or trial.combined_expected_collections
        != trial.management_expected_collections + trial.device_expected_collections
        or trial.combined_practitioner_receipts
        != trial.management_practitioner_receipts + trial.device_practitioner_receipts
        or trial.combined_ccc_receipts
        != trial.management_ccc_receipts + trial.device_ccc_receipts
        or trial.combined_alerta_receipts
        != trial.management_alerta_receipts + trial.device_alerta_receipts
    ):
        raise ArithmeticError("Combined RTM totals do not reconcile to their components.")
    if not include_device_service_scenario and any((
        trial.device_reference_amount,
        trial.device_expected_collections,
        trial.device_practitioner_receipts,
        trial.device_ccc_receipts,
        trial.device_alerta_receipts,
    )):
        raise ArithmeticError("Excluded device-service scenario produced device values.")


def _validate(request: PcaDeviceServiceRequest) -> None:
    if not isinstance(request.include_device_service_scenario, bool):
        raise ValueError("Device-service inclusion must be an explicit boolean.")
    for label, value in (
        ("Collection realization", request.collection_realization),
        ("Practitioner management share", request.practitioner_management_collection_share),
        ("CCC management share", request.ccc_management_collection_share),
        ("Management collection factor", request.management_collection_factor),
    ):
        if not isinstance(value, Decimal) or not value.is_finite() or not ZERO <= value <= ONE:
            raise ValueError(f"{label} must be finite and between 0 and 1.")
    if not isinstance(request.device_day_band_weights, tuple) or len(
        request.device_day_band_weights
    ) != 3:
        raise ValueError("Exactly three device-day weights are required.")

    if not request.include_device_service_scenario:
        if any(not _is_finite_decimal_zero(value) for value in request.device_day_band_weights):
            raise ValueError(
                "Excluded device-service scenario requires three zero device-day weights."
            )
        if not _is_finite_decimal_zero(request.device_service_eligibility):
            raise ValueError(
                "Excluded device-service scenario requires zero device-service eligibility."
            )
        if not _is_finite_decimal_zero(
            request.practitioner_device_collection_share
        ) or not _is_finite_decimal_zero(request.ccc_device_collection_share):
            raise ValueError(
                "Excluded device-service scenario requires zero device allocation shares."
            )
        return

    for value in request.device_day_band_weights:
        if not isinstance(value, Decimal) or not value.is_finite() or value < ZERO:
            raise ValueError("Device-day weights must be finite and nonnegative.")
    if sum(request.device_day_band_weights, ZERO) != ONE:
        raise ValueError("Device-day weights must sum to 1.")
    for label, value in (
        ("Device-service eligibility", request.device_service_eligibility),
        ("Practitioner device share", request.practitioner_device_collection_share),
        ("CCC device share", request.ccc_device_collection_share),
    ):
        if not isinstance(value, Decimal) or not value.is_finite() or not ZERO <= value <= ONE:
            raise ValueError(f"{label} must be finite and between 0 and 1.")
    if (
        request.practitioner_device_collection_share
        + request.ccc_device_collection_share
        > ONE
    ):
        raise ValueError("Device practitioner and CCC shares cannot exceed 100% combined.")
    for code in DEVICE_CODES:
        price = request.code_prices.get(code)
        if not isinstance(price, Decimal) or not price.is_finite() or price < ZERO:
            raise ValueError(f"A finite nonnegative configured price is required for {code}.")


def _is_finite_decimal_zero(value: object) -> bool:
    return isinstance(value, Decimal) and value.is_finite() and value == ZERO
