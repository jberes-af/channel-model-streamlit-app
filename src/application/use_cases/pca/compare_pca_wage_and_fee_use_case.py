# src/application/use_cases/pca_model/compare_pca_wage_and_fee_use_case.py

from decimal import Decimal

from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary
from src.application.use_cases.pca.pca_analysis_use_case import (
    summarize_simulation_values,
)
from src.application.use_cases.pca.pca_service_fee_dtos import PcaServiceFeeTrialSource
from src.application.use_cases.pca.pca_device_service_dtos import PcaDeviceTrialResult
from src.application.use_cases.pca.pca_wage_fee_dtos import (
    PcaWageFeeComparisonRequest,
    PcaWageFeeComparisonResponse,
    PcaWageFeeTrialComparison,
)

ZERO = Decimal("0")
ONE = Decimal("1")


class ComparePcaWageAndFeeUseCase:
    """Compare submitted wage and fixed-fee assumptions with existing trial output."""

    def execute(
        self, request: PcaWageFeeComparisonRequest
    ) -> PcaWageFeeComparisonResponse:
        _validate(request)
        comparisons = tuple(
            _compare_trial(
                trial,
                device_trial,
                wage=request.pca_hourly_wage,
                fee=request.proposed_ccc_fee_per_patient_month,
            )
            for trial, device_trial in zip(request.trials, request.device_trial_results, strict=True)
        )

        values: dict[str, list[Decimal]] = {}
        for item in comparisons:
            _append(values, "wage_expense", item.wage_expense)
            _append(values, "proposed_fee_receipts", item.proposed_fee_receipts)
            _append(values, "receipts_after_wages", item.receipts_after_wages)
            _append(values, "post_practitioner_pool", item.post_practitioner_pool)
            _append(values, "management_post_practitioner_pool", item.management_post_practitioner_pool)
            _append(values, "device_post_practitioner_pool", item.device_post_practitioner_pool)
            _append(values, "combined_post_practitioner_pool", item.combined_post_practitioner_pool)
            _append(values, "wage_cost_per_patient", item.wage_cost_per_patient)
            _append(values, "fee_minus_wage_cost_per_patient",
                    item.fee_minus_wage_cost_per_patient)
            _append(values, "ccc_receipts_per_paid_hour",
                    item.ccc_receipts_per_paid_hour)
            _append(values, "pool_per_patient", item.pool_per_patient)
            _append(values, "management_pool_per_patient", item.management_pool_per_patient)
            _append(values, "device_pool_per_patient", item.device_pool_per_patient)
            _append(values, "combined_pool_per_patient", item.combined_pool_per_patient)
            _append(values, "collections_remaining_after_fee_per_patient",
                    item.collections_remaining_after_fee_per_patient)
            _append(values, "proposed_fee_per_patient", request.proposed_ccc_fee_per_patient_month)

        summaries: dict[str, SimulationMetricSummary] = {}
        eligible: dict[str, int] = {}
        for metric, samples in values.items():
            summary = summarize_simulation_values(samples)
            if summary is not None:
                summaries[metric] = summary
                eligible[metric] = summary.sample_count

        zero_patient_count = sum(1 for trial in request.trials if trial.patients_admitted == 0)
        zero_workload_count = sum(
            trial.zero_workload_admitted_patients for trial in request.trials
        )
        covered_count = sum(
            item.fee_covered_by_post_practitioner_pool is True
            for item in comparisons
        )
        coverage_count = sum(
            item.fee_covered_by_post_practitioner_pool is not None
            for item in comparisons
        )

        return PcaWageFeeComparisonResponse(
            source_simulation_id=request.source_simulation_id,
            random_seed=request.random_seed,
            requested_trial_count=request.requested_trial_count,
            valid_trial_count=request.valid_trial_count,
            incomplete_trial_count=request.incomplete_trial_count,
            wage=request.pca_hourly_wage,
            proposed_fee=request.proposed_ccc_fee_per_patient_month,
            trial_comparisons=comparisons,
            summaries=summaries,
            eligible_trial_counts=eligible,
            undefined_denominator_counts={
                "patient_based": zero_patient_count,
                "paid_hour": sum(1 for t in request.trials if t.paid_pca_hours == ZERO),
            },
            zero_patient_trial_count=zero_patient_count,
            zero_workload_admitted_patient_total=zero_workload_count,
            collection_fee_covered_trial_count=covered_count,
            collection_fee_coverage_eligible_trial_count=coverage_count,
            collection_fee_coverage_fraction=(
                Decimal(covered_count) / Decimal(coverage_count)
                if coverage_count else None
            ),
        )


def _compare_trial(
    trial: PcaServiceFeeTrialSource,
    device_trial: PcaDeviceTrialResult,
    *,
    wage: Decimal,
    fee: Decimal,
) -> PcaWageFeeTrialComparison:
    patients = trial.patients_admitted
    wage_expense = trial.paid_pca_hours * wage
    fee_receipts = Decimal(patients) * fee
    management_pool = trial.expected_management_collections * (ONE - trial.practitioner_share)
    device_pool = (
        device_trial.device_expected_collections
        - device_trial.device_practitioner_receipts
    )
    combined_pool = management_pool + device_pool
    remaining = combined_pool - fee_receipts
    return PcaWageFeeTrialComparison(
        trial_id=trial.trial_id,
        patients_admitted=patients,
        paid_pca_hours=trial.paid_pca_hours,
        expected_management_collections=trial.expected_management_collections,
        management_practitioner_receipts=device_trial.management_practitioner_receipts,
        management_ccc_receipts=device_trial.management_ccc_receipts,
        management_alerta_receipts=device_trial.management_alerta_receipts,
        practitioner_share=trial.practitioner_share,
        device_reference_amount=device_trial.device_reference_amount,
        device_expected_collections=device_trial.device_expected_collections,
        device_practitioner_receipts=device_trial.device_practitioner_receipts,
        device_ccc_receipts=device_trial.device_ccc_receipts,
        device_alerta_receipts=device_trial.device_alerta_receipts,
        combined_reference_amount=device_trial.combined_reference_amount,
        combined_expected_collections=device_trial.combined_expected_collections,
        combined_practitioner_receipts=device_trial.combined_practitioner_receipts,
        combined_ccc_receipts=device_trial.combined_ccc_receipts,
        combined_alerta_receipts=device_trial.combined_alerta_receipts,
        zero_workload_admitted_patients=trial.zero_workload_admitted_patients,
        wage_expense=wage_expense,
        wage_cost_per_patient=wage_expense / Decimal(patients) if patients else None,
        proposed_fee_receipts=fee_receipts,
        fee_minus_wage_cost_per_patient=(
            fee - wage_expense / Decimal(patients) if patients else None
        ),
        ccc_receipts_per_paid_hour=(
            fee_receipts / trial.paid_pca_hours if trial.paid_pca_hours else None
        ),
        receipts_after_wages=fee_receipts - wage_expense,
        post_practitioner_pool=management_pool,
        pool_per_patient=management_pool / Decimal(patients) if patients else None,
        management_post_practitioner_pool=management_pool,
        management_pool_per_patient=(management_pool / Decimal(patients) if patients else None),
        device_post_practitioner_pool=device_pool,
        device_pool_per_patient=(device_pool / Decimal(patients) if patients else None),
        combined_post_practitioner_pool=combined_pool,
        combined_pool_per_patient=(combined_pool / Decimal(patients) if patients else None),
        collections_remaining_after_fee=remaining,
        collections_remaining_after_fee_per_patient=(
            remaining / Decimal(patients) if patients else None
        ),
        fee_covered_by_post_practitioner_pool=(remaining >= ZERO if patients else None),
    )


def _append(
    values: dict[str, list[Decimal]], name: str, value: Decimal | None
) -> None:
    if value is not None:
        values.setdefault(name, []).append(value)


def _validate(request: PcaWageFeeComparisonRequest) -> None:
    for name, value in (
        ("Hourly wage", request.pca_hourly_wage),
        ("Proposed fee", request.proposed_ccc_fee_per_patient_month),
    ):
        if not isinstance(value, Decimal) or not value.is_finite() or value < ZERO:
            raise ValueError(f"{name} must be a finite, nonnegative amount.")
    for name, value in (
        ("Source simulation ID", request.source_simulation_id),
        ("Random seed", request.random_seed),
        ("Requested trial count", request.requested_trial_count),
        ("Valid trial count", request.valid_trial_count),
        ("Incomplete trial count", request.incomplete_trial_count),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name} must be a nonnegative integer.")
    if request.valid_trial_count != len(request.trials):
        raise ValueError("Valid source trial count does not match the supplied trials.")
    if len(request.device_trial_results) != len(request.trials):
        raise ValueError("Device and management source trial counts must match.")
    if request.valid_trial_count + request.incomplete_trial_count > request.requested_trial_count:
        raise ValueError("Source trial counts exceed the requested trial count.")
    seen: set[int] = set()
    device_trials_by_id = {item.trial_id: item for item in request.device_trial_results}
    if len(device_trials_by_id) != len(request.device_trial_results):
        raise ValueError("Device trial identifiers must be unique.")
    if set(device_trials_by_id) != {trial.trial_id for trial in request.trials}:
        raise ValueError("Device and management results must preserve trial pairing.")
    for trial in request.trials:
        if isinstance(trial.trial_id, bool) or not isinstance(trial.trial_id, int) or trial.trial_id < 0:
            raise ValueError("Trial identifiers must be nonnegative integers.")
        if trial.trial_id in seen:
            raise ValueError("Source trial identifiers must be unique.")
        seen.add(trial.trial_id)
        device_trial = device_trials_by_id.get(trial.trial_id)
        if device_trial is None or device_trial.patients_admitted != trial.patients_admitted:
            raise ValueError("Device and management results must preserve trial pairing.")
        if (
            isinstance(trial.patients_admitted, bool)
            or not isinstance(trial.patients_admitted, int)
            or isinstance(trial.zero_workload_admitted_patients, bool)
            or not isinstance(trial.zero_workload_admitted_patients, int)
        ):
            raise ValueError("Trial patient counts must be integers.")
        if trial.patients_admitted < 0 or trial.zero_workload_admitted_patients < 0:
            raise ValueError("Trial patient counts cannot be negative.")
        if trial.zero_workload_admitted_patients > trial.patients_admitted:
            raise ValueError("Zero-workload patient count exceeds admitted patients.")
        for name, value in (
            ("Paid PCA hours", trial.paid_pca_hours),
            ("Expected management collections", trial.expected_management_collections),
            ("Practitioner collection share", trial.practitioner_share),
        ):
            if not isinstance(value, Decimal) or not value.is_finite():
                raise ValueError(f"{name} must be finite.")
        if trial.paid_pca_hours < ZERO or trial.expected_management_collections < ZERO:
            raise ValueError("Trial hours and collections cannot be negative.")
        if not ZERO <= trial.practitioner_share <= ONE:
            raise ValueError("Practitioner collection share must be between 0 and 1.")
