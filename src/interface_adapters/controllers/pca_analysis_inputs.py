# src/interface_adapters/controllers/pca_analysis_inputs.py

from dataclasses import dataclass
from decimal import Decimal

from src.infrastructure.config.app_config import (
    WEEKLY_PAID_HOURS,
    WEEKS_PER_MONTH,
    PRODUCTIVE_TIME_FRACTION,
    COORDINATION_TIME_FRACTION,
    BUNDLED_FEE_PER_PATIENT_MONTH,
    PCA_HOURLY_WAGE,
    PRACTITIONER_MINUTES_COLLECTION_SHARE,
    CCC_MINUTES_COLLECTION_SHARE,
    PRACTITIONER_DEVICE_COLLECTION_SHARE,
    CCC_DEVICE_COLLECTION_SHARE,
    INCLUDE_DEVICE_SERVICE_SCENARIO,
    DEVICE_SERVICE_ELIGIBILITY,
    QUALIFYING_MANAGEMENT_TIME_SHARE,
    MANAGEMENT_SERVICE_ELIGIBILITY,
    QUALIFYING_LIVE_INTERACTION_ELIGIBILITY,
    COLLECTION_REALIZATION,
    RANDOM_SEED,
    SIMULATION_TRIALS,

)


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
    weekly_paid_hours=Decimal(WEEKLY_PAID_HOURS),
    weeks_per_month=Decimal(WEEKS_PER_MONTH),
    productive_time_fraction=Decimal(PRODUCTIVE_TIME_FRACTION),
    coordination_time_fraction=Decimal(COORDINATION_TIME_FRACTION),
    session_count_distribution=DistributionInputs(
        minimum=Decimal("1"),
        mode=Decimal("3"),
        maximum=Decimal("5")
    ),
    session_duration_distribution=DistributionInputs(
        minimum=Decimal("5"),
        mode=Decimal("10"),
        maximum=Decimal("20")
    ),
    random_seed=int(RANDOM_SEED),
    simulation_trials=int(SIMULATION_TRIALS),
    bundled_fee_per_patient_month=Decimal(BUNDLED_FEE_PER_PATIENT_MONTH),
    pca_hourly_wage=Decimal(PCA_HOURLY_WAGE),
    practitioner_minutes_collection_share=Decimal(PRACTITIONER_MINUTES_COLLECTION_SHARE),
    ccc_minutes_collection_share=Decimal(CCC_MINUTES_COLLECTION_SHARE),
    practitioner_device_collection_share=Decimal(PRACTITIONER_DEVICE_COLLECTION_SHARE),
    ccc_device_collection_share=Decimal(CCC_DEVICE_COLLECTION_SHARE),
    include_device_service_scenario=INCLUDE_DEVICE_SERVICE_SCENARIO,
    device_day_band_weights=(
        Decimal("0.07"),
        Decimal("0.43"),
        Decimal("0.50")
    ),
    device_service_eligibility=Decimal(DEVICE_SERVICE_ELIGIBILITY),
    qualifying_management_time_share=Decimal(QUALIFYING_MANAGEMENT_TIME_SHARE),
    management_service_eligibility=Decimal(MANAGEMENT_SERVICE_ELIGIBILITY),
    qualifying_live_interaction_eligibility=Decimal(
        QUALIFYING_LIVE_INTERACTION_ELIGIBILITY),
    collection_realization=Decimal(COLLECTION_REALIZATION),
)
