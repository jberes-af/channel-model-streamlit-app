# src/application/use_cases/pca_model/calculate_pca_collection_splits_use_case.py

from decimal import Decimal

from src.application.use_cases.pca.pca_analysis_use_case import (
    summarize_simulation_values,
)
from src.application.use_cases.pca.pca_collection_splits_dtos import (
    PcaCollectionSplitsPerPatient,
    PcaCollectionSplitsRequest,
    PcaCollectionSplitsResponse,
    PcaCollectionSplitsTrialResult,
)
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceTrialResult,
    PcaManagementTrialSummary,
)

ZERO = Decimal("0")

PER_PATIENT_METRICS = (
    "management_collections",
    "device_collections",
    "combined_collections",
    "practitioner_receipts",
    "post_practitioner_pool",
    "ccc_management_percentage_receipts",
    "ccc_device_percentage_receipts",
    "fixed_ccc_fee",
    "ccc_variable_receipts",
    "ccc_total_payment",
    "alerta_percentage_receipts",
    "alerta_available_collections",
)


class CalculatePcaCollectionSplitsUseCase:
    """Add the submitted fixed CCC payment to existing component allocations."""

    def execute(
        self, request: PcaCollectionSplitsRequest
    ) -> PcaCollectionSplitsResponse:
        _validate_and_index(request)
        device_by_id = {trial.trial_id: trial for trial in request.device_trials}
        summaries_values: dict[str, list[Decimal]] = {
            name: [] for name in PER_PATIENT_METRICS
        }
        fee_pool_ratios: list[Decimal] = []
        ratio_excluded_count = 0
        zero_patient_count = 0
        trial_results: list[PcaCollectionSplitsTrialResult] = []

        for management_trial in request.management_trials:
            device_trial = device_by_id[management_trial.trial_id]
            result = _calculate_trial(
                management_trial,
                device_trial,
                request.fixed_ccc_fee_per_patient_month,
                include_device=request.include_device_service_scenario,
            )
            trial_results.append(result)
            if result.patients_admitted == 0:
                zero_patient_count += 1
                continue

            assert result.per_patient is not None
            for name in PER_PATIENT_METRICS:
                summaries_values[name].append(
                    getattr(result.per_patient, name)
                )
            ratio = result.per_patient.fixed_fee_as_post_practitioner_pool_percentage
            if ratio is None:
                ratio_excluded_count += 1
            else:
                fee_pool_ratios.append(ratio)

        summaries = {
            name: summary
            for name, values in summaries_values.items()
            if (summary := summarize_simulation_values(values)) is not None
        }
        return PcaCollectionSplitsResponse(
            source_simulation_id=request.source_simulation_id,
            random_seed=request.random_seed,
            requested_trial_count=request.requested_trial_count,
            valid_trial_count=request.valid_trial_count,
            incomplete_trial_count=request.incomplete_trial_count,
            zero_patient_trial_count=zero_patient_count,
            include_device_service_scenario=request.include_device_service_scenario,
            fixed_ccc_fee_per_patient_month=request.fixed_ccc_fee_per_patient_month,
            fee_semantics="bundled_fee_per_patient_month",
            trials=tuple(trial_results),
            per_patient_summaries=summaries,
            fixed_fee_pool_ratio_summary=(
                summarize_simulation_values(fee_pool_ratios)
            ),
            fixed_fee_pool_ratio_excluded_trial_count=ratio_excluded_count,
        )


def _calculate_trial(
    management: PcaManagementTrialSummary,
    device: PcaDeviceTrialResult,
    fee_per_patient: Decimal,
    *,
    include_device: bool,
) -> PcaCollectionSplitsTrialResult:
    management_collections = management.expected_collections
    device_collections = device.device_expected_collections
    combined_collections = management_collections + device_collections
    practitioner_management = device.management_practitioner_receipts
    practitioner_device = device.device_practitioner_receipts
    practitioner = practitioner_management + practitioner_device
    post_practitioner_pool = combined_collections - practitioner
    ccc_management = device.management_ccc_receipts
    ccc_device = device.device_ccc_receipts
    ccc_variable = ccc_management + ccc_device
    fixed_payment = fee_per_patient * Decimal(management.patients_admitted)
    ccc_total = ccc_variable + fixed_payment
    alerta_percentage = (
        device.management_alerta_receipts + device.device_alerta_receipts
    )
    alerta_available = post_practitioner_pool - ccc_total
    expected_alerta_available = alerta_percentage - fixed_payment
    if alerta_available != expected_alerta_available:
        raise ValueError(
            f"Trial {management.trial_id} does not reconcile to existing Alerta receipts."
        )

    reconciliation_difference = (
        combined_collections - (practitioner + ccc_total + alerta_available)
    )
    if reconciliation_difference != ZERO:
        raise ValueError(
            f"Trial {management.trial_id} party receipts do not reconcile to collections."
        )

    patients = management.patients_admitted
    per_patient = None
    if patients > 0:
        divisor = Decimal(patients)
        pool_ratio = (
            fixed_payment / post_practitioner_pool
            if post_practitioner_pool > ZERO else None
        )
        per_patient = PcaCollectionSplitsPerPatient(
            management_collections=management_collections / divisor,
            device_collections=device_collections / divisor,
            combined_collections=combined_collections / divisor,
            practitioner_receipts=practitioner / divisor,
            post_practitioner_pool=post_practitioner_pool / divisor,
            ccc_management_percentage_receipts=ccc_management / divisor,
            ccc_device_percentage_receipts=ccc_device / divisor,
            fixed_ccc_fee=fee_per_patient,
            ccc_variable_receipts=ccc_variable / divisor,
            ccc_total_payment=ccc_total / divisor,
            alerta_percentage_receipts=alerta_percentage / divisor,
            alerta_available_collections=alerta_available / divisor,
            fixed_fee_as_post_practitioner_pool_percentage=pool_ratio,
        )

    if not include_device and any((
        device_collections,
        practitioner_device,
        ccc_device,
        device.device_alerta_receipts,
    )):
        raise ValueError("Device-off trials must have zero device-service amounts.")

    return PcaCollectionSplitsTrialResult(
        trial_id=management.trial_id,
        patients_admitted=patients,
        management_collections=management_collections,
        device_collections=device_collections,
        combined_collections=combined_collections,
        practitioner_management_receipts=practitioner_management,
        practitioner_device_receipts=practitioner_device,
        practitioner_receipts=practitioner,
        post_practitioner_pool=post_practitioner_pool,
        ccc_management_percentage_receipts=ccc_management,
        ccc_device_percentage_receipts=ccc_device,
        ccc_variable_receipts=ccc_variable,
        fixed_ccc_fee_payment=fixed_payment,
        ccc_total_payment=ccc_total,
        alerta_percentage_receipts=alerta_percentage,
        alerta_available_collections=alerta_available,
        reconciliation_difference=reconciliation_difference,
        per_patient=per_patient,
    )


def _validate_and_index(
    request: PcaCollectionSplitsRequest,
) -> None:
    if not isinstance(request.fixed_ccc_fee_per_patient_month, Decimal):
        raise ValueError("The fixed CCC fee must be a Decimal amount.")
    fee = request.fixed_ccc_fee_per_patient_month
    if not fee.is_finite() or fee < ZERO:
        raise ValueError("The fixed CCC fee must be finite and nonnegative.")
    if not isinstance(request.include_device_service_scenario, bool):
        raise ValueError("Device-service inclusion must be an explicit boolean.")
    for name, value in (
        ("Source simulation ID", request.source_simulation_id),
        ("Random seed", request.random_seed),
        ("Requested trial count", request.requested_trial_count),
        ("Valid trial count", request.valid_trial_count),
        ("Incomplete trial count", request.incomplete_trial_count),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name} must be a nonnegative integer.")
    if request.valid_trial_count != len(request.management_trials):
        raise ValueError("Valid count must match the supplied management trial records.")
    if request.valid_trial_count != len(request.device_trials):
        raise ValueError("Valid count must match the supplied device trial records.")
    if request.valid_trial_count + request.incomplete_trial_count > request.requested_trial_count:
        raise ValueError("Valid and incomplete counts exceed the requested trial count.")

    management_by_id = {trial.trial_id: trial for trial in request.management_trials}
    device_by_id = {trial.trial_id: trial for trial in request.device_trials}
    if len(management_by_id) != len(request.management_trials):
        raise ValueError("Management trial identifiers must be unique.")
    if len(device_by_id) != len(request.device_trials):
        raise ValueError("Device trial identifiers must be unique.")
    if set(management_by_id) != set(device_by_id):
        raise ValueError("Management and device results must have matching trial IDs.")

    for trial_id, management in management_by_id.items():
        device = device_by_id[trial_id]
        if management.patients_admitted != device.patients_admitted:
            raise ValueError(f"Trial {trial_id} patient counts do not match.")
        if (
            isinstance(management.patients_admitted, bool)
            or not isinstance(management.patients_admitted, int)
            or management.patients_admitted < 0
        ):
            raise ValueError(f"Trial {trial_id} patient count must be nonnegative.")
        management_amounts = (
            management.expected_collections,
            device.management_expected_collections,
            device.management_practitioner_receipts,
            device.management_ccc_receipts,
            device.management_alerta_receipts,
            device.device_expected_collections,
            device.combined_expected_collections,
            device.device_practitioner_receipts,
            device.device_ccc_receipts,
            device.device_alerta_receipts,
            device.combined_practitioner_receipts,
            device.combined_ccc_receipts,
            device.combined_alerta_receipts,
        )
        if any(not isinstance(value, Decimal) or not value.is_finite()
               for value in management_amounts):
            raise ValueError(f"Trial {trial_id} collection amounts must be finite Decimals.")
        if any(value < ZERO for value in management_amounts):
            raise ValueError(f"Trial {trial_id} source collections and receipts cannot be negative.")
        if management.expected_collections != device.management_expected_collections:
            raise ValueError(f"Trial {trial_id} management collection totals do not match.")
        if management.expected_collections != (
            device.management_practitioner_receipts
            + device.management_ccc_receipts
            + device.management_alerta_receipts
        ):
            raise ValueError(f"Trial {trial_id} management receipts do not reconcile.")
        if device.device_expected_collections != (
            device.device_practitioner_receipts
            + device.device_ccc_receipts
            + device.device_alerta_receipts
        ):
            raise ValueError(f"Trial {trial_id} device receipts do not reconcile.")
        if device.combined_expected_collections != (
            management.expected_collections + device.device_expected_collections
        ):
            raise ValueError(f"Trial {trial_id} combined collection total does not reconcile.")
        if device.combined_practitioner_receipts != (
            device.management_practitioner_receipts
            + device.device_practitioner_receipts
        ):
            raise ValueError(f"Trial {trial_id} combined practitioner receipts do not reconcile.")
        if device.combined_ccc_receipts != (
            device.management_ccc_receipts + device.device_ccc_receipts
        ):
            raise ValueError(f"Trial {trial_id} combined CCC receipts do not reconcile.")
        if device.combined_alerta_receipts != (
            device.management_alerta_receipts + device.device_alerta_receipts
        ):
            raise ValueError(f"Trial {trial_id} combined Alerta receipts do not reconcile.")
