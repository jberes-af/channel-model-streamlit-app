# src/interface_adapters/view_models/pca_collection_splits_view_model.py

from dataclasses import dataclass
from decimal import Decimal

from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary
from src.application.use_cases.pca.pca_collection_splits_dtos import (
    PcaCollectionSplitsResponse,
)


@dataclass(frozen=True)
class PcaCollectionSplitsTableRow:
    label: str
    metric_key: str
    mean_per_patient_month: Decimal | None


@dataclass(frozen=True)
class PcaCollectionSplitsDistributionRow:
    label: str
    summary: SimulationMetricSummary | None


@dataclass(frozen=True)
class PcaCollectionSplitsViewModel:
    response: PcaCollectionSplitsResponse
    table_rows: tuple[PcaCollectionSplitsTableRow, ...]
    distribution_rows: tuple[PcaCollectionSplitsDistributionRow, ...]
