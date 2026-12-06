# src/interface_adapters/view_models/pca_wage_fee_view_model.py

from dataclasses import dataclass
from decimal import Decimal
from src.application.use_cases.pca.pca_wage_fee_dtos import (
    PcaWageFeeComparisonResponse,
)


@dataclass(frozen=True)
class PcaWageFeeChartMeasure:
    label: str
    mean: Decimal
    p10: Decimal
    p90: Decimal


@dataclass(frozen=True)
class PcaWageFeeComparisonViewModel:
    response: PcaWageFeeComparisonResponse
    chart_measures: tuple[PcaWageFeeChartMeasure, ...]
