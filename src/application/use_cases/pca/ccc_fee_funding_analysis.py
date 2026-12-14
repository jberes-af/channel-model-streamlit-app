# src/application/use_cases/pca_model/ccc_fee_funding_analysis.py

from dataclasses import dataclass
from decimal import Decimal

from src.application.use_cases.pca.ccc_fee_funding_dtos import CccFeeFundingTrial
from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary
from src.application.use_cases.pca.pca_analysis_use_case import (
    simulation_percentile_index,
    summarize_simulation_values,
)

ZERO = Decimal("0")
ONE = Decimal("1")


@dataclass(frozen=True)
class CccFeeFundingCurvePoint:
    allocation_fraction: Decimal
    p10_receipts_per_patient: Decimal
    median_receipts_per_patient: Decimal
    p90_receipts_per_patient: Decimal


@dataclass(frozen=True)
class CccFeeRequiredAllocationSummary:
    p10: Decimal | None
    median: Decimal | None
    p90: Decimal | None
    finite_trial_count: int
    unbounded_trial_count: int


@dataclass(frozen=True)
class CccFeeFundingAnalysisResult:
    fee_per_patient_month: Decimal
    valid_trial_count: int
    incomplete_trial_count: int
    positive_patient_trial_count: int
    zero_patient_trial_count: int
    required_allocation_summary: CccFeeRequiredAllocationSummary | None
    fundable_trial_count: int
    fundable_trial_percentage: Decimal | None
    available_pool_per_patient_summary: SimulationMetricSummary | None
    curve: tuple[CccFeeFundingCurvePoint, ...]
    median_line_intersection_fraction: Decimal | None


class CccFeeFundingAnalysisService:
    """Analyze fee funding from each valid trial's post-practitioner pool."""

    def analyze(
        self,
        trials: tuple[CccFeeFundingTrial, ...],
        fee_per_patient_month: Decimal,
        incomplete_trial_count: int,
    ) -> CccFeeFundingAnalysisResult:
        self._validate_inputs(trials, fee_per_patient_month, incomplete_trial_count)

        positive_patient_trials = tuple(trial for trial in trials if trial.patient_count > 0)
        zero_patient_trial_count = len(trials) - len(positive_patient_trials)
        available_per_patient: list[Decimal] = []
        required_allocations: list[Decimal | None] = []
        fundable_trial_count = 0

        for trial in positive_patient_trials:
            available_pool = (
                trial.expected_management_collections - trial.practitioner_receipts
            )
            per_patient_pool = available_pool / Decimal(trial.patient_count)
            available_per_patient.append(per_patient_pool)

            fee_total = fee_per_patient_month * Decimal(trial.patient_count)
            if available_pool >= fee_total:
                fundable_trial_count += 1

            if fee_per_patient_month == ZERO:
                required_allocations.append(ZERO)
            elif available_pool == ZERO:
                required_allocations.append(None)
            else:
                required_allocations.append(fee_total / available_pool)

        curve = self._build_curve(available_per_patient)
        available_summary = summarize_simulation_values(available_per_patient)
        required_summary = self._summarize_required_allocations(required_allocations)
        positive_count = len(positive_patient_trials)
        intersection = self._median_line_intersection(
            fee_per_patient_month,
            available_summary.median if available_summary is not None else None,
        )

        return CccFeeFundingAnalysisResult(
            fee_per_patient_month=fee_per_patient_month,
            valid_trial_count=len(trials),
            incomplete_trial_count=incomplete_trial_count,
            positive_patient_trial_count=positive_count,
            zero_patient_trial_count=zero_patient_trial_count,
            required_allocation_summary=required_summary,
            fundable_trial_count=fundable_trial_count,
            fundable_trial_percentage=(
                Decimal(fundable_trial_count) / Decimal(positive_count)
                if positive_count
                else None
            ),
            available_pool_per_patient_summary=available_summary,
            curve=curve,
            median_line_intersection_fraction=intersection,
        )

    @staticmethod
    def _summarize_required_allocations(
        values: list[Decimal | None],
    ) -> CccFeeRequiredAllocationSummary | None:
        if not values:
            return None
        finite_values = sorted(value for value in values if value is not None)
        unbounded_count = len(values) - len(finite_values)
        ordered: list[Decimal | None] = [*finite_values, *([None] * unbounded_count)]
        p10 = ordered[simulation_percentile_index(len(ordered), Decimal("0.10"))]
        p90 = ordered[simulation_percentile_index(len(ordered), Decimal("0.90"))]
        if len(ordered) % 2:
            median = ordered[len(ordered) // 2]
        else:
            lower = ordered[len(ordered) // 2 - 1]
            upper = ordered[len(ordered) // 2]
            median = (
                (lower + upper) / Decimal(2)
                if lower is not None and upper is not None
                else None
            )
        return CccFeeRequiredAllocationSummary(
            p10=p10,
            median=median,
            p90=p90,
            finite_trial_count=len(finite_values),
            unbounded_trial_count=unbounded_count,
        )

    @staticmethod
    def _build_curve(
        available_pool_per_patient: list[Decimal],
    ) -> tuple[CccFeeFundingCurvePoint, ...]:
        if not available_pool_per_patient:
            return ()

        points = []
        for percentage in range(101):
            allocation = Decimal(percentage) / Decimal(100)
            receipts = [pool * allocation for pool in available_pool_per_patient]
            summary = summarize_simulation_values(receipts)
            if summary is None:
                continue
            points.append(CccFeeFundingCurvePoint(
                allocation_fraction=allocation,
                p10_receipts_per_patient=summary.p10,
                median_receipts_per_patient=summary.median,
                p90_receipts_per_patient=summary.p90,
            ))
        return tuple(points)

    @staticmethod
    def _median_line_intersection(
        fee: Decimal,
        median_available_per_patient: Decimal | None,
    ) -> Decimal | None:
        if median_available_per_patient is None:
            return None
        if median_available_per_patient == ZERO:
            return ZERO if fee == ZERO else None
        fraction = fee / median_available_per_patient
        return fraction if ZERO <= fraction <= ONE else None

    @staticmethod
    def _validate_inputs(
        trials: tuple[CccFeeFundingTrial, ...],
        fee: Decimal,
        incomplete_trial_count: int,
    ) -> None:
        if not isinstance(fee, Decimal) or not fee.is_finite() or fee < ZERO:
            raise ValueError("CCC fee benchmark must be a finite nonnegative amount")
        if (
            isinstance(incomplete_trial_count, bool)
            or not isinstance(incomplete_trial_count, int)
            or incomplete_trial_count < 0
        ):
            raise ValueError("Incomplete trial count must be a nonnegative integer")

        seen_trial_numbers: set[int] = set()
        for trial in trials:
            if (
                isinstance(trial.trial_number, bool)
                or not isinstance(trial.trial_number, int)
                or trial.trial_number < 1
                or trial.trial_number in seen_trial_numbers
            ):
                raise ValueError("Trial identities must be unique positive integers")
            seen_trial_numbers.add(trial.trial_number)
            if (
                isinstance(trial.patient_count, bool)
                or not isinstance(trial.patient_count, int)
                or trial.patient_count < 0
            ):
                raise ValueError("Trial patient count must be a nonnegative integer")
            for amount in (
                trial.expected_management_collections,
                trial.practitioner_receipts,
            ):
                if not isinstance(amount, Decimal) or not amount.is_finite() or amount < ZERO:
                    raise ValueError("Trial collections must be finite nonnegative amounts")
            if trial.practitioner_receipts > trial.expected_management_collections:
                raise ValueError("Practitioner receipts cannot exceed management collections")
