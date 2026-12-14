# src/gui/streamlit/screens/pca_model/arrangements/utils_arrangements.py

from _decimal import Decimal

import streamlit as st

from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentComparisonResponse,
    PcaPaymentArrangementResult
)

MODE_FILTER_KEY = "pca_payment_arrangement_mode_filter"
DEVICE_FILTER_KEY = "pca_payment_arrangement_device_filter"
MANAGEMENT_PRACTITIONER_FILTER_KEY = "pca_payment_management_practitioner_filter"
DEVICE_PRACTITIONER_FILTER_KEY = "pca_payment_device_practitioner_filter"
MIN_CCC_AFTER_WAGES_KEY = "pca_payment_min_ccc_after_wages_filter"
MIN_ALERTA_AVAILABLE_KEY = "pca_payment_min_alerta_available_filter"
ARRANGEMENT_KEY = "pca_payment_selected_arrangement"
DEVICE_NOT_APPLICABLE = "not_applicable"


def _money(value: Decimal | None) -> str:
    return "Not available" if value is None else f"${value:,.2f}"


def _percent(value: Decimal | None) -> str:
    return "Not available" if value is None else f"{value:.1%}"


def _numeric(value: Decimal | None) -> float | None:
    return None if value is None else float(value)


def _workload_minute_summaries_available(
        response: PcaPaymentComparisonResponse,
) -> bool:
    """Reject older saved dataclass instances that only expose class defaults."""
    if "workload_minutes_available" not in vars(response):
        return False
    if not response.workload_minutes_available:
        return False
    required_fields = (
        "mean_patient_session_minutes_per_patient_month",
        "mean_total_patient_session_minutes_per_pca_month",
    )
    return all(
        all(name in vars(item) for name in required_fields)
        for item in response.arrangements
    )


def _selection_state(
        key: str, options: tuple[object, ...]
) -> tuple[object, ...]:
    state = st.session_state
    if key not in state:
        state[key] = list(options)
        return ()
    current = state.get(key)
    if not isinstance(current, (list, tuple)):
        state[key] = list(options)
        return ()
    valid, removed = _normalize_selection(current, options)
    state[key] = list(valid)
    return removed


def _normalize_selection(
        current: tuple[object, ...] | list[object],
        options: tuple[object, ...],
) -> tuple[tuple[object, ...], tuple[object, ...]]:
    valid = tuple(dict.fromkeys(value for value in current if value in options))
    removed = tuple(value for value in current if value not in options)
    return valid, removed


def _option_label(value: object) -> str:
    if value == DEVICE_NOT_APPLICABLE:
        return "Not applicable"
    if isinstance(value, tuple) and len(value) == 2:
        return f"{value[0]} sessions × {value[1]:g} minutes"
    if isinstance(value, Decimal):
        return f"{value:.0%}"
    return str(value)


def _device_practitioner_filter_value(
        item: PcaPaymentArrangementResult,
) -> Decimal | str:
    if item.device_monitoring == "Off":
        return DEVICE_NOT_APPLICABLE
    return item.device_practitioner_share


def _compatible_device_practitioner_options(
        candidates: tuple[PcaPaymentArrangementResult, ...],
        *,
        workload_modes: set[tuple[int, Decimal]],
        device_modes: set[str],
        management_practitioner_shares: set[Decimal],
) -> tuple[Decimal | str, ...]:
    compatible = tuple(
        item for item in candidates
        if (
                not workload_modes
                or (item.session_count_mode, item.session_duration_mode) in workload_modes
        )
        and (not device_modes or item.device_monitoring in device_modes)
        and (
                not management_practitioner_shares
                or item.management_practitioner_share in management_practitioner_shares
        )
    )
    return tuple(dict.fromkeys(
        _device_practitioner_filter_value(item) for item in compatible
    ))


def _threshold_match_count(
        arrangement,
        minimum_ccc_after_wages: float | None,
        minimum_alerta: float | None,
) -> tuple[int, int]:
    evaluable = [
        trial for trial in arrangement.trial_measures
        if trial.ccc_after_wages_per_patient is not None
           and trial.alerta_available_per_patient is not None
    ]
    count = 0
    for trial in evaluable:
        passes = True
        if minimum_ccc_after_wages is not None:
            passes &= trial.ccc_after_wages_per_patient >= Decimal(str(minimum_ccc_after_wages))
        if minimum_alerta is not None:
            passes &= trial.alerta_available_per_patient >= Decimal(str(minimum_alerta))
        count += int(passes)
    return count, len(evaluable)


def _arrangement_label(item) -> str:
    device_shares = (
        "Not applicable"
        if item.device_monitoring == "Off"
        else (
            f"{item.device_practitioner_share:.0%}/"
            f"{item.device_ccc_share:.0%}"
        )
    )
    return (
            f"{item.session_count_mode} sessions × "
            f"{item.session_duration_mode:g} min | {item.device_monitoring} | "
            f"Mgmt P/CCC {item.management_practitioner_share:.0%}/"
            f"{item.management_ccc_share:.0%} | Device P/CCC {device_shares} | "
            f"Fee ${item.fixed_fee:,.2f}"
            + (" | $50 zero-share benchmark" if item.is_benchmark else "")
    )


def _record(item) -> dict[str, object]:
    ccc = item.ccc_total_payment_per_patient_summary
    after_wages = item.ccc_after_wages_per_patient_summary
    alerta = item.alerta_available_per_patient_summary
    return {
        "Sessions mode": item.session_count_mode,
        "Minutes/session mode": float(item.session_duration_mode),
        "Mean patient-session minutes / patient-month": _numeric(
            getattr(
                item,
                "mean_patient_session_minutes_per_patient_month",
                None,
            )
        ),
        "Mean patients served / PCA-month": _numeric(
            item.mean_patients_served
        ),
        "Mean total patient-session minutes / PCA-month": _numeric(
            getattr(
                item,
                "mean_total_patient_session_minutes_per_pca_month",
                None,
            )
        ),
        "Device": item.device_monitoring,
        "Management P share": _percent(item.management_practitioner_share),
        "Management CCC share": _percent(item.management_ccc_share),
        "Management Alerta share": _percent(item.management_alerta_share),
        "Device P share": (
            "Not applicable" if item.device_monitoring == "Off"
            else _percent(item.device_practitioner_share)
        ),
        "Device CCC share": (
            "Not applicable" if item.device_monitoring == "Off"
            else _percent(item.device_ccc_share)
        ),
        "Device Alerta share": (
            "Not applicable" if item.device_monitoring == "Off"
            else _percent(item.device_alerta_share)
        ),
        "Fixed fee": _money(item.fixed_fee),
        "Arrangement type": (
            "Benchmark and selected candidate"
            if item.is_candidate_benchmark
            else "Benchmark" if item.is_benchmark else "Candidate"
        ),
        "Mean CCC management receipts / patient": _money(item.ccc_management_receipts_per_patient_mean),
        "Mean CCC device receipts / patient": _money(item.ccc_device_receipts_per_patient_mean),
        "Mean CCC variable receipts / patient": _money(item.ccc_variable_receipts_per_patient_mean),
        "Mean CCC total payment / patient": _money(ccc.mean if ccc else None),
        "Median CCC total payment / patient": _money(ccc.median if ccc else None),
        "P10 CCC total payment / patient": _money(ccc.p10 if ccc else None),
        "Mean PCA wage cost / patient": _money(item.pca_wage_cost_per_patient_mean),
        "Mean CCC after wages / patient": _money(after_wages.mean if after_wages else None),
        "Mean Alerta available / patient": _money(alerta.mean if alerta else None),
        "Median Alerta available / patient": _money(alerta.median if alerta else None),
        "P10 Alerta available / patient": _money(alerta.p10 if alerta else None),
        "Mean CCC payment change vs benchmark / patient": _money(item.mean_ccc_payment_change_vs_benchmark),
        "Mean Alerta change vs benchmark / patient": _money(item.mean_alerta_change_vs_benchmark),
        "Trials CCC covers PCA wages": _percent(item.wage_coverage_fraction),
        "Trials Alerta nonnegative": _percent(item.alerta_nonnegative_fraction),
        "Evaluable trials": item.evaluable_trial_count,
        "Zero-patient trials": item.zero_patient_trial_count,
        "Incomplete trials": item.incomplete_trial_count,
    }


EXPANDER_KEY = "pca_fixed_fee_share_comparison_expander"
