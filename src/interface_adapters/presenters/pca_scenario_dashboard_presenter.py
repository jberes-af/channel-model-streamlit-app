# src/interface_adapters/presenters/pca_scenario_dashboard_presenter.py

from decimal import Decimal

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioAllocation,
    PcaScenarioComparisonRequest,
    PcaScenarioResult,
)
from src.interface_adapters.view_models.pca_scenario_comparison_view_model import (
    PcaScenarioComparisonViewModel,
)
from src.interface_adapters.view_models.pca_scenario_dashboard_view_model import (
    PcaScenarioDashboardRow,
    PcaScenarioDashboardViewModel,
)


class PcaScenarioDashboardPresenter:
    def present(
        self,
        comparison: PcaScenarioComparisonViewModel,
        submitted_request: PcaScenarioComparisonRequest,
    ) -> PcaScenarioDashboardViewModel:
        rows = tuple(
            PcaScenarioDashboardRow(
                scenario_id=_scenario_id(result),
                label=_scenario_label(result),
                result=result,
            )
            for result in comparison.response.scenarios
        )
        evaluable = tuple(
            row for row in rows if row.result.evaluable_trial_count > 0
        )
        leader = next(
            (
                row for row in evaluable
                if row.result.ccc_funding_per_patient_summary is not None
            ),
            None,
        )
        if leader is not None:
            best_median = leader.result.ccc_funding_per_patient_summary.median
            for row in evaluable:
                summary = row.result.ccc_funding_per_patient_summary
                if summary is not None and summary.median > best_median:
                    leader = row
                    best_median = summary.median

        return PcaScenarioDashboardViewModel(
            fee_per_patient_month=submitted_request.base_request.bundled_fee_per_patient_month,
            rows=rows,
            evaluable_scenario_count=len(evaluable),
            excluded_scenario_count=len(rows) - len(evaluable),
            scenarios_meeting_fee_count=sum(
                row.result.fee_covered_trial_count > 0 for row in evaluable
            ),
            highest_median_scenario_id=leader.scenario_id if leader else None,
        )


def _scenario_id(result: PcaScenarioResult) -> str:
    management = result.management_allocation
    device = result.device_allocation
    return "|".join((
        str(result.session_count_mode),
        _decimal_key(result.session_duration_mode),
        result.device_monitoring.lower(),
        _allocation_key(management),
        _allocation_key(device) if device is not None else "off",
    ))


def _scenario_label(result: PcaScenarioResult) -> str:
    label = (
        f"{result.session_count_mode} sessions × "
        f"{result.session_duration_mode:g} min · Device {result.device_monitoring} · "
        f"Management P/CCC/AF {_share_label(result.management_allocation)}"
    )
    if result.device_allocation is not None:
        label += f" · Device P/CCC/AF {_share_label(result.device_allocation)}"
    return label


def _share_label(allocation: PcaScenarioAllocation) -> str:
    return "/".join((
        f"{allocation.practitioner_share:.0%}",
        f"{allocation.ccc_share:.0%}",
        f"{allocation.alerta_share:.0%}",
    ))


def _allocation_key(allocation: PcaScenarioAllocation) -> str:
    return f"{_decimal_key(allocation.practitioner_share)}:{_decimal_key(allocation.ccc_share)}"


def _decimal_key(value: Decimal) -> str:
    return format(value.normalize(), "f")
