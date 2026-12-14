# src/application/use_cases/pca_model/compare_pca_payment_arrangements_use_case.py

from dataclasses import replace
from decimal import Decimal

from src.application.use_cases.pca.calculate_pca_collection_splits_use_case import (
    CalculatePcaCollectionSplitsUseCase,
)
from src.application.use_cases.pca.pca_analysis_use_case import (
    summarize_simulation_values,
)
from src.application.use_cases.pca.pca_collection_splits_dtos import (
    PcaCollectionSplitsRequest,
    PcaCollectionSplitsTrialResult,
)
from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentArrangementResult,
    PcaPaymentComparisonRequest,
    PcaPaymentComparisonResponse,
    PcaPaymentScenarioSource,
    PcaPaymentTrialMeasure,
)
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaManagementTrialSummary,
)

ZERO = Decimal("0")
ONE = Decimal("1")


class ComparePcaPaymentArrangementsUseCase:
    """Compare fixed-fee and percentage allocations from existing trial data."""

    def __init__(self) -> None:
        self._collection_splits = CalculatePcaCollectionSplitsUseCase()

    def execute(
        self, request: PcaPaymentComparisonRequest
    ) -> PcaPaymentComparisonResponse:
        _validate(request)
        benchmark_results: dict[str, PcaPaymentArrangementResult] = {}
        for source in request.benchmark_sources:
            benchmark_results[source.benchmark_id] = self._calculate_arrangement(
                source,
                request.benchmark_fee,
                is_benchmark=True,
                benchmark=None,
            )

        overlap_ids = {
            source.benchmark_id
            for source in request.candidate_sources
            if any(
                fee == request.benchmark_fee
                and source.management_ccc_share == ZERO
                and (not source.include_device or source.device_ccc_share == ZERO)
                for fee in request.fixed_fee_candidates
            )
        }
        results: list[PcaPaymentArrangementResult] = [
            replace(item, is_candidate_benchmark=True)
            if item.arrangement_id in overlap_ids else item
            for item in benchmark_results.values()
        ]
        candidate_count = 0
        for source in request.candidate_sources:
            for fee in request.fixed_fee_candidates:
                candidate_count += 1
                benchmark = benchmark_results[source.benchmark_id]
                is_candidate_benchmark = (
                    fee == request.benchmark_fee
                    and source.management_ccc_share == ZERO
                    and (not source.include_device or source.device_ccc_share == ZERO)
                )
                if is_candidate_benchmark:
                    continue
                result = self._calculate_arrangement(
                    source,
                    fee,
                    is_benchmark=False,
                    benchmark=benchmark,
                )
                results.append(result)

        distinct_count = len(results)
        return PcaPaymentComparisonResponse(
            benchmark_fee=request.benchmark_fee,
            fixed_fee_candidates=request.fixed_fee_candidates,
            candidate_arrangement_count=candidate_count,
            unique_benchmark_count=len(benchmark_results),
            total_distinct_arrangement_count=distinct_count,
            arrangements=tuple(results),
            workload_minutes_available=all(
                _workload_summary_values(trial) is not None
                for source in (
                    *request.candidate_sources,
                    *request.benchmark_sources,
                )
                for trial in source.management_trials
            ),
        )

    def _calculate_arrangement(
        self,
        source: PcaPaymentScenarioSource,
        fee: Decimal,
        *,
        is_benchmark: bool,
        benchmark: PcaPaymentArrangementResult | None,
    ) -> PcaPaymentArrangementResult:
        workload_by_id = {
            item.trial_id: item for item in source.management_trials
        }
        splits = self._collection_splits.execute(PcaCollectionSplitsRequest(
            source_simulation_id=source.source_simulation_id,
            random_seed=source.random_seed,
            requested_trial_count=source.requested_trial_count,
            valid_trial_count=len(source.management_trials),
            incomplete_trial_count=source.incomplete_trial_count,
            include_device_service_scenario=source.include_device,
            fixed_ccc_fee_per_patient_month=fee,
            management_trials=source.management_trials,
            device_trials=source.device_trials,
        ))
        wage_expense = source.paid_hours * source.hourly_wage
        measures: list[PcaPaymentTrialMeasure] = []
        ccc_payment_changes: list[Decimal] = []
        alerta_changes: list[Decimal] = []
        wage_covered = 0
        alerta_nonnegative = 0
        zero_patients = 0
        workload_values_available = True
        patient_session_minutes_per_patient: list[Decimal] = []
        total_patient_session_minutes: list[Decimal] = []
        sessions_per_patient: list[Decimal] = []
        minutes_per_session: list[Decimal] = []
        for trial in splits.trials:
            workload = workload_by_id.get(trial.trial_id)
            if workload is None:
                raise ValueError(
                    f"Trial {trial.trial_id} is missing its workload summary."
                )
            workload_values = _workload_summary_values(workload)
            if workload.patients_admitted != trial.patients_admitted:
                raise ValueError(
                    f"Trial {trial.trial_id} workload and payment patient counts differ."
                )
            if workload_values is None:
                workload_values_available = False
            else:
                delivered_sessions, total_minutes, available_minutes = workload_values
                if total_minutes > available_minutes:
                    raise ValueError(
                        f"Trial {trial.trial_id} session minutes exceed available capacity."
                    )
                total_patient_session_minutes.append(total_minutes)
                if trial.patients_admitted > 0:
                    patient_session_minutes_per_patient.append(
                        total_minutes / Decimal(trial.patients_admitted)
                    )
                    sessions_per_patient.append(
                        Decimal(delivered_sessions)
                        / Decimal(trial.patients_admitted)
                    )
                if delivered_sessions > 0:
                    minutes_per_session.append(
                        total_minutes / Decimal(delivered_sessions)
                    )
            patient_count = trial.patients_admitted
            if patient_count == 0:
                zero_patients += 1
                measures.append(
                    _trial_measure(trial, wage_expense, None, workload)
                )
                continue
            if benchmark is not None:
                matching = _trial_by_id(benchmark.trial_measures, trial.trial_id)
                if matching.patients_admitted != patient_count:
                    raise ValueError("Paired payment arrangements have different patient counts.")
                if (
                    trial.per_patient is None
                    or matching.ccc_total_payment_per_patient is None
                    or matching.alerta_available_per_patient is None
                ):
                    raise ValueError("Paired positive-patient metrics are unavailable.")
                ccc_payment_changes.append(
                    trial.per_patient.ccc_total_payment
                    - matching.ccc_total_payment_per_patient
                )
                alerta_changes.append(
                    trial.per_patient.alerta_available_collections
                    - matching.alerta_available_per_patient
                )
            if trial.ccc_total_payment >= wage_expense:
                wage_covered += 1
            if trial.alerta_available_collections >= ZERO:
                alerta_nonnegative += 1
            measures.append(
                _trial_measure(trial, wage_expense, patient_count, workload)
            )

        per_patient = [trial.per_patient for trial in splits.trials if trial.per_patient]
        summaries = {
            key: summary
            for key, values in (
                ("ccc_total", [item.ccc_total_payment for item in per_patient]),
                ("ccc_after_wages", [
                    (trial.ccc_total_payment - wage_expense)
                    / Decimal(trial.patients_admitted)
                    for trial in splits.trials if trial.patients_admitted > 0
                ]),
                ("alerta", [item.alerta_available_collections for item in per_patient]),
            )
            if (summary := summarize_simulation_values(values)) is not None
        }
        management_summary = splits.per_patient_summaries.get(
            "ccc_management_percentage_receipts"
        )
        device_summary = splits.per_patient_summaries.get(
            "ccc_device_percentage_receipts"
        )
        variable_summary = splits.per_patient_summaries.get("ccc_variable_receipts")
        wage_cost_values = [
            wage_expense / Decimal(trial.patients_admitted)
            for trial in splits.trials if trial.patients_admitted > 0
        ]
        patients = [Decimal(trial.patients_admitted) for trial in splits.trials]
        total_valid = len(splits.trials)
        evaluable = total_valid - zero_patients
        return PcaPaymentArrangementResult(
            arrangement_id=(
                source.benchmark_id if is_benchmark else f"{source.scenario_id}|fee={fee}"
            ),
            benchmark_id=source.benchmark_id,
            is_benchmark=is_benchmark,
            is_candidate_benchmark=False,
            session_count_mode=source.session_count_mode,
            session_duration_mode=source.session_duration_mode,
            device_monitoring=source.device_monitoring,
            management_practitioner_share=source.management_practitioner_share,
            management_ccc_share=(ZERO if is_benchmark else source.management_ccc_share),
            management_alerta_share=(
                ONE - source.management_practitioner_share
                - (ZERO if is_benchmark else source.management_ccc_share)
            ),
            device_practitioner_share=source.device_practitioner_share,
            device_ccc_share=(ZERO if is_benchmark or not source.include_device else source.device_ccc_share),
            device_alerta_share=(
                ZERO if not source.include_device
                else ONE - source.device_practitioner_share
                - (ZERO if is_benchmark else source.device_ccc_share)
            ),
            fixed_fee=fee,
            valid_trial_count=total_valid,
            incomplete_trial_count=source.incomplete_trial_count,
            zero_patient_trial_count=zero_patients,
            evaluable_trial_count=evaluable,
            mean_patients_served=(
                summarize_simulation_values(patients).mean if patients else None
            ),
            ccc_management_receipts_per_patient_mean=(
                management_summary.mean if management_summary else None
            ),
            ccc_device_receipts_per_patient_mean=(
                device_summary.mean if device_summary else None
            ),
            ccc_variable_receipts_per_patient_mean=(
                variable_summary.mean if variable_summary else None
            ),
            ccc_total_payment_per_patient_summary=summaries.get("ccc_total"),
            pca_wage_cost_per_patient_mean=(
                summarize_simulation_values(wage_cost_values).mean
                if wage_cost_values else None
            ),
            ccc_after_wages_per_patient_summary=summaries.get("ccc_after_wages"),
            alerta_available_per_patient_summary=summaries.get("alerta"),
            mean_ccc_payment_change_vs_benchmark=(
                _mean(ccc_payment_changes) if ccc_payment_changes else None
            ),
            mean_alerta_change_vs_benchmark=(
                _mean(alerta_changes) if alerta_changes else None
            ),
            wage_coverage_fraction=(
                Decimal(wage_covered) / Decimal(evaluable) if evaluable else None
            ),
            alerta_nonnegative_fraction=(
                Decimal(alerta_nonnegative) / Decimal(evaluable) if evaluable else None
            ),
            trial_measures=tuple(measures),
            mean_patient_session_minutes_per_patient_month=(
                _mean(patient_session_minutes_per_patient)
                if workload_values_available else None
            ),
            mean_total_patient_session_minutes_per_pca_month=(
                _mean(total_patient_session_minutes)
                if workload_values_available else None
            ),
            mean_sessions_per_patient_month=(
                _mean(sessions_per_patient) if workload_values_available else None
            ),
            mean_minutes_per_session=(
                _mean(minutes_per_session) if workload_values_available else None
            ),
        )


def _trial_measure(
    trial: PcaCollectionSplitsTrialResult,
    wage_expense: Decimal,
    patients: int | None,
    workload: PcaManagementTrialSummary,
) -> PcaPaymentTrialMeasure:
    per_patient = trial.per_patient
    wage_cost = wage_expense / Decimal(patients) if patients else None
    after_wages = (
        (trial.ccc_total_payment - wage_expense) / Decimal(patients)
        if patients else None
    )
    return PcaPaymentTrialMeasure(
        trial_id=trial.trial_id,
        patients_admitted=trial.patients_admitted,
        management_collections=trial.management_collections,
        device_collections=trial.device_collections,
        practitioner_receipts=trial.practitioner_receipts,
        post_practitioner_pool=trial.post_practitioner_pool,
        ccc_management_receipts=trial.ccc_management_percentage_receipts,
        ccc_device_receipts=trial.ccc_device_percentage_receipts,
        ccc_variable_receipts=trial.ccc_variable_receipts,
        fixed_fee_payment=trial.fixed_ccc_fee_payment,
        ccc_total_payment=trial.ccc_total_payment,
        alerta_available_collections=trial.alerta_available_collections,
        pca_wage_expense=wage_expense,
        ccc_management_receipts_per_patient=(
            per_patient.ccc_management_percentage_receipts if per_patient else None
        ),
        ccc_device_receipts_per_patient=(
            per_patient.ccc_device_percentage_receipts if per_patient else None
        ),
        ccc_total_payment_per_patient=(
            per_patient.ccc_total_payment if per_patient else None
        ),
        pca_wage_cost_per_patient=wage_cost,
        ccc_after_wages_per_patient=after_wages,
        alerta_available_per_patient=(
            per_patient.alerta_available_collections if per_patient else None
        ),
        ccc_covers_pca_wages=(
            trial.ccc_total_payment >= wage_expense if patients else None
        ),
        alerta_nonnegative=(
            trial.alerta_available_collections >= ZERO if patients else None
        ),
        delivered_sessions=getattr(workload, "delivered_sessions", None),
        total_patient_session_minutes=getattr(
            workload, "total_patient_session_minutes", None
        ),
        available_patient_session_minutes=getattr(
            workload, "available_patient_session_minutes", None
        ),
    )


def _workload_summary_values(
    trial: PcaManagementTrialSummary,
) -> tuple[int, Decimal, Decimal] | None:
    delivered_sessions = getattr(trial, "delivered_sessions", None)
    total_minutes = getattr(trial, "total_patient_session_minutes", None)
    available_minutes = getattr(trial, "available_patient_session_minutes", None)
    if (
        delivered_sessions is None
        or total_minutes is None
        or available_minutes is None
    ):
        return None
    if (
        isinstance(delivered_sessions, bool)
        or not isinstance(delivered_sessions, int)
        or delivered_sessions < 0
    ):
        raise ValueError("Delivered session counts must be nonnegative integers.")
    if any(
        not isinstance(value, Decimal) or not value.is_finite() or value < ZERO
        for value in (total_minutes, available_minutes)
    ):
        raise ValueError(
            "Patient-session and available capacity minutes must be finite, "
            "nonnegative Decimals."
        )
    return delivered_sessions, total_minutes, available_minutes


def _trial_by_id(
    trials: tuple[PcaPaymentTrialMeasure, ...], trial_id: int
) -> PcaPaymentTrialMeasure:
    for trial in trials:
        if trial.trial_id == trial_id:
            return trial
    raise ValueError(f"Paired benchmark is missing trial {trial_id}.")


def _mean(values: list[Decimal]) -> Decimal | None:
    summary = summarize_simulation_values(values)
    return summary.mean if summary else None


def _validate(request: PcaPaymentComparisonRequest) -> None:
    if not request.fixed_fee_candidates:
        raise ValueError("Select at least one fixed CCC fee candidate.")
    if len(set(request.fixed_fee_candidates)) != len(request.fixed_fee_candidates):
        raise ValueError("Fixed CCC fee candidates must be deduplicated.")
    if (
        not isinstance(request.benchmark_fee, Decimal)
        or not request.benchmark_fee.is_finite()
        or request.benchmark_fee < ZERO
    ):
        raise ValueError("The benchmark fee must be finite and nonnegative.")
    for fee in request.fixed_fee_candidates:
        if not isinstance(fee, Decimal) or not fee.is_finite() or fee < ZERO:
            raise ValueError("Fee candidates must be finite, nonnegative Decimal values.")
    if not request.candidate_sources:
        raise ValueError("No payment arrangement scenarios are available.")
    if not request.benchmark_sources:
        raise ValueError("No payment arrangement benchmarks are available.")
    benchmark_by_id = {source.benchmark_id: source for source in request.benchmark_sources}
    if len(benchmark_by_id) != len(request.benchmark_sources):
        raise ValueError("Payment arrangement benchmark identifiers must be unique.")
    candidate_ids = {source.scenario_id for source in request.candidate_sources}
    if len(candidate_ids) != len(request.candidate_sources):
        raise ValueError("Payment arrangement candidate identifiers must be unique.")
    all_sources = (*request.candidate_sources, *request.benchmark_sources)
    for source in all_sources:
        if source.device_monitoring != ("On" if source.include_device else "Off"):
            raise ValueError("Device label and inclusion setting do not match.")
        for share in (
            source.management_practitioner_share,
            source.management_ccc_share,
            source.device_practitioner_share,
            source.device_ccc_share,
        ):
            if not isinstance(share, Decimal) or not share.is_finite() or not ZERO <= share <= ONE:
                raise ValueError("Payment allocation shares must be finite fractions from 0 to 1.")
        if source.management_practitioner_share + source.management_ccc_share > ONE:
            raise ValueError("Management allocation shares cannot exceed 100%.")
        if source.include_device:
            if source.device_practitioner_share + source.device_ccc_share > ONE:
                raise ValueError("Device allocation shares cannot exceed 100%.")
        elif source.device_practitioner_share != ZERO or source.device_ccc_share != ZERO:
            raise ValueError("Device-off arrangements must have zero device shares.")
    for source in request.candidate_sources:
        benchmark = benchmark_by_id.get(source.benchmark_id)
        if benchmark is None:
            raise ValueError("Every candidate must have its paired $50 benchmark.")
        if (
            source.session_count_mode != benchmark.session_count_mode
            or source.session_duration_mode != benchmark.session_duration_mode
            or source.include_device != benchmark.include_device
            or source.device_day_band_weights != benchmark.device_day_band_weights
            or source.device_service_eligibility != benchmark.device_service_eligibility
            or source.management_practitioner_share != benchmark.management_practitioner_share
            or source.device_practitioner_share != benchmark.device_practitioner_share
            or source.random_seed != benchmark.random_seed
            or source.requested_trial_count != benchmark.requested_trial_count
            or source.paid_hours != benchmark.paid_hours
            or source.hourly_wage != benchmark.hourly_wage
        ):
            raise ValueError("Candidate and benchmark assumptions are not paired.")
        if benchmark.management_ccc_share != ZERO or benchmark.device_ccc_share != ZERO:
            raise ValueError("Benchmark CCC percentage shares must both be zero.")
        candidate_trial_ids = tuple(item.trial_id for item in source.device_trials)
        benchmark_trial_ids = tuple(item.trial_id for item in benchmark.device_trials)
        if candidate_trial_ids != benchmark_trial_ids:
            raise ValueError("Candidate and benchmark trial identities do not match.")

