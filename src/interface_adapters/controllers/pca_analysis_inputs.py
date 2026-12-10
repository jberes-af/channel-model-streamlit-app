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
    practitioner_minutes_collection_share: Decimal
    ccc_minutes_collection_share: Decimal

    practitioner_device_collection_share: Decimal
    ccc_device_collection_share: Decimal
    include_device_service_scenario: bool
    device_day_band_weights: tuple[Decimal, Decimal, Decimal]
    device_service_eligibility: Decimal

    qualifying_management_time_share: Decimal
    management_service_eligibility: Decimal
    qualifying_live_interaction_eligibility: Decimal
    collection_realization: Decimal


PCA_DEFAULT_INPUTS = PcaAnalysisInputs(
    weekly_paid_hours=Decimal("40"),
    weeks_per_month=Decimal("4"),
    productive_time_fraction=Decimal("0.95"),
    coordination_time_fraction=Decimal("0"),
    session_count_distribution=DistributionInputs(
        minimum=Decimal("1"), mode=Decimal("3"), maximum=Decimal("5")
    ),
    session_duration_distribution=DistributionInputs(
        minimum=Decimal("5"), mode=Decimal("10"), maximum=Decimal("20")
    ),
    random_seed=2026,
    simulation_trials=500,
    bundled_fee_per_patient_month=Decimal("50"),
    pca_hourly_wage=Decimal("30"),
    practitioner_minutes_collection_share=Decimal("0.50"),
    ccc_minutes_collection_share=Decimal("0.25"),
    practitioner_device_collection_share=Decimal("0"),
    ccc_device_collection_share=Decimal("0"),
    include_device_service_scenario=False,
    device_day_band_weights=(Decimal("0"), Decimal("0"), Decimal("0")),
    device_service_eligibility=Decimal("0"),
    qualifying_management_time_share=Decimal("0.95"),
    management_service_eligibility=Decimal("1"),
    qualifying_live_interaction_eligibility=Decimal("0.95"),
    collection_realization=Decimal("1"),
)
