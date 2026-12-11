# src/interface_adapters/presenters/pca_run_scenario_validation_presenter.py

from dataclasses import replace
from decimal import Decimal, ROUND_HALF_UP
from typing import Callable

from src.application.use_cases.pca.pca_analysis_dtos import PcaAnalysisRequest
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioAllocation,
    PcaScenarioComparisonRequest,
    PcaScenarioResult,
)
from src.application.use_cases.pca.pca_wage_fee_dtos import (
    PcaWageFeeTrialComparison,
)
from src.interface_adapters.view_models.pca_analysis_view_model import (
    PcaAnalysisViewModel,
)
from src.interface_adapters.view_models.pca_scenario_comparison_view_model import (
    PcaScenarioComparisonViewModel,
)
from src.interface_adapters.view_models.pca_run_scenario_validation_view_model import (
    PcaRunScenarioAssumptionDifference,
    PcaRunScenarioReceiptMetric,
    PcaRunScenarioValidationViewModel,
)

ZERO = Decimal("0")
CENT = Decimal("0.01")
EXCLUDED_WEIGHTS = (ZERO, ZERO, ZERO)


class PcaRunScenarioValidationPresenter:
    """Reconcile two already-published model results without executing either."""

    def present(
        self,
        *,
        pca_request: PcaAnalysisRequest | None,
        pca_view_model: PcaAnalysisViewModel | None,
        comparison_request: PcaScenarioComparisonRequest | None,
        comparison_view_model: PcaScenarioComparisonViewModel | None,
    ) -> PcaRunScenarioValidationViewModel:
        pca_saved = pca_request is not None and pca_view_model is not None
        comparison_saved = (
            comparison_request is not None and comparison_view_model is not None
        )
        matched = None
        missing_settings: tuple[str, ...] = ()
        differences: tuple[PcaRunScenarioAssumptionDifference, ...] = ()
        assumptions_match: bool | None = None
        trial_data_consistent: bool | None = None
        trial_data_note: str | None = None

        if not pca_saved:
            match_status = "No saved PCA run"
            match_detail = (
                "Run PCA Analysis Model successfully to create a published result."
            )
        elif not comparison_saved:
            match_status = "No published scenario sweep"
            match_detail = (
                "Run Scenario Comparison successfully to publish rows for matching."
            )
        else:
            assert pca_request is not None
            assert pca_view_model is not None
            assert comparison_request is not None
            assert comparison_view_model is not None
            matched = _find_exact_match(
                pca_request,
                comparison_request,
                comparison_view_model,
            )
            if matched is None:
                match_status = "No matching row in the published sweep"
                match_detail = (
                    "No nearest or highest-ranked row was substituted. The saved PCA "
                    "run settings are compared with the submitted sweep candidates below."
                )
                missing_settings = _missing_candidate_settings(
                    pca_request, comparison_request, comparison_view_model
                )
            else:
                trial_data_consistent, trial_data_note = _check_published_trial_data(
                    pca_request,
                    pca_view_model,
                    comparison_request,
                    comparison_view_model,
                    matched,
                )
                effective_request = _effective_request(
                    comparison_request, matched
                )
                differences = _assumption_differences(
                    pca_request, effective_request
                )
                assumptions_match = not differences
                if differences:
                    match_status = "Matching scenario row; effective assumptions differ"
                    match_detail = (
                        "The scenario drivers match, but the row's effective "
                        "collection-driving assumptions differ from the saved PCA run."
                    )
                else:
                    match_status = "Matching scenario row; effective assumptions match"
                    match_detail = (
                        "The row matches the saved PCA modes, device setting, and "
                        "complete applicable allocation; its effective assumptions "
                        "also match."
                    )

        pca_result = pca_view_model if pca_saved else None
        comparison_result = comparison_view_model if comparison_saved else None
        receipt_metrics = _receipt_metrics(
            pca_result,
            matched,
        )
        if matched is None or not pca_saved or not comparison_saved:
            receipt_status = "Not comparable"
        elif assumptions_match is not True or trial_data_consistent is not True:
            receipt_status = "Not comparable"
        elif any(
            metric.pca_analysis is None or metric.matched_scenario is None
            for metric in receipt_metrics
        ):
            receipt_status = "Not comparable"
        elif all(
            _rounded_difference(metric.difference) == ZERO
            for metric in receipt_metrics
        ):
            receipt_status = "Reconciled"
        else:
            receipt_status = "Difference found"

        pca_wage_response = (
            pca_result.wage_fee_comparison.response if pca_result else None
        )
        pca_summaries = pca_wage_response.summaries if pca_wage_response else {}
        sweep_response = comparison_result.response if comparison_result else None
        pca_fixed_fee = pca_request.bundled_fee_per_patient_month if pca_request else None
        sweep_fixed_fee = (
            comparison_request.base_request.bundled_fee_per_patient_month
            if comparison_request else None
        )
        sweep_median = _matched_median(matched)
        return PcaRunScenarioValidationViewModel(
            pca_run_saved=pca_saved,
            comparison_saved=comparison_saved,
            match_status=match_status,
            match_detail=match_detail,
            matched_scenario_label=_scenario_label(matched) if matched else None,
            pca_run_id=(pca_wage_response.source_simulation_id
                        if pca_wage_response else None),
            pca_seed=pca_request.random_seed if pca_request else None,
            pca_trial_count=(pca_wage_response.requested_trial_count
                             if pca_wage_response else None),
            sweep_seed=(sweep_response.random_seed if sweep_response else None),
            sweep_trial_count=(sweep_response.trials_per_scenario
                               if sweep_response else None),
            missing_match_settings=missing_settings,
            assumption_differences=differences,
            assumptions_match=assumptions_match,
            trial_data_consistent=trial_data_consistent,
            trial_data_note=trial_data_note,
            receipt_status=receipt_status,
            receipt_metrics=receipt_metrics,
            pca_fixed_fee=pca_fixed_fee,
            sweep_fixed_fee=sweep_fixed_fee,
            sweep_median_ccc_receipts=sweep_median,
            sweep_fee_shortfall_or_surplus=(
                sweep_fixed_fee - sweep_median
                if sweep_fixed_fee is not None and sweep_median is not None
                else None
            ),
            pca_management_post_practitioner_pool=_summary_mean(
                pca_summaries, "management_pool_per_patient"
            ),
            pca_device_post_practitioner_pool=_pca_device_pool_mean(
                pca_request,
                pca_result,
            ),
            pca_combined_post_practitioner_pool=_summary_mean(
                pca_summaries, "combined_pool_per_patient"
            ),
            pca_pool_remaining_after_fee=_summary_mean(
                pca_summaries, "collections_remaining_after_fee_per_patient"
            ),
            pca_wage_cost_per_patient=_summary_mean(
                pca_summaries, "wage_cost_per_patient"
            ),
            pca_after_wages_per_patient=_summary_mean(
                pca_summaries, "fee_minus_wage_cost_per_patient"
            ),
        )


def _find_exact_match(
    pca_request: PcaAnalysisRequest,
    comparison_request: PcaScenarioComparisonRequest,
    comparison_view_model: PcaScenarioComparisonViewModel,
) -> PcaScenarioResult | None:
    target_device_mode = "On" if pca_request.include_device_service_scenario else "Off"
    target_management = PcaScenarioAllocation(
        pca_request.practitioner_collection_share,
        pca_request.ccc_collection_share,
    )
    target_device = (
        PcaScenarioAllocation(
            pca_request.practitioner_device_collection_share,
            pca_request.ccc_device_collection_share,
        )
        if pca_request.include_device_service_scenario else None
    )
    if (
        not pca_request.include_device_service_scenario
        and (pca_request.practitioner_device_collection_share != ZERO
             or pca_request.ccc_device_collection_share != ZERO)
    ):
        return None
    return next((
        row for row in comparison_view_model.response.scenarios
        if row.session_count_mode == pca_request.mode_sessions_per_patient_month
        and row.session_duration_mode == pca_request.mode_minutes_per_session
        and row.device_monitoring == target_device_mode
        and row.management_allocation == target_management
        and row.device_allocation == target_device
    ), None)


def _effective_request(
    comparison_request: PcaScenarioComparisonRequest,
    row: PcaScenarioResult,
) -> PcaAnalysisRequest:
    device_on = row.device_monitoring == "On"
    device_allocation = row.device_allocation
    return replace(
        comparison_request.base_request,
        mode_sessions_per_patient_month=row.session_count_mode,
        mode_minutes_per_session=row.session_duration_mode,
        simulation_trials=comparison_request.trials_per_scenario,
        practitioner_collection_share=row.management_allocation.practitioner_share,
        ccc_collection_share=row.management_allocation.ccc_share,
        include_device_service_scenario=device_on,
        device_day_band_weights=(
            comparison_request.device_day_band_weights if device_on
            else EXCLUDED_WEIGHTS
        ),
        device_service_eligibility=(
            comparison_request.device_service_eligibility if device_on else ZERO
        ),
        practitioner_device_collection_share=(
            device_allocation.practitioner_share
            if device_allocation is not None else ZERO
        ),
        ccc_device_collection_share=(
            device_allocation.ccc_share if device_allocation is not None else ZERO
        ),
    )


def _check_published_trial_data(
    pca_request: PcaAnalysisRequest,
    pca_view_model: PcaAnalysisViewModel,
    comparison_request: PcaScenarioComparisonRequest,
    comparison_view_model: PcaScenarioComparisonViewModel,
    matched: PcaScenarioResult,
) -> tuple[bool, str | None]:
    pca_response = pca_view_model.response
    pca_wage_response = pca_view_model.wage_fee_comparison.response
    sweep_response = comparison_view_model.response
    pca_evaluable_count = sum(
        trial.patients_admitted > 0
        for trial in pca_wage_response.trial_comparisons
    )
    matches = (
        pca_response.random_seed == pca_request.random_seed
        and pca_response.requested_trial_count == pca_request.simulation_trials
        and pca_wage_response.random_seed == pca_request.random_seed
        and pca_wage_response.requested_trial_count == pca_request.simulation_trials
        and pca_response.bundled_fee_per_patient_month
        == pca_request.bundled_fee_per_patient_month
        and pca_wage_response.proposed_fee
        == pca_request.bundled_fee_per_patient_month
        and pca_wage_response.valid_trial_count == pca_response.valid_trial_count
        and pca_wage_response.incomplete_trial_count == pca_response.incomplete_trial_count
        and sweep_response.random_seed == comparison_request.base_request.random_seed
        and sweep_response.trials_per_scenario == comparison_request.trials_per_scenario
        and sweep_response.fee_per_patient_month
        == comparison_request.base_request.bundled_fee_per_patient_month
        and matched.valid_trial_count + matched.incomplete_trial_count
        == sweep_response.trials_per_scenario
        and pca_response.valid_trial_count == matched.valid_trial_count
        and pca_response.incomplete_trial_count == matched.incomplete_trial_count
        and pca_evaluable_count == matched.evaluable_trial_count
    )
    if matches:
        return True, None
    return False, (
        "Published result metadata or valid/evaluable trial counts do not match "
        "the saved requests; percentage receipts are not treated as comparable."
    )


def _assumption_differences(
    pca_request: PcaAnalysisRequest,
    scenario_request: PcaAnalysisRequest,
) -> tuple[PcaRunScenarioAssumptionDifference, ...]:
    fields: tuple[tuple[str, str, Callable[[object], str] | None], ...] = (
        ("Weekly paid PCA hours", "weekly_paid_hours", None),
        ("Weeks per modeled month", "weeks_per_month", None),
        ("Productive-time fraction", "productive_time_fraction", _percent),
        ("Coordination-time fraction", "coordination_time_fraction", _percent),
        ("Session-count minimum", "minimum_sessions_per_patient_month", None),
        ("Session-count maximum", "maximum_sessions_per_patient_month", None),
        ("Minutes-per-session minimum", "minimum_minutes_per_session", None),
        ("Minutes-per-session maximum", "maximum_minutes_per_session", None),
        ("Qualifying management-time share", "qualifying_management_time_share", _percent),
        ("Management-service eligibility", "management_service_eligibility", _percent),
        ("Qualifying live-interaction eligibility", "qualifying_live_interaction_eligibility", _percent),
        ("Collection realization", "collection_realization", _percent),
        ("Management CPT reference prices", "management_code_prices", _prices),
        ("Random seed", "random_seed", None),
        ("Trial count", "simulation_trials", None),
        ("Device-service inclusion", "include_device_service_scenario", None),
    )
    differences: list[PcaRunScenarioAssumptionDifference] = []
    for label, field_name, formatter in fields:
        pca_value = getattr(pca_request, field_name)
        scenario_value = getattr(scenario_request, field_name)
        _append_difference(differences, label, pca_value, scenario_value, formatter)

    if pca_request.include_device_service_scenario:
        device_fields = (
            ("Device-day band weights", "device_day_band_weights", None),
            ("Device-service eligibility", "device_service_eligibility", _percent),
            ("Device practitioner share", "practitioner_device_collection_share", _percent),
            ("Device CCC share", "ccc_device_collection_share", _percent),
            ("Device CPT reference prices", "device_code_prices", _prices),
        )
        for label, field_name, formatter in device_fields:
            pca_value = getattr(pca_request, field_name)
            scenario_value = getattr(scenario_request, field_name)
            _append_difference(differences, label, pca_value, scenario_value, formatter)

    return tuple(differences)


def _append_difference(
    differences: list[PcaRunScenarioAssumptionDifference],
    label: str,
    pca_value: object,
    scenario_value: object,
    formatter: Callable[[object], str] | None,
) -> None:
    if pca_value == scenario_value:
        return
    render = formatter or str
    differences.append(PcaRunScenarioAssumptionDifference(
        field=label,
        pca_analysis_value=render(pca_value),
        scenario_value=render(scenario_value),
    ))


def _receipt_metrics(
    pca_view_model: PcaAnalysisViewModel | None,
    scenario: PcaScenarioResult | None,
) -> tuple[PcaRunScenarioReceiptMetric, ...]:
    pca_trials = (
        pca_view_model.wage_fee_comparison.response.trial_comparisons
        if pca_view_model is not None else ()
    )
    pca_management = _mean_per_patient(pca_trials, "management_ccc_receipts")
    pca_device = _mean_per_patient(pca_trials, "device_ccc_receipts")
    pca_combined = _mean_per_patient(pca_trials, "combined_ccc_receipts")

    if scenario is None or scenario.evaluable_trial_count == 0:
        scenario_management = scenario_device = scenario_combined = None
    else:
        scenario_management = scenario.ccc_management_receipts_per_patient_mean
        scenario_device = scenario.ccc_device_receipts_per_patient_mean
        if scenario.device_monitoring == "Off" and scenario_device is None:
            scenario_device = ZERO
        combined = scenario.ccc_funding_per_patient_summary
        scenario_combined = (
            combined.mean
            if combined is not None
            and combined.sample_count == scenario.evaluable_trial_count
            else None
        )

    return tuple(
        _receipt_metric(label, pca_value, scenario_value)
        for label, pca_value, scenario_value in (
            ("Mean CCC management percentage receipts / patient-month", pca_management, scenario_management),
            ("Mean CCC device percentage receipts / patient-month", pca_device, scenario_device),
            ("Mean combined CCC percentage receipts / patient-month", pca_combined, scenario_combined),
        )
    )


def _mean_per_patient(
    trials: tuple[PcaWageFeeTrialComparison, ...],
    receipt_field: str,
) -> Decimal | None:
    values = [
        getattr(trial, receipt_field) / Decimal(trial.patients_admitted)
        for trial in trials if trial.patients_admitted > 0
    ]
    return sum(values, ZERO) / Decimal(len(values)) if values else None


def _receipt_metric(
    label: str,
    pca_value: Decimal | None,
    scenario_value: Decimal | None,
) -> PcaRunScenarioReceiptMetric:
    difference = (
        scenario_value - pca_value
        if pca_value is not None and scenario_value is not None else None
    )
    return PcaRunScenarioReceiptMetric(
        metric=label,
        pca_analysis=pca_value,
        matched_scenario=scenario_value,
        difference=difference,
    )


def _matched_median(scenario: PcaScenarioResult | None) -> Decimal | None:
    if scenario is None or scenario.evaluable_trial_count == 0:
        return None
    summary = scenario.ccc_funding_per_patient_summary
    if summary is None or summary.sample_count != scenario.evaluable_trial_count:
        return None
    return summary.median


def _pca_device_pool_mean(
    request: PcaAnalysisRequest | None,
    view_model: PcaAnalysisViewModel | None,
) -> Decimal | None:
    if request is None or view_model is None:
        return None
    summary = view_model.wage_fee_comparison.response.summaries.get(
        "device_pool_per_patient"
    )
    if summary is not None:
        return summary.mean
    response = view_model.wage_fee_comparison.response
    if not request.include_device_service_scenario and response.zero_patient_trial_count < response.valid_trial_count:
        return ZERO
    return None


def _summary_mean(summaries, key: str) -> Decimal | None:
    summary = summaries.get(key)
    return summary.mean if summary is not None else None


def _missing_candidate_settings(
    pca_request: PcaAnalysisRequest,
    comparison_request: PcaScenarioComparisonRequest,
    comparison_view_model: PcaScenarioComparisonViewModel,
) -> tuple[str, ...]:
    missing: list[str] = []
    if pca_request.mode_sessions_per_patient_month not in comparison_request.session_count_modes:
        missing.append(
            f"Session-count mode {pca_request.mode_sessions_per_patient_month} is not in the submitted sweep candidates."
        )
    if pca_request.mode_minutes_per_session not in comparison_request.session_duration_modes:
        missing.append(
            f"Session-duration mode {pca_request.mode_minutes_per_session:g} is not in the submitted sweep candidates."
        )
    target_device = "on" if pca_request.include_device_service_scenario else "off"
    actual_modes = {
        "off" if mode == "both" else mode
        for mode in comparison_request.device_mode_candidates
    } | {
        "on" for mode in comparison_request.device_mode_candidates if mode == "both"
    }
    if target_device not in actual_modes:
        missing.append(f"Device monitoring {target_device} is not in the submitted sweep candidates.")
    management = PcaScenarioAllocation(
        pca_request.practitioner_collection_share,
        pca_request.ccc_collection_share,
    )
    if management not in comparison_request.management_allocations:
        missing.append("The complete management allocation is not in the submitted sweep candidates.")
    if pca_request.include_device_service_scenario:
        device = PcaScenarioAllocation(
            pca_request.practitioner_device_collection_share,
            pca_request.ccc_device_collection_share,
        )
        if device not in comparison_request.device_allocations:
            missing.append("The complete device allocation is not in the submitted sweep candidates.")
    rows = comparison_view_model.response.scenarios
    if not missing and not any(
        row.session_count_mode == pca_request.mode_sessions_per_patient_month
        and row.session_duration_mode == pca_request.mode_minutes_per_session
        and row.device_monitoring == ("On" if pca_request.include_device_service_scenario else "Off")
        and row.management_allocation == management
        and row.device_allocation == (
            PcaScenarioAllocation(
                pca_request.practitioner_device_collection_share,
                pca_request.ccc_device_collection_share,
            ) if pca_request.include_device_service_scenario else None
        )
        for row in rows
    ):
        missing.append("The corresponding row is absent from the published result data.")
    if not missing:
        missing.append("No exact row was found in the published sweep result.")
    return tuple(missing)


def _scenario_label(row: PcaScenarioResult) -> str:
    label = (
        f"{row.session_count_mode} sessions/month mode × "
        f"{row.session_duration_mode:g} minutes/session mode · Device "
        f"{row.device_monitoring.lower()} · Management P/CCC/AF "
        f"{_shares(row.management_allocation)}"
    )
    if row.device_allocation is not None:
        label += f" · Device P/CCC/AF {_shares(row.device_allocation)}"
    return label


def _shares(allocation: PcaScenarioAllocation) -> str:
    return (
        f"{allocation.practitioner_share:.0%}/"
        f"{allocation.ccc_share:.0%}/"
        f"{allocation.alerta_share:.0%}"
    )


def _percent(value: object) -> str:
    return f"{value:.0%}"


def _prices(value: object) -> str:
    return ", ".join(
        f"{code}=${price:,.2f}" for code, price in sorted(value.items())
    )


def _rounded_difference(value: Decimal | None) -> Decimal | None:
    if value is None:
        return None
    return value.quantize(CENT, rounding=ROUND_HALF_UP)
