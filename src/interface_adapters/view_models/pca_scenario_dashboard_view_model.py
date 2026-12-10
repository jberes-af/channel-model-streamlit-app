# src/interface_adapters/view_models/pca_scenario_dashboard_view_model.py

from dataclasses import dataclass
from decimal import Decimal

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioResult,
)


@dataclass(frozen=True)
class PcaScenarioDashboardRow:
    scenario_id: str
    label: str
    result: PcaScenarioResult


@dataclass(frozen=True)
class PcaScenarioDashboardViewModel:
    fee_per_patient_month: Decimal
    rows: tuple[PcaScenarioDashboardRow, ...]
    evaluable_scenario_count: int
    excluded_scenario_count: int
    scenarios_meeting_fee_count: int
    highest_median_scenario_id: str | None


@dataclass(frozen=True)
class PcaScenarioFundingRangePoint:
    scenario_id: str
    label: str
    detail_label: str
    p10: Decimal
    median: Decimal
    p90: Decimal
    difference_from_reference: Decimal | None


@dataclass(frozen=True)
class PcaScenarioFundingRangeChartViewModel:
    fee_per_patient_month: Decimal
    points: tuple[PcaScenarioFundingRangePoint, ...]
