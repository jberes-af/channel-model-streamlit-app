# src/application/use_cases/pca_model/pca_analysis_use_case.py

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP
from math import ceil, isfinite
from random import Random
from typing import Callable, Mapping

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisRequest,
    PcaAnalysisResponse,
    PatientMonthDetail,
    SimulationMetricSummary,
)
from src.application.use_cases.pca.ccc_fee_funding_dtos import CccFeeFundingTrial
from src.application.use_cases.pca.pca_service_fee_dtos import PcaServiceFeeTrialSource
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaManagementTrialSummary,
)
from src.application.use_cases.rtm_platform.management_code_rules import (
    management_units_for_minutes,
)

ZERO = Decimal("0")
ONE = Decimal("1")
MINUTES_PER_HOUR = Decimal("60")
MINUTE_QUANTUM = Decimal("0.001")  # random session durations are accumulated to milliseconds
MANAGEMENT_CODES = ("98979", "98980", "98981")
MAX_CANDIDATES_PER_TRIAL = 10_000
MAX_SESSION_DRAWS_PER_TRIAL = 100_000
MAX_DETAIL_PATIENTS = 500
MAX_DETAIL_SESSION_DURATIONS = 5_000


@dataclass(frozen=True)
class _PatientCandidate:
    session_count: int
    session_minutes: tuple[Decimal, ...]
    total_minutes: Decimal


@dataclass(frozen=True)
class _TrialOutcome:
    complete: bool
    admitted_patients: int
    session_count: int
    used_minutes: Decimal
    unused_minutes: Decimal
    utilization: Decimal | None
    zero_workload_patients: int
    qualifying_patients: int
    qualifying_minutes: int
    code_units: Mapping[str, Decimal]
    reference_reimbursement: Decimal
    management_collections: Decimal
    detail: tuple[PatientMonthDetail, ...]
    detail_truncated: bool
    code_reference_amounts: Mapping[str, Decimal] = field(default_factory=dict)


def _sample_triangular_decimal(
    rng: Random,
    minimum: Decimal,
    mode: Decimal,
    maximum: Decimal,
) -> Decimal:
    if minimum == mode == maximum:
        return minimum
    sampled = rng.triangular(float(minimum), float(maximum), float(mode))
    rounded = Decimal(str(sampled)).quantize(
        MINUTE_QUANTUM, rounding=ROUND_HALF_UP
    )
    return min(maximum, max(minimum, rounded))


def _sample_session_count(rng: Random, request: PcaAnalysisRequest) -> int:
    minimum = request.minimum_sessions_per_patient_month
    mode = request.mode_sessions_per_patient_month
    maximum = request.maximum_sessions_per_patient_month
    if minimum == mode == maximum:
        return minimum
    sampled = Decimal(str(rng.triangular(minimum, maximum, mode)))
    rounded = int(sampled.to_integral_value(rounding=ROUND_HALF_UP))
    return min(maximum, max(minimum, rounded))


def _sample_patient_month(
    rng: Random,
    request: PcaAnalysisRequest,
    remaining_session_draws: int = MAX_SESSION_DRAWS_PER_TRIAL,
) -> _PatientCandidate | None:
    sessions = _sample_session_count(rng, request)
    if sessions > remaining_session_draws:
        return None
    durations = tuple(
        _sample_triangular_decimal(
            rng,
            request.minimum_minutes_per_session,
            request.mode_minutes_per_session,
            request.maximum_minutes_per_session,
        )
        for _ in range(sessions)
    )
    return _PatientCandidate(sessions, durations, sum(durations, ZERO))


def _round_qualifying_minutes(total_minutes: Decimal, share: Decimal) -> int:
    # Preserve the existing PCA convention: qualifying fractional minutes round down.
    return int((total_minutes * share).to_integral_value(rounding=ROUND_FLOOR))


def summarize_simulation_values(
    values: list[Decimal],
) -> SimulationMetricSummary | None:
    if not values:
        return None
    ordered = sorted(values)
    count = len(ordered)
    p10_index = simulation_percentile_index(count, Decimal("0.10"))
    p90_index = simulation_percentile_index(count, Decimal("0.90"))
    if count % 2:
        median_value = ordered[count // 2]
    else:
        median_value = (ordered[count // 2 - 1] + ordered[count // 2]) / Decimal(2)
    return SimulationMetricSummary(
        mean=sum(ordered, ZERO) / Decimal(count),
        median=median_value,
        p10=ordered[p10_index],
        p90=ordered[p90_index],
        minimum=ordered[0],
        maximum=ordered[-1],
        sample_count=count,
    )


def simulation_percentile_index(count: int, percentile: Decimal) -> int:
    """Return the model's existing nearest-rank empirical percentile index."""
    if count <= 0 or not ZERO <= percentile <= ONE:
        raise ValueError("A positive sample count and percentile in [0, 1] are required")
    return max(0, ceil(percentile * count) - 1)


def _simulate_trial(
    request: PcaAnalysisRequest,
    trial_number: int,
    available_minutes: Decimal,
    *,
    capture_detail: bool,
    patient_month_sampler: Callable[
        [Random, PcaAnalysisRequest, int], _PatientCandidate | None
    ] = _sample_patient_month,
) -> _TrialOutcome:
    # Each trial has its own reproducible stream; global random state is untouched.
    rng = Random(request.random_seed + trial_number)
    if available_minutes == ZERO:
        return _TrialOutcome(
            complete=True,
            admitted_patients=0,
            session_count=0,
            used_minutes=ZERO,
            unused_minutes=ZERO,
            utilization=None,
            zero_workload_patients=0,
            qualifying_patients=0,
            qualifying_minutes=0,
            code_units={code: ZERO for code in MANAGEMENT_CODES},
            reference_reimbursement=ZERO,
            management_collections=ZERO,
            detail=(),
            detail_truncated=False,
        )

    used = ZERO
    admitted = 0
    sessions_total = 0
    zero_workload = 0
    qualifying_patients = 0
    qualifying_minutes_total = 0
    code_units = {code: ZERO for code in MANAGEMENT_CODES}
    code_reference_amounts = {code: ZERO for code in MANAGEMENT_CODES}
    reference_total = ZERO
    collections_total = ZERO
    generated_session_draws = 0
    detail_rows: list[PatientMonthDetail] = []
    detail_session_draws = 0
    detail_truncated = False

    for _candidate_index in range(MAX_CANDIDATES_PER_TRIAL):
        candidate = patient_month_sampler(
            rng, request, MAX_SESSION_DRAWS_PER_TRIAL - generated_session_draws
        )
        if candidate is None:
            return _TrialOutcome(
                False, admitted, sessions_total, used, available_minutes - used,
                used / available_minutes, zero_workload, qualifying_patients,
                qualifying_minutes_total, code_units, reference_total,
                collections_total, tuple(detail_rows), True,
            )
        if generated_session_draws + candidate.session_count > MAX_SESSION_DRAWS_PER_TRIAL:
            return _TrialOutcome(
                False, admitted, sessions_total, used, available_minutes - used,
                used / available_minutes, zero_workload, qualifying_patients,
                qualifying_minutes_total, code_units, reference_total,
                collections_total, tuple(detail_rows), True,
            )
        generated_session_draws += candidate.session_count

        # Zero-workload candidates are admitted and counted explicitly. The candidate
        # safety limit prevents an endless sequence from appearing to be capacity.
        if candidate.total_minutes > available_minutes - used:
            break
        used += candidate.total_minutes
        admitted += 1
        sessions_total += candidate.session_count
        if candidate.total_minutes == ZERO:
            zero_workload += 1

        qualifying_minutes = _round_qualifying_minutes(
            candidate.total_minutes, request.qualifying_management_time_share
        )
        if qualifying_minutes > 0:
            qualifying_patients += 1
        qualifying_minutes_total += qualifying_minutes
        patient_units = management_units_for_minutes(qualifying_minutes)
        patient_reference = sum((
            patient_units.get(code, ZERO) * request.management_code_prices[code]
            for code in MANAGEMENT_CODES
        ), ZERO)
        for code in MANAGEMENT_CODES:
            code_reference_amounts[code] += (
                patient_units.get(code, ZERO) * request.management_code_prices[code]
            )
        patient_collections = patient_reference * (
            request.management_service_eligibility
            * request.qualifying_live_interaction_eligibility
            * request.collection_realization
        )
        reference_total += patient_reference
        collections_total += patient_collections
        for code in MANAGEMENT_CODES:
            code_units[code] += patient_units.get(code, ZERO)

        if capture_detail:
            if len(detail_rows) < MAX_DETAIL_PATIENTS:
                remaining_detail_sessions = MAX_DETAIL_SESSION_DURATIONS - detail_session_draws
                stored_durations = candidate.session_minutes[:max(0, remaining_detail_sessions)]
                detail_session_draws += len(stored_durations)
                if len(stored_durations) != len(candidate.session_minutes):
                    detail_truncated = True
                detail_rows.append(PatientMonthDetail(
                    patient_id=admitted,
                    session_count=candidate.session_count,
                    session_minutes=stored_durations,
                    total_session_minutes=candidate.total_minutes,
                    qualifying_management_minutes=qualifying_minutes,
                    code_units=patient_units,
                    reference_reimbursement=patient_reference,
                    expected_management_collections=patient_collections,
                ))
            else:
                detail_truncated = True
    else:
        # Reaching the candidate limit without a nonfitting candidate is incomplete.
        return _TrialOutcome(
            False, admitted, sessions_total, used, available_minutes - used,
            used / available_minutes, zero_workload, qualifying_patients,
            qualifying_minutes_total, code_units, reference_total,
            collections_total, tuple(detail_rows), True,
        )

    return _TrialOutcome(
        True,
        admitted,
        sessions_total,
        used,
        available_minutes - used,
        used / available_minutes,
        zero_workload,
        qualifying_patients,
        qualifying_minutes_total,
        code_units,
        reference_total,
        collections_total,
        tuple(detail_rows),
        detail_truncated,
        code_reference_amounts,
    )


class RunPcaAnalysisUseCase:
    def execute(self, request: PcaAnalysisRequest) -> PcaAnalysisResponse:
        validate_request(request)
        paid_hours = request.weekly_paid_hours * request.weeks_per_month
        paid_minutes = paid_hours * MINUTES_PER_HOUR
        productive_minutes = paid_minutes * request.productive_time_fraction
        coordination_minutes = paid_minutes * request.coordination_time_fraction
        available_minutes = productive_minutes - coordination_minutes

        necessarily_zero_workload = (
            request.maximum_sessions_per_patient_month == 0
            or request.maximum_minutes_per_session == ZERO
        )
        metrics: dict[str, list[Decimal]] = {}
        code_unit_values = {code: [] for code in MANAGEMENT_CODES}
        code_reference_values = {code: [] for code in MANAGEMENT_CODES}
        valid_trials = 0
        incomplete_trials = 0
        selected_trial_number: int | None = None
        selected_trial_patients: tuple[PatientMonthDetail, ...] = ()
        selected_trial_detail_truncated = False
        ccc_fee_funding_trials: list[CccFeeFundingTrial] = []
        service_fee_trials: list[PcaServiceFeeTrialSource] = []
        management_trial_summaries: list[PcaManagementTrialSummary] = []

        if available_minutes == ZERO:
            zero_capacity_outcome = _TrialOutcome(
                True, 0, 0, ZERO, ZERO, None, 0, 0, 0,
                {code: ZERO for code in MANAGEMENT_CODES}, ZERO, ZERO, (), False,
            )
            for trial_number in range(1, request.simulation_trials + 1):
                valid_trials += 1
                if selected_trial_number is None:
                    selected_trial_number = trial_number
                values = _trial_metrics(request, zero_capacity_outcome, paid_hours)
                ccc_fee_funding_trials.append(_ccc_fee_funding_trial(
                    trial_number, request, zero_capacity_outcome
                ))
                service_fee_trials.append(_pca_service_fee_trial(
                    trial_number, paid_hours, request, zero_capacity_outcome
                ))
                management_trial_summaries.append(
                    _management_trial_summary(trial_number, zero_capacity_outcome)
                )
                for name, value in values.items():
                    if value is not None:
                        metrics.setdefault(name, []).append(value)
                for code in MANAGEMENT_CODES:
                    code_unit_values[code].append(ZERO)
                    code_reference_values[code].append(ZERO)
            simulation_status = "Zero available patient-session minutes; zero service capacity"
        elif necessarily_zero_workload:
            simulation_status = "Not estimable from a zero-workload assumption"
        else:
            for trial_number in range(1, request.simulation_trials + 1):
                outcome = _simulate_trial(
                    request,
                    trial_number,
                    available_minutes,
                    capture_detail=(selected_trial_number is None),
                )
                if not outcome.complete:
                    incomplete_trials += 1
                    continue
                valid_trials += 1
                if selected_trial_number is None:
                    selected_trial_number = trial_number
                    selected_trial_patients = outcome.detail
                    selected_trial_detail_truncated = outcome.detail_truncated
                values = _trial_metrics(request, outcome, paid_hours)
                ccc_fee_funding_trials.append(_ccc_fee_funding_trial(
                    trial_number, request, outcome
                ))
                service_fee_trials.append(_pca_service_fee_trial(
                    trial_number, paid_hours, request, outcome
                ))
                management_trial_summaries.append(
                    _management_trial_summary(trial_number, outcome)
                )
                for name, value in values.items():
                    if value is not None:
                        metrics.setdefault(name, []).append(value)
                for code in MANAGEMENT_CODES:
                    code_unit_values[code].append(outcome.code_units[code])
                    code_reference_values[code].append(
                        outcome.code_reference_amounts.get(code, ZERO)
                    )
            if valid_trials == 0:
                simulation_status = (
                    "No valid trials; all reached the safety limit"
                    if incomplete_trials
                    else "No valid trials"
                )
            elif incomplete_trials:
                simulation_status = "Summaries use valid trials only; some trials reached the safety limit"
            else:
                simulation_status = "Complete"

        summaries = {name: summary for name, values in metrics.items()
                     if (summary := summarize_simulation_values(values)) is not None}
        code_summaries = {
            code: summary
            for code, values in code_unit_values.items()
            if (summary := summarize_simulation_values(values)) is not None
        }
        code_reference_summaries = {
            code: summary
            for code, values in code_reference_values.items()
            if (summary := summarize_simulation_values(values)) is not None
        }
        alerta_share = ONE - request.practitioner_collection_share - request.ccc_collection_share
        return PcaAnalysisResponse(
            paid_hours=paid_hours,
            paid_minutes=paid_minutes,
            productive_minutes=productive_minutes,
            coordination_minutes=coordination_minutes,
            available_patient_minutes=available_minutes,
            valid_trial_count=valid_trials,
            incomplete_trial_count=incomplete_trials,
            requested_trial_count=request.simulation_trials,
            random_seed=request.random_seed,
            simulation_status=simulation_status,
            zero_workload_assumption=necessarily_zero_workload,
            summaries=summaries,
            code_unit_summaries=code_summaries,
            code_reference_summaries=code_reference_summaries,
            practitioner_collection_share=request.practitioner_collection_share,
            ccc_collection_share=request.ccc_collection_share,
            alerta_collection_share=alerta_share,
            bundled_fee_per_patient_month=request.bundled_fee_per_patient_month,
            selected_trial_number=selected_trial_number,
            selected_trial_patients=selected_trial_patients,
            selected_trial_detail_truncated=selected_trial_detail_truncated,
            ccc_fee_funding_trials=tuple(ccc_fee_funding_trials),
            service_fee_trials=tuple(service_fee_trials),
            management_trial_summaries=tuple(management_trial_summaries),
        )


def _ccc_fee_funding_trial(
    trial_number: int,
    request: PcaAnalysisRequest,
    outcome: _TrialOutcome,
) -> CccFeeFundingTrial:
    return CccFeeFundingTrial(
        trial_number=trial_number,
        expected_management_collections=outcome.management_collections,
        practitioner_receipts=(
            outcome.management_collections * request.practitioner_collection_share
        ),
        patient_count=outcome.admitted_patients,
    )


def _pca_service_fee_trial(
    trial_number: int,
    paid_hours: Decimal,
    request: PcaAnalysisRequest,
    outcome: _TrialOutcome,
) -> PcaServiceFeeTrialSource:
    return PcaServiceFeeTrialSource(
        trial_id=trial_number,
        patients_admitted=outcome.admitted_patients,
        paid_pca_hours=paid_hours,
        expected_management_collections=outcome.management_collections,
        practitioner_share=request.practitioner_collection_share,
        zero_workload_admitted_patients=outcome.zero_workload_patients,
    )


def _management_trial_summary(
    trial_number: int,
    outcome: _TrialOutcome,
) -> PcaManagementTrialSummary:
    return PcaManagementTrialSummary(
        trial_id=trial_number,
        patients_admitted=outcome.admitted_patients,
        code_units={code: outcome.code_units.get(code, ZERO) for code in MANAGEMENT_CODES},
        code_reference_amounts={
            code: outcome.code_reference_amounts.get(code, ZERO)
            for code in MANAGEMENT_CODES
        },
        reference_amount=outcome.reference_reimbursement,
        expected_collections=outcome.management_collections,
        delivered_sessions=outcome.session_count,
        total_patient_session_minutes=outcome.used_minutes,
        available_patient_session_minutes=(
            outcome.used_minutes + outcome.unused_minutes
        ),
    )


def _trial_metrics(
    request: PcaAnalysisRequest,
    outcome: _TrialOutcome,
    paid_hours: Decimal,
) -> dict[str, Decimal | None]:
    reference = outcome.reference_reimbursement
    collections = outcome.management_collections
    practitioner_receipts = collections * request.practitioner_collection_share
    ccc_receipts = collections * request.ccc_collection_share
    alerta_share = ONE - request.practitioner_collection_share - request.ccc_collection_share
    alerta_receipts = collections * alerta_share
    fixed_fee_receipts = request.bundled_fee_per_patient_month * outcome.admitted_patients
    post_practitioner = collections * (ONE - request.practitioner_collection_share)
    required_ccc_share = fixed_fee_receipts / collections if collections > ZERO else None
    share_exceeds_pool = (
        None if required_ccc_share is None
        else ONE if required_ccc_share > ONE - request.practitioner_collection_share
        else ZERO
    )
    return {
        "admitted_patients": Decimal(outcome.admitted_patients),
        "total_sessions": Decimal(outcome.session_count),
        "used_minutes": outcome.used_minutes,
        "unused_minutes": outcome.unused_minutes,
        "utilization": outcome.utilization,
        "zero_workload_patients": Decimal(outcome.zero_workload_patients),
        "qualifying_patients": Decimal(outcome.qualifying_patients),
        "qualifying_minutes": Decimal(outcome.qualifying_minutes),
        "average_sessions_per_patient": (
            Decimal(outcome.session_count) / Decimal(outcome.admitted_patients)
            if outcome.admitted_patients else None
        ),
        "average_minutes_per_session": (
            outcome.used_minutes / Decimal(outcome.session_count)
            if outcome.session_count else None
        ),
        "reference_reimbursement": reference,
        "management_collections": collections,
        "practitioner_receipts": practitioner_receipts,
        "ccc_share_receipts": ccc_receipts,
        "alerta_receipts": alerta_receipts,
        "fixed_fee_receipts": fixed_fee_receipts,
        "ccc_receipts_difference": ccc_receipts - fixed_fee_receipts,
        "required_ccc_share": required_ccc_share,
        "required_share_exceeds_pool": share_exceeds_pool,
        "post_practitioner_shortfall": max(ZERO, fixed_fee_receipts - post_practitioner),
        "ccc_share_receipts_per_patient": (
            ccc_receipts / Decimal(outcome.admitted_patients)
            if outcome.admitted_patients else None
        ),
        "fixed_fee_receipts_per_patient": (
            fixed_fee_receipts / Decimal(outcome.admitted_patients)
            if outcome.admitted_patients else None
        ),
        "ccc_share_receipts_per_paid_hour": (
            ccc_receipts / paid_hours if paid_hours > ZERO else None
        ),
        "fixed_fee_receipts_per_paid_hour": (
            fixed_fee_receipts / paid_hours if paid_hours > ZERO else None
        ),
    }


def validate_request(request: PcaAnalysisRequest) -> None:
    decimal_fields = (
        "weekly_paid_hours", "weeks_per_month", "productive_time_fraction",
        "coordination_time_fraction", "minimum_minutes_per_session",
        "mode_minutes_per_session", "maximum_minutes_per_session",
        "bundled_fee_per_patient_month", "practitioner_collection_share",
        "ccc_collection_share", "qualifying_management_time_share",
        "management_service_eligibility", "qualifying_live_interaction_eligibility",
        "collection_realization",
        "pca_hourly_wage",
    )
    for name in decimal_fields:
        value = getattr(request, name)
        if not isinstance(value, Decimal) or not value.is_finite():
            raise ValueError(f"{name.replace('_', ' ').capitalize()} must be finite")
    for name in (
        "weekly_paid_hours", "minimum_minutes_per_session",
        "mode_minutes_per_session", "maximum_minutes_per_session",
        "bundled_fee_per_patient_month",
        "pca_hourly_wage",
    ):
        if getattr(request, name) < ZERO:
            raise ValueError(f"{name.replace('_', ' ').capitalize()} must be nonnegative")
    if request.weeks_per_month <= ZERO:
        raise ValueError("Weeks per modeled month must be greater than zero")

    fractions = (
        "productive_time_fraction", "coordination_time_fraction",
        "practitioner_collection_share", "ccc_collection_share",
        "qualifying_management_time_share", "management_service_eligibility",
        "qualifying_live_interaction_eligibility", "collection_realization",
    )
    for name in fractions:
        if not ZERO <= getattr(request, name) <= ONE:
            raise ValueError(f"{name.replace('_', ' ').capitalize()} must be between 0 and 1")
    if request.coordination_time_fraction > request.productive_time_fraction:
        raise ValueError("Coordination time cannot exceed productive working time")
    if request.practitioner_collection_share + request.ccc_collection_share > ONE:
        raise ValueError("Practitioner and CCC collection shares cannot exceed 100% combined")
    count_fields = (
        "minimum_sessions_per_patient_month", "mode_sessions_per_patient_month",
        "maximum_sessions_per_patient_month", "random_seed", "simulation_trials",
    )
    for name in count_fields:
        value = getattr(request, name)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name.replace('_', ' ').capitalize()} must be a nonnegative integer")
    if request.minimum_sessions_per_patient_month > request.mode_sessions_per_patient_month:
        raise ValueError("Minimum sessions cannot exceed mode sessions")
    if request.mode_sessions_per_patient_month > request.maximum_sessions_per_patient_month:
        raise ValueError("Mode sessions cannot exceed maximum sessions")
    if request.minimum_minutes_per_session > request.mode_minutes_per_session:
        raise ValueError("Minimum duration cannot exceed mode duration")
    if request.mode_minutes_per_session > request.maximum_minutes_per_session:
        raise ValueError("Mode duration cannot exceed maximum duration")
    for name, value in (
        ("minimum sessions", request.minimum_sessions_per_patient_month),
        ("mode sessions", request.mode_sessions_per_patient_month),
        ("maximum sessions", request.maximum_sessions_per_patient_month),
        ("minimum session minutes", request.minimum_minutes_per_session),
        ("mode session minutes", request.mode_minutes_per_session),
        ("maximum session minutes", request.maximum_minutes_per_session),
    ):
        try:
            float_value = float(value)
        except (OverflowError, ValueError) as exc:
            raise ValueError(f"{name.capitalize()} is outside the simulation numeric range") from exc
        if not isfinite(float_value):
            raise ValueError(f"{name.capitalize()} is outside the simulation numeric range")
    if not 1 <= request.simulation_trials <= 5_000:
        raise ValueError("Simulation trials must be between 1 and 5000")

    for code in MANAGEMENT_CODES:
        price = request.management_code_prices.get(code)
        if not isinstance(price, Decimal) or not price.is_finite() or price < ZERO:
            raise ValueError(f"A finite nonnegative reference price is required for {code}")
    _validate_device_scenario_request(request)


def _validate_device_scenario_request(request: PcaAnalysisRequest) -> None:
    """Validate device-only fields after common PCA and management validation."""
    if not isinstance(request.include_device_service_scenario, bool):
        raise ValueError("Device-service scenario inclusion must be an explicit boolean")
    if not isinstance(request.device_day_band_weights, tuple) or len(
        request.device_day_band_weights
    ) != 3:
        raise ValueError("Exactly three device-day weights are required")

    weights = request.device_day_band_weights
    if not request.include_device_service_scenario:
        if any(
            not isinstance(weight, Decimal)
            or not weight.is_finite()
            or weight != ZERO
            for weight in weights
        ):
            raise ValueError(
                "Excluded device-service scenario requires three zero device-day weights"
            )
        if any(
            not isinstance(value, Decimal)
            or not value.is_finite()
            or value != ZERO
            for value in (
                request.device_service_eligibility,
                request.practitioner_device_collection_share,
                request.ccc_device_collection_share,
            )
        ):
            raise ValueError(
                "Excluded device-service scenario requires zero eligibility and allocation shares"
            )
        return

    for weight in weights:
        if not isinstance(weight, Decimal) or not weight.is_finite() or weight < ZERO:
            raise ValueError("Device-day weights must be finite and nonnegative")
    if sum(weights, ZERO) != ONE:
        raise ValueError("Device-day weights must sum to 1")

    for name, value in (
        ("device_service_eligibility", request.device_service_eligibility),
        (
            "practitioner_device_collection_share",
            request.practitioner_device_collection_share,
        ),
        ("ccc_device_collection_share", request.ccc_device_collection_share),
    ):
        if not isinstance(value, Decimal) or not value.is_finite() or not ZERO <= value <= ONE:
            raise ValueError(f"{name.replace('_', ' ').capitalize()} must be between 0 and 1")
    if (
        request.practitioner_device_collection_share
        + request.ccc_device_collection_share
        > ONE
    ):
        raise ValueError(
            "Practitioner and CCC device shares cannot exceed 100% combined"
        )

    for code in ("98985", "98977"):
        price = request.device_code_prices.get(code)
        if not isinstance(price, Decimal) or not price.is_finite() or price < ZERO:
            raise ValueError(f"A finite nonnegative reference price is required for {code}")
