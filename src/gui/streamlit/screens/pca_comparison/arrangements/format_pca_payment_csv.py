# src/gui/streamlit/screens/pca_model/arrangements/format_pca_payment_csv.py

import csv
from io import StringIO

from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentArrangementResult,
)


def pca_payment_arrangements_csv(
    arrangements: tuple[PcaPaymentArrangementResult, ...],
) -> str:
    records = [_record(item) for item in arrangements]
    if not records:
        return ""
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=tuple(records[0]))
    writer.writeheader()
    writer.writerows(records)
    return output.getvalue()


def _record(item: PcaPaymentArrangementResult) -> dict[str, object]:
    ccc = item.ccc_total_payment_per_patient_summary
    ccc_wages = item.ccc_after_wages_per_patient_summary
    alerta = item.alerta_available_per_patient_summary
    return {
        "Arrangement ID": item.arrangement_id,
        "Benchmark ID": item.benchmark_id,
        "Is benchmark": item.is_benchmark,
        "Candidate equals benchmark": item.is_candidate_benchmark,
        "Session count mode": item.session_count_mode,
        "Session duration mode minutes": str(item.session_duration_mode),
        "Mean patient-session minutes per patient month": _decimal(
            getattr(
                item,
                "mean_patient_session_minutes_per_patient_month",
                None,
            )
        ),
        "Mean patients served per PCA month": _decimal(item.mean_patients_served),
        "Mean total patient-session minutes per PCA month": _decimal(
            getattr(
                item,
                "mean_total_patient_session_minutes_per_pca_month",
                None,
            )
        ),
        "Device monitoring": item.device_monitoring,
        "Management practitioner share total collections": _percent(item.management_practitioner_share),
        "Management CCC share total collections": _percent(item.management_ccc_share),
        "Management Alerta share total collections": _percent(item.management_alerta_share),
        "Device practitioner share total collections": _device_percent(
            item, item.device_practitioner_share
        ),
        "Device CCC share total collections": _device_percent(
            item, item.device_ccc_share
        ),
        "Device Alerta share total collections": _device_percent(
            item, item.device_alerta_share
        ),
        "Fixed fee per admitted patient month": str(item.fixed_fee),
        "Mean patients served": _decimal(item.mean_patients_served),
        "Mean CCC management receipts per patient month": _decimal(item.ccc_management_receipts_per_patient_mean),
        "Mean CCC device receipts per patient month": _decimal(item.ccc_device_receipts_per_patient_mean),
        "Mean CCC variable receipts per patient month": _decimal(item.ccc_variable_receipts_per_patient_mean),
        "Mean CCC total payment per patient month": _decimal(ccc.mean if ccc else None),
        "Median CCC total payment per patient month": _decimal(ccc.median if ccc else None),
        "P10 CCC total payment per patient month": _decimal(ccc.p10 if ccc else None),
        "Mean PCA wage cost per patient month": _decimal(item.pca_wage_cost_per_patient_mean),
        "Mean CCC after PCA wages per patient month": _decimal(ccc_wages.mean if ccc_wages else None),
        "Mean Alerta available per patient month": _decimal(alerta.mean if alerta else None),
        "Median Alerta available per patient month": _decimal(alerta.median if alerta else None),
        "P10 Alerta available per patient month": _decimal(alerta.p10 if alerta else None),
        "Mean CCC payment change vs benchmark per patient month": _decimal(item.mean_ccc_payment_change_vs_benchmark),
        "Mean Alerta change vs benchmark per patient month": _decimal(item.mean_alerta_change_vs_benchmark),
        "Trials covering PCA wages (%)": _percent(item.wage_coverage_fraction),
        "Trials with nonnegative Alerta balance (%)": _percent(item.alerta_nonnegative_fraction),
        "Evaluable trials": item.evaluable_trial_count,
        "Zero patient trials": item.zero_patient_trial_count,
        "Valid trials": item.valid_trial_count,
        "Incomplete trials": item.incomplete_trial_count,
    }


def _decimal(value):
    return "" if value is None else str(value)


def _percent(value):
    return "" if value is None else f"{value:.4%}"


def _device_percent(item, value):
    return "Not applicable" if item.device_monitoring == "Off" else _percent(value)
