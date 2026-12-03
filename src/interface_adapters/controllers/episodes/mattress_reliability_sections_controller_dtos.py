"""Prepared presentation sections shared by Overview and Episodes."""

from dataclasses import dataclass

from src.application.services.describe_data.describe_mattress_metric_reliability_overview import (
    MattressMetricReliabilityOverviewText,
)
from src.interface_adapters.view_models.episodes.reporting_window_breakdown_view_models import (
    SensorReportingWindowBreakdownViewModel,
)


@dataclass(frozen=True)
class MattressReliabilitySectionsControllerResult:
    overview_summaries: tuple[MattressMetricReliabilityOverviewText, ...]
    episodes_breakdowns: tuple[SensorReportingWindowBreakdownViewModel, ...]
