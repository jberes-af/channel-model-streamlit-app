# src/application/use_cases/pca_model/compare_pca_scenarios_use_case.py

from dataclasses import dataclass, replace
from decimal import Decimal

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisRequest,
    PcaAnalysisResponse,
    SimulationMetricSummary,
)
from src.application.use_cases.pca.pca_analysis_use_case import (
    RunPcaAnalysisUseCase,
    summarize_simulation_values,
    validate_request,
)
from src.application.use_cases.pca.model_pca_device_service_scenario import (
    ModelPcaDeviceServiceScenario,
)
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceServiceRequest,
)
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioAllocation,
    PcaScenarioComparisonRequest,
    PcaScenarioComparisonResponse,
    PcaScenarioResult,
)
from src.application.use_cases.pca.compare_pca_payment_arrangements_use_case import (
    ComparePcaPaymentArrangementsUseCase,
)
from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentComparisonRequest,
    PcaPaymentScenarioSource,
)

ZERO = Decimal("0")
ONE = Decimal("1")
EXCLUDED_WEIGHTS = (ZERO, ZERO, ZERO)
DEVICE_MODES = ("off", "on", "both")


@dataclass(frozen=True)
class _ScenarioSpec:
    session_count_mode: int
    session_duration_mode: Decimal
    device_on: bool
    management_allocation: PcaScenarioAllocation
    device_allocation: PcaScenarioAllocation | None


class ComparePcaScenariosUseCase:
    """Compare fee funding scenarios while reusing each distinct workload run."""

    def __init__(
        self,
        simulator: RunPcaAnalysisUseCase | None = None,
        device_service: ModelPcaDeviceServiceScenario | None = None,
        payment_arrangements: ComparePcaPaymentArrangementsUseCase | None = None,
    ) -> None:
        self._simulator = simulator or RunPcaAnalysisUseCase()
        self._device_service = device_service or ModelPcaDeviceServiceScenario()
        self._payment_arrangements = (
            payment_arrangements or ComparePcaPaymentArrangementsUseCase()
        )

    def count_scenarios(self, request: PcaScenarioComparisonRequest) -> int:
        _validate_request(request, enforce_maximum=False)
        return len(_scenario_specs(request))

    def count_payment_arrangements(
        self, request: PcaScenarioComparisonRequest
    ) -> tuple[int, int, int, int]:
        _validate_request(request, enforce_maximum=False)
        specs = _scenario_specs(request)
        benchmark_ids = {_payment_benchmark_id(spec, request) for spec in specs}
        candidate_count = len(specs) * len(request.fixed_fee_candidates)
        overlaps = sum(
            1
            for spec in specs
            for fee in request.fixed_fee_candidates
            if fee == request.payment_benchmark_fee
            and spec.management_allocation.ccc_share == ZERO
            and (
                not spec.device_on
                or (spec.device_allocation is not None
                    and spec.device_allocation.ccc_share == ZERO)
            )
        )
        total = candidate_count + len(benchmark_ids) - overlaps
        return candidate_count, len(benchmark_ids), total, overlaps

    def execute(
        self, request: PcaScenarioComparisonRequest
    ) -> PcaScenarioComparisonResponse:
        _validate_request(request)
        specs = _scenario_specs(request)
        if len(specs) > request.maximum_scenarios:
            raise ValueError(
                f"Scenario grid has {len(specs)} scenarios; configured maximum is "
                f"{request.maximum_scenarios}. Reduce the selected candidates."
            )
        _, _, arrangement_count, _ = (
            self.count_payment_arrangements(request)
        )
        if arrangement_count > request.maximum_payment_arrangements:
            raise ValueError(
                f"Payment arrangement grid has {arrangement_count} distinct "
                f"arrangements; configured maximum is "
                f"{request.maximum_payment_arrangements}. Reduce selected fees "
                "or allocation candidates."
            )

        base = request.base_request
        workload_modes = tuple(dict.fromkeys(
            (spec.session_count_mode, spec.session_duration_mode) for spec in specs
        ))
        results: list[PcaScenarioResult] = []
        candidate_sources: list[PcaPaymentScenarioSource] = []
        benchmark_sources: dict[str, PcaPaymentScenarioSource] = {}
        for count_mode, duration_mode in workload_modes:
            workload_request = replace(
                base,
                mode_sessions_per_patient_month=count_mode,
                mode_minutes_per_session=duration_mode,
                simulation_trials=request.trials_per_scenario,
            )
            # The core use case uses Random(seed + trial_number). Reusing this
            # response for all allocation/device variants pairs identical trial
            # streams without rerunning or retaining patient-level detail.
            workload_response = self._simulator.execute(workload_request)
            for spec in specs:
                if (
                    spec.session_count_mode != count_mode
                    or spec.session_duration_mode != duration_mode
                ):
                    continue
                scenario_request = _request_for_spec(
                    workload_request,
                    spec,
                    device_day_band_weights=request.device_day_band_weights,
                    device_service_eligibility=request.device_service_eligibility,
                )
                validate_request(scenario_request)
                device_request = _device_service_request(
                    scenario_request, workload_response
                )
                component_result = self._device_service.execute(device_request)
                results.append(_summarize_scenario(
                    spec,
                    workload_response,
                    component_result.trials,
                    base.bundled_fee_per_patient_month,
                ))
                candidate_sources.append(_payment_source(
                    scenario_request,
                    spec,
                    workload_response,
                    component_result.trials,
                    request,
                ))

            matched_specs = tuple(
                spec for spec in specs
                if spec.session_count_mode == count_mode
                and spec.session_duration_mode == duration_mode
            )
            for benchmark_spec in _benchmark_specs(matched_specs):
                benchmark_source = _payment_benchmark_source(
                    workload_request,
                    benchmark_spec,
                    workload_response,
                    request,
                    self._device_service,
                )
                benchmark_sources[benchmark_source.benchmark_id] = benchmark_source

        payment_response = self._payment_arrangements.execute(
            PcaPaymentComparisonRequest(
                fixed_fee_candidates=request.fixed_fee_candidates,
                benchmark_fee=request.payment_benchmark_fee,
                candidate_sources=tuple(candidate_sources),
                benchmark_sources=tuple(benchmark_sources.values()),
            )
        )

        ranked = tuple(sorted(results, key=_funding_rank, reverse=True))
        return PcaScenarioComparisonResponse(
            random_seed=base.random_seed,
            trials_per_scenario=request.trials_per_scenario,
            fee_per_patient_month=base.bundled_fee_per_patient_month,
            fee_denominator_description=(
                "Admitted patients in each valid trial; zero-patient trials are excluded "
                "from per-patient funding metrics."
            ),
            scenario_count=len(ranked),
            scenarios=ranked,
            payment_comparison=payment_response,
        )


def _request_for_spec(
    base: PcaAnalysisRequest,
    spec: _ScenarioSpec,
    *,
    device_day_band_weights: tuple[Decimal, Decimal, Decimal],
    device_service_eligibility: Decimal,
) -> PcaAnalysisRequest:
    device_allocation = spec.device_allocation
    return replace(
        base,
        practitioner_collection_share=spec.management_allocation.practitioner_share,
        ccc_collection_share=spec.management_allocation.ccc_share,
        include_device_service_scenario=spec.device_on,
        device_day_band_weights=(device_day_band_weights if spec.device_on else EXCLUDED_WEIGHTS),
        device_service_eligibility=(device_service_eligibility if spec.device_on else ZERO),
        practitioner_device_collection_share=(
            device_allocation.practitioner_share if device_allocation else ZERO
        ),
        ccc_device_collection_share=(device_allocation.ccc_share if device_allocation else ZERO),
    )


def _benchmark_specs(
    specs: tuple[_ScenarioSpec, ...],
) -> tuple[_ScenarioSpec, ...]:
    benchmarks: dict[str, _ScenarioSpec] = {}
    for spec in specs:
        benchmark = _ScenarioSpec(
            session_count_mode=spec.session_count_mode,
            session_duration_mode=spec.session_duration_mode,
            device_on=spec.device_on,
            management_allocation=PcaScenarioAllocation(
                practitioner_share=spec.management_allocation.practitioner_share,
                ccc_share=ZERO,
            ),
            device_allocation=(
                PcaScenarioAllocation(
                    practitioner_share=spec.device_allocation.practitioner_share,
                    ccc_share=ZERO,
                ) if spec.device_on and spec.device_allocation else None
            ),
        )
        key = (
            benchmark.session_count_mode,
            benchmark.session_duration_mode,
            benchmark.device_on,
            benchmark.management_allocation.practitioner_share,
            benchmark.device_allocation.practitioner_share
            if benchmark.device_allocation else ZERO,
        )
        benchmarks.setdefault(str(key), benchmark)
    return tuple(benchmarks.values())


def _payment_benchmark_id(
    spec: _ScenarioSpec,
    request: PcaScenarioComparisonRequest,
) -> str:
    device_allocation = spec.device_allocation
    weights = request.device_day_band_weights if spec.device_on else EXCLUDED_WEIGHTS
    eligibility = request.device_service_eligibility if spec.device_on else ZERO
    values = (
        spec.session_count_mode,
        spec.session_duration_mode,
        "on" if spec.device_on else "off",
        spec.management_allocation.practitioner_share,
        device_allocation.practitioner_share if device_allocation else ZERO,
        *weights,
        eligibility,
    )
    return "benchmark|" + "|".join(str(value) for value in values)


def _payment_source(
    scenario_request: PcaAnalysisRequest,
    spec: _ScenarioSpec,
    workload_response: PcaAnalysisResponse,
    device_trials,
    comparison_request: PcaScenarioComparisonRequest,
) -> PcaPaymentScenarioSource:
    device_allocation = spec.device_allocation
    device_practitioner = (
        device_allocation.practitioner_share if device_allocation else ZERO
    )
    device_ccc = device_allocation.ccc_share if device_allocation else ZERO
    benchmark_id = _payment_benchmark_id(spec, comparison_request)
    scenario_id = "candidate|" + "|".join(str(value) for value in (
        spec.session_count_mode,
        spec.session_duration_mode,
        "on" if spec.device_on else "off",
        spec.management_allocation.practitioner_share,
        spec.management_allocation.ccc_share,
        device_practitioner,
        device_ccc,
    ))
    return PcaPaymentScenarioSource(
        scenario_id=scenario_id,
        benchmark_id=benchmark_id,
        session_count_mode=spec.session_count_mode,
        session_duration_mode=spec.session_duration_mode,
        device_monitoring="On" if spec.device_on else "Off",
        management_practitioner_share=spec.management_allocation.practitioner_share,
        management_ccc_share=spec.management_allocation.ccc_share,
        device_practitioner_share=device_practitioner,
        device_ccc_share=device_ccc,
        include_device=spec.device_on,
        device_day_band_weights=scenario_request.device_day_band_weights,
        device_service_eligibility=scenario_request.device_service_eligibility,
        source_simulation_id=0,
        random_seed=workload_response.random_seed,
        requested_trial_count=workload_response.requested_trial_count,
        incomplete_trial_count=workload_response.incomplete_trial_count,
        paid_hours=scenario_request.weekly_paid_hours * scenario_request.weeks_per_month,
        hourly_wage=scenario_request.pca_hourly_wage,
        management_trials=workload_response.management_trial_summaries,
        device_trials=tuple(device_trials),
    )


def _payment_benchmark_source(
    workload_request: PcaAnalysisRequest,
    spec: _ScenarioSpec,
    workload_response: PcaAnalysisResponse,
    comparison_request: PcaScenarioComparisonRequest,
    device_service: ModelPcaDeviceServiceScenario,
) -> PcaPaymentScenarioSource:
    scenario_request = _request_for_spec(
        workload_request,
        spec,
        device_day_band_weights=comparison_request.device_day_band_weights,
        device_service_eligibility=comparison_request.device_service_eligibility,
    )
    validate_request(scenario_request)
    component_result = device_service.execute(
        _device_service_request(scenario_request, workload_response)
    )
    return _payment_source(
        scenario_request,
        spec,
        workload_response,
        component_result.trials,
        comparison_request,
    )


def _device_service_request(
    request: PcaAnalysisRequest,
    response: PcaAnalysisResponse,
) -> PcaDeviceServiceRequest:
    return PcaDeviceServiceRequest(
        include_device_service_scenario=request.include_device_service_scenario,
        device_day_band_weights=request.device_day_band_weights,
        device_service_eligibility=request.device_service_eligibility,
        collection_realization=request.collection_realization,
        practitioner_device_collection_share=(
            request.practitioner_device_collection_share
        ),
        ccc_device_collection_share=request.ccc_device_collection_share,
        practitioner_management_collection_share=request.practitioner_collection_share,
        ccc_management_collection_share=request.ccc_collection_share,
        management_collection_factor=(
            request.management_service_eligibility
            * request.qualifying_live_interaction_eligibility
            * request.collection_realization
        ),
        code_prices=request.device_code_prices,
        management_trials=response.management_trial_summaries,
    )


def _summarize_scenario(
    spec: _ScenarioSpec,
    workload_response: PcaAnalysisResponse,
    trials,
    fee: Decimal,
) -> PcaScenarioResult:
    positive_trials = tuple(trial for trial in trials if trial.patients_admitted > 0)
    zero_patient_count = len(trials) - len(positive_trials)
    ccc_per_patient: list[Decimal] = []
    funding_surplus_per_patient: list[Decimal] = []
    ccc_management_per_patient: list[Decimal] = []
    ccc_device_per_patient: list[Decimal] = []
    surplus_per_patient: list[Decimal] = []
    management_collections_per_patient: list[Decimal] = []
    device_collections_per_patient: list[Decimal] = []
    combined_collections_per_patient: list[Decimal] = []
    combined_collections: list[Decimal] = []
    alerta_per_patient: list[Decimal] = []
    covered_count = 0

    for trial in positive_trials:
        patient_count = Decimal(trial.patients_admitted)
        ccc_receipts = trial.management_ccc_receipts + trial.device_ccc_receipts
        ccc_per_patient.append(ccc_receipts / patient_count)
        ccc_management_per_patient.append(
            trial.management_ccc_receipts / patient_count
        )
        ccc_device_per_patient.append(trial.device_ccc_receipts / patient_count)
        funding_surplus_per_patient.append(ccc_receipts / patient_count - fee)
        management_collections_per_patient.append(
            trial.management_expected_collections / patient_count
        )
        device_collections_per_patient.append(
            trial.device_expected_collections / patient_count
        )
        combined_collections_per_patient.append(
            trial.combined_expected_collections / patient_count
        )
        combined_collections.append(trial.combined_expected_collections)
        alerta_receipts = trial.management_alerta_receipts + trial.device_alerta_receipts
        alerta_per_patient.append(alerta_receipts / patient_count)
        if ccc_receipts >= fee * patient_count:
            covered_count += 1

    def mean(values: list[Decimal]) -> Decimal | None:
        summary = summarize_simulation_values(values)
        return summary.mean if summary is not None else None

    funding_summary = summarize_simulation_values(ccc_per_patient)
    admitted_summary = workload_response.summaries.get("admitted_patients")
    return PcaScenarioResult(
        session_count_mode=spec.session_count_mode,
        session_duration_mode=spec.session_duration_mode,
        device_monitoring="On" if spec.device_on else "Off",
        management_allocation=spec.management_allocation,
        device_allocation=spec.device_allocation,
        valid_trial_count=workload_response.valid_trial_count,
        incomplete_trial_count=workload_response.incomplete_trial_count,
        zero_patient_trial_count=zero_patient_count,
        evaluable_trial_count=len(positive_trials),
        fee_covered_trial_count=covered_count,
        fee_coverage_fraction=(
            Decimal(covered_count) / Decimal(len(positive_trials))
            if positive_trials else None
        ),
        mean_patients_served=(
            admitted_summary.mean if admitted_summary is not None else None
        ),
        ccc_funding_per_patient_summary=funding_summary,
        funding_surplus_per_patient_summary=(
            summarize_simulation_values(funding_surplus_per_patient)
        ),
        ccc_management_receipts_per_patient_mean=mean(ccc_management_per_patient),
        ccc_device_receipts_per_patient_mean=mean(ccc_device_per_patient),
        mean_funding_surplus_per_patient=mean(funding_surplus_per_patient),
        management_collections_per_patient_mean=mean(management_collections_per_patient),
        device_collections_per_patient_mean=mean(device_collections_per_patient),
        combined_collections_per_patient_mean=mean(combined_collections_per_patient),
        combined_collections_mean=mean(combined_collections),
        alerta_receipts_per_patient_mean=mean(alerta_per_patient),
    )


def _scenario_specs(request: PcaScenarioComparisonRequest) -> tuple[_ScenarioSpec, ...]:
    specs: list[_ScenarioSpec] = []
    seen: set[tuple[object, ...]] = set()
    for count_mode in request.session_count_modes:
        for duration_mode in request.session_duration_modes:
            for management_allocation in request.management_allocations:
                for device_mode in request.device_mode_candidates:
                    device_variants = (
                        (False, True) if device_mode == "both"
                        else (device_mode == "on",)
                    )
                    for device_on in device_variants:
                        device_allocations = (
                            request.device_allocations if device_on else (None,)
                        )
                        for device_allocation in device_allocations:
                            key = (
                                count_mode,
                                duration_mode,
                                management_allocation,
                                device_on,
                                device_allocation,
                            )
                            if key in seen:
                                continue
                            seen.add(key)
                            specs.append(_ScenarioSpec(
                                session_count_mode=count_mode,
                                session_duration_mode=duration_mode,
                                device_on=device_on,
                                management_allocation=management_allocation,
                                device_allocation=device_allocation,
                            ))
    return tuple(specs)


def _funding_rank(result: PcaScenarioResult) -> tuple[Decimal, Decimal, Decimal]:
    coverage = (
        result.fee_coverage_fraction
        if result.fee_coverage_fraction is not None else Decimal("-1")
    )
    downside = (
        result.ccc_funding_per_patient_summary.p10
        if result.ccc_funding_per_patient_summary is not None
        else Decimal("-Infinity")
    )
    alerta = (
        result.alerta_receipts_per_patient_mean
        if result.alerta_receipts_per_patient_mean is not None else Decimal("-Infinity")
    )
    return coverage, downside, alerta


def _validate_request(
    request: PcaScenarioComparisonRequest,
    *,
    enforce_maximum: bool = True,
) -> None:
    base = request.base_request
    validate_request(base)
    if not request.session_count_modes or not request.session_duration_modes:
        raise ValueError("Select at least one candidate for each mode input.")
    if not request.device_mode_candidates or any(
        mode not in DEVICE_MODES for mode in request.device_mode_candidates
    ):
        raise ValueError("Device mode candidates must be off, on, or both.")
    if not request.management_allocations:
        raise ValueError("Select at least one management allocation candidate.")
    has_device_variant = any(
        mode in ("on", "both") for mode in request.device_mode_candidates
    )
    if has_device_variant and not request.device_allocations:
        raise ValueError("Select at least one device allocation candidate.")
    if len(set(request.session_count_modes)) != len(request.session_count_modes):
        raise ValueError("Session-count mode candidates must be unique.")
    if len(set(request.session_duration_modes)) != len(request.session_duration_modes):
        raise ValueError("Session-duration mode candidates must be unique.")
    if not request.fixed_fee_candidates:
        raise ValueError("Select at least one fixed CCC fee candidate.")
    if len(set(request.fixed_fee_candidates)) != len(request.fixed_fee_candidates):
        raise ValueError("Fixed CCC fee candidates must be unique.")
    if any(
        not isinstance(fee, Decimal) or not fee.is_finite() or fee < ZERO
        for fee in request.fixed_fee_candidates
    ):
        raise ValueError("Fixed CCC fee candidates must be finite and nonnegative.")
    if (
        not isinstance(request.payment_benchmark_fee, Decimal)
        or not request.payment_benchmark_fee.is_finite()
        or request.payment_benchmark_fee < ZERO
    ):
        raise ValueError("Payment benchmark fee must be finite and nonnegative.")
    for mode in request.session_count_modes:
        if isinstance(mode, bool) or not isinstance(mode, int):
            raise ValueError("Session-count modes must be integers.")
        if not base.minimum_sessions_per_patient_month <= mode <= base.maximum_sessions_per_patient_month:
            raise ValueError("Session-count mode candidates must fall within current bounds.")
    for mode in request.session_duration_modes:
        if not isinstance(mode, Decimal) or not mode.is_finite():
            raise ValueError("Session-duration modes must be finite Decimal values.")
        if not base.minimum_minutes_per_session <= mode <= base.maximum_minutes_per_session:
            raise ValueError("Session-duration mode candidates must fall within current bounds.")
    for allocations in (request.management_allocations, request.device_allocations):
        if len(set(allocations)) != len(allocations):
            raise ValueError("Allocation candidates must be unique.")
        for allocation in allocations:
            if not isinstance(allocation, PcaScenarioAllocation):
                raise ValueError("Allocation candidates must use typed share pairs.")
            for share in (allocation.practitioner_share, allocation.ccc_share):
                if not isinstance(share, Decimal) or not share.is_finite() or not ZERO <= share <= ONE:
                    raise ValueError("Allocation shares must be finite fractions from 0 to 1.")
            if allocation.practitioner_share + allocation.ccc_share > ONE:
                raise ValueError("Practitioner and CCC allocation shares cannot exceed 100%.")
    if len(request.device_day_band_weights) != 3:
        raise ValueError("Scenario device assumptions require three device-day weights.")
    for weight in request.device_day_band_weights:
        if not isinstance(weight, Decimal) or not weight.is_finite() or weight < ZERO:
            raise ValueError("Scenario device-day weights must be finite and nonnegative.")
    if sum(request.device_day_band_weights, ZERO) != ONE:
        raise ValueError("Scenario device-day weights must sum to 1.")
    if (
        not isinstance(request.device_service_eligibility, Decimal)
        or not request.device_service_eligibility.is_finite()
        or not ZERO <= request.device_service_eligibility <= ONE
    ):
        raise ValueError("Scenario device eligibility must be a fraction from 0 to 1.")
    for name, value in (
        ("Trials per scenario", request.trials_per_scenario),
        ("Maximum scenarios", request.maximum_scenarios),
        ("Maximum payment arrangements", request.maximum_payment_arrangements),
    ):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer.")
    specs = _scenario_specs(request)
    if enforce_maximum and len(specs) > request.maximum_scenarios:
        raise ValueError(
            f"Scenario grid has {len(specs)} scenarios; configured maximum is "
            f"{request.maximum_scenarios}. Reduce the selected candidates."
        )
