# src/interface_adapters/controllers/pca_analysis_inputs.py

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class DistributionInputs:
    minimum: Decimal
    mode: Decimal
    maximum: Decimal

    @property
    def is_ordered(self) -> bool:
        return self.minimum <= self.mode <= self.maximum


@dataclass(frozen=True)
class PcaAnalysisInputs:
    weekly_paid_hours: Decimal
    weeks_per_month: Decimal
    productive_time_fraction: Decimal
    coordination_time_fraction: Decimal
    session_count_distribution: DistributionInputs
    session_duration_distribution: DistributionInputs
    random_seed: int
    simulation_trials: int
    bundled_fee_per_patient_month: Decimal
    pca_hourly_wage: Decimal
    practitioner_collection_share: Decimal
    ccc_collection_share: Decimal
    qualifying_management_time_share: Decimal
    management_service_eligibility: Decimal
    qualifying_live_interaction_eligibility: Decimal
    collection_realization: Decimal
