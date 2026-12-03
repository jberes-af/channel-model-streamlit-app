"""Map diagnostic counts and reliability evidence into Episodes view models."""

from datetime import date

from src.application.services.episodes.reporting_window_interval_counts import (
    SensorReportingWindowIntervalCounts,
    build_reporting_window_interval_counts,
)
from src.application.services.episodes.mattress_metric_reliability_dtos import (
    MattressMetricReliabilityAssessment,
    MattressMetricReliabilityPeriod,
    MattressMetricWindowEvidence,
)
from src.application.use_cases.episodes.analyze_mattress.analyze_mattress_pad_episodes_dtos import (
    CandidateEvaluationStatus,
)
from src.application.use_cases.episodes.diagnostics.interval_diagnostics_use_case_dtos import (
    SensorDiagnosticsSummary,
)
from src.interface_adapters.view_models.episodes.reporting_window_breakdown_view_models import (
    CandidateSpanGapRowViewModel,
    SensorReportingWindowBreakdownViewModel,
    WholeWindowIntervalCountRowViewModel,
)


class ReportingWindowBreakdownPresenter:
    def present(
        self,
        *,
        diagnostics_summaries: tuple[SensorDiagnosticsSummary, ...],
        reliability_assessments: tuple[MattressMetricReliabilityAssessment, ...],
    ) -> tuple[SensorReportingWindowBreakdownViewModel, ...]:
        whole_counts = build_reporting_window_interval_counts(diagnostics_summaries)
        counts_by_sensor = {
            (item.gateway_id, item.sensor_id): item for item in whole_counts
        }
        assessment_by_sensor = {
            (item.gateway_id, item.sensor_id): item
            for item in reliability_assessments
        }
        if len(counts_by_sensor) != len(whole_counts):
            raise ValueError("Duplicate whole-window count sensor keys.")
        if len(assessment_by_sensor) != len(reliability_assessments):
            raise ValueError("Duplicate reliability assessment sensor keys.")

        models = []
        for sensor_key, counts in counts_by_sensor.items():
            assessment = assessment_by_sensor.get(sensor_key)
            if assessment is None:
                raise ValueError(f"Missing reliability assessment for {sensor_key!r}.")
            if assessment.timezone_name != counts.timezone_name:
                raise ValueError(
                    f"Diagnostics and reliability timezones differ for {sensor_key!r}."
                )
            period = _latest_thirty_period(assessment)
            expected_dates = tuple(
                row.reporting_date_local
                for row in counts.rows[-(period.target_window_count or len(counts.rows)):]
            )
            actual_dates = tuple(
                window.reporting_date_local for window in period.windows
            )
            if actual_dates != expected_dates:
                raise ValueError(
                    "Whole-window diagnostics and candidate-gap evidence must "
                    f"cover the same selected reporting dates for {sensor_key!r}."
                )
            gap_rows = tuple(_gap_row(window) for window in period.windows)
            _validate_gap_reconciliation(period, gap_rows)
            rows = tuple(
                WholeWindowIntervalCountRowViewModel(
                    reporting_date_local=row.reporting_date_local,
                    reporting_date_label=_format_date(row.reporting_date_local),
                    total_intervals=row.total_intervals,
                    on_to_off_count=row.on_to_off_count,
                    off_to_on_count=row.off_to_on_count,
                    off_to_off_count=row.off_to_off_count,
                    on_to_on_count=row.on_to_on_count,
                    indeterminate_count=row.indeterminate_count,
                )
                for row in counts.rows
            )
            models.append(SensorReportingWindowBreakdownViewModel(
                gateway_id=counts.gateway_id,
                sensor_id=counts.sensor_id,
                timezone_name=counts.timezone_name,
                whole_window_first_date=counts.first_reporting_date_local,
                whole_window_last_date=counts.last_reporting_date_local,
                whole_window_rows=rows,
                gap_period_label=period.label,
                gap_first_date=period.first_selected_date_local,
                gap_last_date=period.last_selected_date_local,
                gap_target_window_count=period.target_window_count,
                gap_selected_window_count=period.selected_window_count,
                gap_candidate_span_count=period.gap_summary.candidate_span_count,
                gap_assessed_window_count=period.gap_summary.windows_with_evaluable_gap_counts,
                gap_total_count=period.gap_summary.total_recorded_gap_count,
                gap_rows=gap_rows,
                gap_partial_history=(
                    period.target_window_count is not None
                    and period.selected_window_count < period.target_window_count
                ),
            ))

        extras = set(assessment_by_sensor) - set(counts_by_sensor)
        if extras:
            raise ValueError(f"Reliability assessments have no diagnostics summary: {extras!r}.")
        return tuple(models)


def _latest_thirty_period(
    assessment: MattressMetricReliabilityAssessment,
) -> MattressMetricReliabilityPeriod:
    matches = tuple(
        period for period in assessment.periods
        if period.label == "Latest 30 windows"
    )
    if len(matches) != 1:
        raise ValueError("Expected exactly one Latest 30 windows assessment period.")
    return matches[0]


def _gap_row(window: MattressMetricWindowEvidence) -> CandidateSpanGapRowViewModel:
    status = window.gap_assessment.status
    evaluation = window.candidate_evaluation_status
    reason = _reason_label(window.gap_assessment.reason_code or window.candidate_no_reason)
    if evaluation == CandidateEvaluationStatus.NO_CANDIDATE.value:
        label = f"No candidate · {reason}" if reason else "No candidate"
        count = None
    elif evaluation == CandidateEvaluationStatus.UNAVAILABLE.value:
        label = f"Evaluation unavailable · {reason}" if reason else "Evaluation unavailable"
        count = None
    elif status == "evaluable":
        label = "Assessed"
        count = window.gap_assessment.gap_count
    elif status == "partial":
        label = "Count assessed · individual durations unavailable"
        count = window.gap_assessment.gap_count
    elif status == "invalid":
        label = f"Invalid evidence · {reason}" if reason else "Invalid evidence"
        count = None
    else:
        label = f"Gap evidence unavailable · {reason}" if reason else "Gap evidence unavailable"
        count = None
    return CandidateSpanGapRowViewModel(
        reporting_date_local=window.reporting_date_local,
        reporting_date_label=_format_date(window.reporting_date_local),
        gap_count=count,
        assessment_status=label,
    )


def _validate_gap_reconciliation(
    period: MattressMetricReliabilityPeriod,
    rows: tuple[CandidateSpanGapRowViewModel, ...],
) -> None:
    counts = tuple(row.gap_count for row in rows if row.gap_count is not None)
    if len(rows) != period.selected_window_count:
        raise ValueError("Gap detail rows must cover every selected reporting window.")
    if period.gap_summary.total_recorded_gap_count is not None:
        if len(counts) != period.gap_summary.windows_with_evaluable_gap_counts:
            raise ValueError("Gap detail denominator differs from its summary.")
        if sum(counts) != period.gap_summary.total_recorded_gap_count:
            raise ValueError("Per-window gap counts do not reconcile to the period total.")


def _reason_label(reason: str | None) -> str | None:
    if reason is None:
        return None
    labels = {
        "missing_on_anchor": "Missing ON anchor",
        "missing_off_anchor": "Missing OFF anchor",
        "missing_anchor_event_id": "Missing anchor event ID",
        "conflicting_start_anchor_timestamp": "Conflicting start-anchor timestamp",
        "conflicting_end_anchor_timestamp": "Conflicting end-anchor timestamp",
        "candidate_gap_evidence_unavailable": "Candidate gap evidence unavailable",
        "individual_gap_durations_unavailable": "Individual gap durations unavailable",
        "candidate_build_result_has_no_candidate": "Candidate build result has no candidate",
        "candidate_build_identity_mismatch": "Candidate identity mismatch",
        "invalid_candidate_gap_interval": "Invalid candidate gap interval",
        "candidate_gap_summary_mismatch": "Candidate gap summary mismatch",
        "no_candidate": "No candidate",
        "candidate_evaluation_unavailable": "Candidate evaluation unavailable",
    }
    return labels.get(reason, reason.replace("_", " ").capitalize())


def _format_date(value: date) -> str:
    return f"{value:%b} {value.day}, {value.year}"
