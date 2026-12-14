# src/gui/streamlit/screens/pca_model/pca_shared/pca_shared.py

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from types import MappingProxyType

from src.application.use_cases.pca.pca_analysis_dtos import (
    SimulationMetricSummary
)

COUNT_METRICS: Mapping[str, str] = MappingProxyType({
    "admitted_patients": "Patients admitted",
    "total_sessions": "Patient sessions delivered",
    "zero_workload_patients": "Zero-workload patient-months admitted",
    "qualifying_patients": "Patients with qualifying management activity",
    "qualifying_minutes": "Qualifying management minutes",
})
TIME_METRICS: Mapping[str, str] = MappingProxyType({
    "used_minutes": "Used patient-session minutes",
    "unused_minutes": "Unused patient-session minutes",
    "utilization": "Capacity utilization",
    "average_sessions_per_patient": "Realized sessions per admitted patient",
    "average_minutes_per_session": "Realized minutes per session",
})
REIMBURSEMENT_METRICS: Mapping[str, str] = MappingProxyType({
    "reference_reimbursement": "Reference CPT reimbursement",
    "management_collections": "Expected RTM management collections",
    "practitioner_receipts": "Practitioner receipts",
    "ccc_share_receipts": "CCC percentage-share receipts",
    "alerta_receipts": "Alerta Family receipts",
})
FEE_METRICS: Mapping[str, str] = MappingProxyType({
    "fixed_fee_receipts": "CCC fixed-fee alternative receipts",
    "ccc_receipts_difference": "CCC percentage receipts minus fixed-fee receipts",
    "required_ccc_share": "CCC share needed to match fixed fee",
    "required_share_exceeds_pool": "Trials where required CCC share exceeds post-practitioner pool",
    "post_practitioner_shortfall": "Shortfall after practitioner share vs. fixed fee",
    "ccc_share_receipts_per_patient": "CCC share receipts per admitted patient-month",
    "fixed_fee_receipts_per_patient": "Fixed-fee receipts per admitted patient-month",
    "ccc_share_receipts_per_paid_hour": "CCC share receipts per paid PCA hour",
    "fixed_fee_receipts_per_paid_hour": "Fixed-fee receipts per paid PCA hour",
})
PCA_MODEL_PAGE_TEXT_NOTES_LOOKUP: Mapping[str, str] = MappingProxyType({
    "pca_model_page_caption_1": "Economic Model PCA Services Supporting RTM",
    "pca_model_page_warning_1": "Showing the last successful PCA result; model inputs have changed.",
})
PCA_RESULTS_TEXT_NOTES_LOOKUP: Mapping[str, str] = MappingProxyType({
    "pca_results_caption_1": "Each admitted patient-month is complete. Simulation stops at the first candidate that does not fit; it does not redraw for a smaller workload. Used minutes never exceed the available time budget.",
    "pca_results_caption_2": "Monthly minutes are aggregated per admitted patient before code selection. Displayed amounts are management-only and are not total RTM collections. Eligibility and collection factors are expected-value multipliers.",
    "pca_results_caption_3": "Model considers one PCA for one month.",
    "pca_results_info_1": "Enter assumptions and select **Run Model** to simulate one PCA-month.",
    "pca_results_warning_1": "Capacity is not estimable because the entered distributions necessarily produce zero monthly workload.",
})
PCA_INPUTS_TEXT_NOTES_LOOKUP: Mapping[str, str] = MappingProxyType({
    "caption_1": "One PCA, one modeled month. Capacity and patient "
                 "count are calculated outputs.",
    "caption_2": "Management code reference prices use the app’s configured"
                 " CY 2026 values. Device-service and setup reimbursement"
                 " are excluded.",

    "help_practitioner_rev_share": "Provisional editable share of realized management collections.",
    "help_ccc_rev_share": "Provisional 25% assumption because no deliberate CCC-share default is configured elsewhere.",
    "aleta_error_rev_share": "Practitioner and CCC shares cannot exceed 100% combined.",

    "pca_availability_paid_hours": "PCA compensation uses all paid hours, including "
                                   "coordination and other activities.",
    "pca_availability_weeks": "A modeled-month time-budget convention, ot a multi-month "
                              "projection. Use one convention consistently.",
    "pca_availability_productivity": "The remaining allowance includes activities outside "
                                     "modeled productive work.",
    "pca_availability_coordination": "Uses the same paid-time denominator as productivity. "
                                     "Coordination reduces patient-session "
                                     "capacity and is non-qualifying for RTM Management minutes.",

})


@dataclass(frozen=True)
class PcaTimeAvailabilityInputs:
    weekly_paid_hours: Decimal
    weeks_per_month: Decimal
    productive_time_fraction: Decimal
    coordination_time_fraction: Decimal


def to_decimal_type(value: object) -> Decimal:
    return Decimal(str(value))


def decimal_or_percent_to_string_number(
        value: Decimal,
        *,
        percent: bool = False,
) -> str:
    return f"{value:.1%}" if percent else f"{value:,.3f}"


def metric_summaries_to_tables_rows(
        summaries: Mapping[str, SimulationMetricSummary],
        labels: dict[str, str],
        *,
        money_fields: set[str] | None = None,
        percent_fields: set[str] | None = None,
) -> list[dict[str, str | int]]:
    rows = []
    for name, label in labels.items():
        summary = summaries.get(name)
        if summary is None:
            rows.append({
                "Measure": label,
                "Mean": "Unavailable",
                "Median": "Unavailable",
                "P10 (simulation percentile)": "Unavailable",
                "P90 (simulation percentile)": "Unavailable",
                "Minimum": "Unavailable",
                "Maximum": "Unavailable",
                "Trials": 0,
            })
            continue
        if money_fields and name in money_fields:
            fmt = lambda value: f"${value:,.2f}"
        elif percent_fields and name in percent_fields:
            fmt = lambda value: f"{value:.1%}"
        else:
            fmt = lambda value: decimal_or_percent_to_string_number(value)
        rows.append({
            "Measure": label,
            "Mean": fmt(summary.mean),
            "Median": fmt(summary.median),
            "P10 (simulation percentile)": fmt(summary.p10),
            "P90 (simulation percentile)": fmt(summary.p90),
            "Minimum": fmt(summary.minimum),
            "Maximum": fmt(summary.maximum),
            "Trials": summary.sample_count,
        })
    return rows


def extract_metric_value(
        rows: list[dict[str, str | int]],
        metric_name: str,
        metric_value_label: str,
        key_name: str = "Measure",
) -> str:
    row = next(
        (row for row in rows if row.get(key_name) == metric_name),
        None,
    )
    return str(row[metric_value_label]) if row is not None else "---"


def format_metric_value(
        value: str | int | float | Decimal,
        *,
        decimal_places: int,
) -> str:
    text = str(value).strip()

    if text in {"", "---", "—"} or text.endswith("%"):
        return text

    is_currency = text.startswith("$")
    if is_currency:
        text = text.removeprefix("$")

    number = Decimal(text.replace(",", ""))
    quantum = Decimal("1").scaleb(-decimal_places)
    rounded = number.quantize(quantum, rounding=ROUND_HALF_UP)
    formatted = f"{rounded:,.{decimal_places}f}"

    return f"${formatted}" if is_currency else formatted
