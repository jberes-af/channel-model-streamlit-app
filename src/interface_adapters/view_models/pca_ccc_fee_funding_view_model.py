# src/interface_adapters/view_models/pca_ccc_fee_funding_view_model.py

from dataclasses import dataclass
from decimal import Decimal

from src.application.use_cases.pca.ccc_fee_funding_analysis import (
    CccFeeFundingAnalysisResult,
)


@dataclass(frozen=True)
class CccFeeFundingChartPointViewModel:
    allocation_percent: Decimal
    p10_receipts_per_patient: Decimal
    median_receipts_per_patient: Decimal
    p90_receipts_per_patient: Decimal


@dataclass(frozen=True)
class CccFeeFundingChartViewModel:
    fee_per_patient_month: Decimal
    points: tuple[CccFeeFundingChartPointViewModel, ...]
    median_line_intersection_percent: Decimal | None


@dataclass(frozen=True)
class PcaCccFeeFundingViewModel:
    analysis: CccFeeFundingAnalysisResult
    chart: CccFeeFundingChartViewModel
