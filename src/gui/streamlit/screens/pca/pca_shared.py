# src/gui/streamlit/screens/pca/pca_shared.py

from dataclasses import dataclass
from decimal import Decimal

from src.application.use_cases.pca import PcaAnalysisRequest



@dataclass(frozen=True)
class DistributionInputs:
    minimum: Decimal
    mode: Decimal
    maximum: Decimal

    @property
    def is_ordered(self) -> bool:
        return self.minimum <= self.mode <= self.maximum


@dataclass(frozen=True)
class PcaTimeAllocationInputs:
    weekly_paid_hours: Decimal
    weeks_per_month: Decimal
    productive_time_fraction: Decimal
    coordination_time_fraction: Decimal


@dataclass(frozen=True)
class PcaAssumptionsFormData:
    request: PcaAnalysisRequest
    session_count_distribution: DistributionInputs
    session_duration_distribution: DistributionInputs



def to_decimal_type(value: object) -> Decimal:
    return Decimal(str(value))
