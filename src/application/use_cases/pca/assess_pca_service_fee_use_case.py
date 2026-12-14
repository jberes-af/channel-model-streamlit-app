# src/application/use_cases/pca_model/assess_pca_service_fee_use_case.py

from decimal import Decimal

from src.application.use_cases.pca.pca_analysis_use_case import (
    summarize_simulation_values,
)
from src.application.use_cases.pca.pca_service_fee_dtos import (
    PcaServiceFeeAssessmentRequest,
    PcaServiceFeeAssessmentResponse,
    PcaServiceFeeMetricSummary,
    PcaServiceFeeTrialAssessment,
    PcaServiceFeeTrialSource,
)

ZERO = Decimal("0")
ONE = Decimal("1")


class AssessPcaServiceFeeUseCase:
    """Assess per-trial service-fee economics without rerunning PCA simulation."""

    def execute(
        self,
        request: PcaServiceFeeAssessmentRequest,
    ) -> PcaServiceFeeAssessmentResponse:
        validate_pca_service_fee_request(request)
        assessments = tuple(
            self._assess_trial(request, source)
            for source in request.source_trials
        )
        metrics: dict[str, list[Decimal]] = {}
        eligible: dict[str, int] = {}
        undefined: dict[str, int] = {}

        def record(name: str, value: Decimal | None) -> None:
            if value is not None:
                metrics.setdefault(name, []).append(value)

        for result in assessments:
            record("wage_expense", result.wage_expense)
            record("wage_only_cost_per_patient", result.wage_only_cost_per_patient)
            record(
                "proposed_fee_minus_wage_only_cost_per_patient",
                result.proposed_fee_minus_wage_only_cost_per_patient,
            )
            record("ccc_cost_per_patient", result.ccc_cost_per_patient)
            record("ccc_cost_supported_fee", result.cost_supported_fee)
            record(
                "proposed_fee_minus_cost_supported_fee",
                result.proposed_fee_minus_cost_supported_fee,
            )
            record("proposed_fee_receipts", result.proposed_fee_receipts)
            record("proposed_fee_receipts_per_paid_hour", result.proposed_fee_receipts_per_paid_hour)
            record("receipts_after_wages", result.receipts_after_wages)
            record("ccc_total_cost", result.ccc_total_cost)
            record("ccc_contribution", result.ccc_contribution)
            record("ccc_contribution_margin", result.ccc_contribution_margin)
            record("post_practitioner_pool", result.post_practitioner_pool)
            record("post_practitioner_pool_per_patient", result.post_practitioner_pool_per_patient)
            record("alerta_affordable_fee", result.alerta_affordable_fee)
            record(
                "proposed_fee_minus_alerta_affordable_fee",
                result.proposed_fee_minus_alerta_affordable_fee,
            )
            record("alerta_residual_after_proposed_fee", result.alerta_residual_after_proposed_fee)

        for name, values in metrics.items():
            eligible[name] = len(values)
        metric_names = (
            "wage_expense",
            "wage_only_cost_per_patient",
            "proposed_fee_minus_wage_only_cost_per_patient",
            "ccc_cost_per_patient",
            "ccc_cost_supported_fee",
            "proposed_fee_minus_cost_supported_fee",
            "proposed_fee_receipts",
            "proposed_fee_receipts_per_paid_hour",
            "receipts_after_wages",
            "ccc_total_cost",
            "ccc_contribution",
            "ccc_contribution_margin",
            "post_practitioner_pool",
            "post_practitioner_pool_per_patient",
            "alerta_affordable_fee",
            "proposed_fee_minus_alerta_affordable_fee",
            "alerta_residual_after_proposed_fee",
        )
        for name in metric_names:
            eligible.setdefault(name, 0)
        patient_denominator_metrics = (
            "wage_only_cost_per_patient",
            "proposed_fee_minus_wage_only_cost_per_patient",
            "post_practitioner_pool_per_patient",
            "alerta_affordable_fee",
            "proposed_fee_minus_alerta_affordable_fee",
            "alerta_residual_after_proposed_fee",
        )
        zero_patient_trials = sum(item.patients_admitted == 0 for item in assessments)
        for name in patient_denominator_metrics:
            undefined[name] = zero_patient_trials
        undefined["proposed_fee_receipts_per_paid_hour"] = sum(
            item.paid_pca_hours == ZERO for item in assessments
        )
        ccc_cost_assumptions_complete = all(value is not None for value in (
            request.labor_burden_fraction,
            request.other_ccc_variable_cost_per_patient,
            request.other_ccc_fixed_monthly_cost,
        ))
        if ccc_cost_assumptions_complete:
            undefined["ccc_cost_per_patient"] = zero_patient_trials
            undefined["ccc_cost_supported_fee"] = zero_patient_trials
            undefined["proposed_fee_minus_cost_supported_fee"] = zero_patient_trials
            if request.ccc_target_margin == ONE:
                undefined["ccc_cost_supported_fee"] += sum(
                    item.patients_admitted > 0 for item in assessments
                )
                undefined["proposed_fee_minus_cost_supported_fee"] += sum(
                    item.patients_admitted > 0 for item in assessments
                )
            undefined["ccc_contribution_margin"] = sum(
                item.proposed_fee_receipts == ZERO for item in assessments
            )
        cost_coverage = self._frequency(
            [item.fee_covers_ccc_costs for item in assessments]
        )
        target_margin = self._frequency(
            [item.proposed_fee_meets_ccc_target_margin for item in assessments]
        )
        alerta_contribution = self._frequency(
            [item.proposed_fee_leaves_alerta_contribution for item in assessments]
        )
        supported_within_alerta = self._frequency(
            [item.cost_supported_fee_within_alerta_ceiling for item in assessments]
        )
        boolean_metrics = {
            "fee_covers_ccc_costs": [item.fee_covers_ccc_costs for item in assessments],
            "proposed_fee_meets_ccc_target_margin": [
                item.proposed_fee_meets_ccc_target_margin for item in assessments
            ],
            "proposed_fee_leaves_alerta_contribution": [
                item.proposed_fee_leaves_alerta_contribution for item in assessments
            ],
            "cost_supported_fee_within_alerta_ceiling": [
                item.cost_supported_fee_within_alerta_ceiling for item in assessments
            ],
        }
        for name, values in boolean_metrics.items():
            eligible[name] = sum(value is not None for value in values)
        unavailable_assumptions = {
            "ccc_cost_metrics": (
                len(assessments)
                if any(value is None for value in (
                    request.labor_burden_fraction,
                    request.other_ccc_variable_cost_per_patient,
                    request.other_ccc_fixed_monthly_cost,
                ))
                else 0
            ),
            "alerta_affordability_metrics": (
                len(assessments)
                if request.alerta_delivery_cost_per_patient is None
                or request.alerta_required_contribution_per_patient is None
                else 0
            ),
        }
        both_values = [
            item.proposed_fee_meets_ccc_target_margin
            and item.proposed_fee_leaves_alerta_contribution
            for item in assessments
            if item.proposed_fee_meets_ccc_target_margin is not None
            and item.proposed_fee_leaves_alerta_contribution is not None
        ]

        return PcaServiceFeeAssessmentResponse(
            source_simulation_id=request.source_simulation_id,
            valid_source_trial_count=request.source_simulation_valid_trial_count,
            incomplete_source_trial_count=request.source_simulation_incomplete_trial_count,
            request=request,
            trial_assessments=assessments,
            metric_summaries={
                name: PcaServiceFeeMetricSummary(
                    mean=summary.mean,
                    median=summary.median,
                    p10=summary.p10,
                    p90=summary.p90,
                    minimum=summary.minimum,
                    maximum=summary.maximum,
                    sample_count=summary.sample_count,
                )
                for name, values in metrics.items()
                if (summary := summarize_simulation_values(values)) is not None
            },
            eligible_trial_counts=eligible,
            undefined_denominator_counts=undefined,
            unavailable_assumption_counts=unavailable_assumptions,
            ccc_cost_coverage_percentage=cost_coverage,
            ccc_target_margin_percentage=target_margin,
            alerta_contribution_percentage=alerta_contribution,
            cost_supported_fee_within_alerta_ceiling_percentage=supported_within_alerta,
            both_parties_requirements_percentage=(
                Decimal(sum(both_values)) / Decimal(len(both_values))
                if both_values
                else None
            ),
            both_parties_eligible_trial_count=len(both_values),
        )

    @staticmethod
    def _frequency(values: list[bool | None]) -> Decimal | None:
        eligible = [value for value in values if value is not None]
        if not eligible:
            return None
        return Decimal(sum(eligible)) / Decimal(len(eligible))

    @staticmethod
    def _assess_trial(
        request: PcaServiceFeeAssessmentRequest,
        source: PcaServiceFeeTrialSource,
    ) -> PcaServiceFeeTrialAssessment:
        wage_expense = source.paid_pca_hours * request.pca_hourly_wage
        wage_only_cost = (
            wage_expense / Decimal(source.patients_admitted)
            if source.patients_admitted > 0
            else None
        )
        costs_specified = all(value is not None for value in (
            request.labor_burden_fraction,
            request.other_ccc_variable_cost_per_patient,
            request.other_ccc_fixed_monthly_cost,
        ))
        total_cost: Decimal | None = None
        cost_per_patient: Decimal | None = None
        cost_supported_fee: Decimal | None = None
        if costs_specified:
            total_cost = (
                wage_expense * (ONE + request.labor_burden_fraction)
                + Decimal(source.patients_admitted)
                * request.other_ccc_variable_cost_per_patient
                + request.other_ccc_fixed_monthly_cost
            )
            if source.patients_admitted > 0:
                cost_per_patient = total_cost / Decimal(source.patients_admitted)
                if request.ccc_target_margin < ONE:
                    cost_supported_fee = cost_per_patient / (
                        ONE - request.ccc_target_margin
                    )

        fee_receipts = (
            Decimal(source.patients_admitted)
            * request.proposed_ccc_fee_per_patient
        )
        receipts_per_hour = (
            fee_receipts / source.paid_pca_hours
            if source.paid_pca_hours > ZERO
            else None
        )
        after_wages = fee_receipts - wage_expense
        contribution = fee_receipts - total_cost if total_cost is not None else None
        margin = (
            contribution / fee_receipts
            if contribution is not None and fee_receipts > ZERO
            else None
        )
        pool = source.expected_management_collections * (
            ONE - source.practitioner_share
        )
        pool_per_patient = (
            pool / Decimal(source.patients_admitted)
            if source.patients_admitted > 0
            else None
        )
        alerta_inputs_specified = (
            request.alerta_delivery_cost_per_patient is not None
            and request.alerta_required_contribution_per_patient is not None
        )
        affordable = (
            pool_per_patient
            - request.alerta_delivery_cost_per_patient
            - request.alerta_required_contribution_per_patient
            if pool_per_patient is not None and alerta_inputs_specified
            else None
        )
        fee_minus_wage_only = (
            request.proposed_ccc_fee_per_patient - wage_only_cost
            if wage_only_cost is not None
            else None
        )
        fee_minus_cost_supported = (
            request.proposed_ccc_fee_per_patient - cost_supported_fee
            if cost_supported_fee is not None
            else None
        )
        fee_minus_alerta_ceiling = (
            request.proposed_ccc_fee_per_patient - affordable
            if affordable is not None
            else None
        )
        alerta_residual = (
            pool_per_patient
            - request.proposed_ccc_fee_per_patient
            - request.alerta_delivery_cost_per_patient
            if pool_per_patient is not None
            and request.alerta_delivery_cost_per_patient is not None
            else None
        )
        covers_costs = (
            fee_receipts >= total_cost if total_cost is not None else None
        )
        meets_target = (
            margin >= request.ccc_target_margin
            if margin is not None
            else None
        )
        leaves_alerta = (
            alerta_residual >= request.alerta_required_contribution_per_patient
            if alerta_residual is not None
            and request.alerta_required_contribution_per_patient is not None
            else None
        )
        supported_within_alerta = (
            cost_supported_fee <= affordable
            if cost_supported_fee is not None and affordable is not None
            else None
        )
        statuses = []
        if source.patients_admitted == 0:
            statuses.append("zero admitted patients; per-patient metrics unavailable")
        if source.paid_pca_hours == ZERO:
            statuses.append("zero paid hours; receipts per paid hour unavailable")
        if not costs_specified:
            statuses.append("additional CCC costs not fully estimated")
        if request.ccc_target_margin == ONE:
            statuses.append("100% target margin has no finite cost-supported fee")
        if not alerta_inputs_specified:
            statuses.append("AF delivery cost or required contribution not estimated")
        return PcaServiceFeeTrialAssessment(
            trial_id=source.trial_id,
            patients_admitted=source.patients_admitted,
            paid_pca_hours=source.paid_pca_hours,
            expected_management_collections=source.expected_management_collections,
            practitioner_share=source.practitioner_share,
            post_practitioner_pool=pool,
            wage_expense=wage_expense,
            wage_only_cost_per_patient=wage_only_cost,
            proposed_fee_minus_wage_only_cost_per_patient=fee_minus_wage_only,
            ccc_total_cost=total_cost,
            ccc_cost_per_patient=cost_per_patient,
            cost_supported_fee=cost_supported_fee,
            proposed_fee_minus_cost_supported_fee=fee_minus_cost_supported,
            proposed_fee_receipts=fee_receipts,
            proposed_fee_receipts_per_paid_hour=receipts_per_hour,
            receipts_after_wages=after_wages,
            ccc_contribution=contribution,
            ccc_contribution_margin=margin,
            post_practitioner_pool_per_patient=pool_per_patient,
            alerta_affordable_fee=affordable,
            proposed_fee_minus_alerta_affordable_fee=fee_minus_alerta_ceiling,
            alerta_residual_after_proposed_fee=alerta_residual,
            fee_covers_ccc_costs=covers_costs,
            proposed_fee_meets_ccc_target_margin=meets_target,
            proposed_fee_leaves_alerta_contribution=leaves_alerta,
            cost_supported_fee_within_alerta_ceiling=supported_within_alerta,
            status="; ".join(statuses) if statuses else "Calculated",
        )


def validate_pca_service_fee_request(
    request: PcaServiceFeeAssessmentRequest,
) -> None:
    if (
        isinstance(request.source_simulation_id, bool)
        or not isinstance(request.source_simulation_id, int)
        or request.source_simulation_id < 1
    ):
        raise ValueError("A successful source simulation is required.")
    if (
        isinstance(request.source_simulation_random_seed, bool)
        or not isinstance(request.source_simulation_random_seed, int)
    ):
        raise ValueError("Source random seed must be an integer.")
    if (
        isinstance(request.source_simulation_requested_trial_count, bool)
        or not isinstance(request.source_simulation_requested_trial_count, int)
        or request.source_simulation_requested_trial_count < 0
    ):
        raise ValueError("Requested source trial count must be a nonnegative integer.")
    if (
        isinstance(request.source_simulation_incomplete_trial_count, bool)
        or not isinstance(request.source_simulation_incomplete_trial_count, int)
        or request.source_simulation_incomplete_trial_count < 0
    ):
        raise ValueError("Incomplete source trial count cannot be negative.")
    if (
        isinstance(request.source_simulation_valid_trial_count, bool)
        or not isinstance(request.source_simulation_valid_trial_count, int)
        or request.source_simulation_valid_trial_count < 0
    ):
        raise ValueError("Valid source trial count must be a nonnegative integer.")
    if request.source_simulation_valid_trial_count != len(request.source_trials):
        raise ValueError("Source trial details must match the valid trial count.")
    if (
        request.source_simulation_valid_trial_count
        + request.source_simulation_incomplete_trial_count
        > request.source_simulation_requested_trial_count
    ):
        raise ValueError("Source valid and incomplete trial counts exceed requested trials.")
    _validate_nonnegative("Source simulation fee benchmark", request.source_simulation_fee_benchmark)
    if not request.ccc_target_margin.is_finite():
        raise ValueError("CCC target margin must be finite.")
    if request.ccc_target_margin < ZERO or request.ccc_target_margin > ONE:
        raise ValueError("CCC target margin must be from 0% through 100%.")
    for name, value in (
        ("PCA hourly wage", request.pca_hourly_wage),
        ("Proposed CCC fee", request.proposed_ccc_fee_per_patient),
    ):
        _validate_nonnegative(name, value)
    for name, value in (
        ("Labor burden", request.labor_burden_fraction),
        ("Other CCC variable cost", request.other_ccc_variable_cost_per_patient),
        ("Other CCC fixed cost", request.other_ccc_fixed_monthly_cost),
        ("AF delivery cost", request.alerta_delivery_cost_per_patient),
        ("AF required contribution", request.alerta_required_contribution_per_patient),
    ):
        if value is not None:
            _validate_nonnegative(name, value)
    trial_ids: set[int] = set()
    for trial in request.source_trials:
        if (
            isinstance(trial.trial_id, bool)
            or not isinstance(trial.trial_id, int)
            or trial.trial_id < 1
            or trial.trial_id in trial_ids
        ):
            raise ValueError("Source trial IDs must be unique positive integers.")
        trial_ids.add(trial.trial_id)
        if (
            isinstance(trial.patients_admitted, bool)
            or not isinstance(trial.patients_admitted, int)
            or trial.patients_admitted < 0
        ):
            raise ValueError("Admitted patient counts cannot be negative.")
        _validate_nonnegative("Paid PCA hours", trial.paid_pca_hours)
        _validate_nonnegative(
            "Expected management collections", trial.expected_management_collections
        )
        if not trial.practitioner_share.is_finite() or not ZERO <= trial.practitioner_share <= ONE:
            raise ValueError("Practitioner share must be from 0% through 100%.")


def _validate_nonnegative(name: str, value: Decimal) -> None:
    if not value.is_finite() or value < ZERO:
        raise ValueError(f"{name} must be finite and nonnegative.")
