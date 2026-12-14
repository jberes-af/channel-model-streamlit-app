# src/application/use_cases/pca_model/pca_scenario_comparison_dtos.py

from dataclasses import dataclass
from decimal import Decimal

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisRequest,
    SimulationMetricSummary,
)
from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentComparisonResponse,
)


@dataclass(frozen=True)
class PcaScenarioComparisonSettings:
    session_count_modes: tuple[int, ...]
    session_duration_modes: tuple[Decimal, ...]
    device_mode_candidates: tuple[str, ...]
    default_device_modes: tuple[str, ...]
    management_allocations_pct: tuple[tuple[int, int], ...]
    device_allocations_pct: tuple[tuple[int, int], ...]
    device_day_band_weights: tuple[Decimal, Decimal, Decimal]
    device_service_eligibility: Decimal
    trials_per_scenario: int
    maximum_scenarios: int
    fixed_fee_candidates: tuple[Decimal, ...]
    maximum_payment_arrangements: int
    payment_benchmark_fee: Decimal
    default_device_allocations_pct: tuple[tuple[int, int], ...] = ()
    default_session_duration_modes: tuple[Decimal, ...] = ()


@dataclass(frozen=True)
class PcaScenarioAllocation:
    practitioner_share: Decimal
    ccc_share: Decimal

    @property
    def alerta_share(self) -> Decimal:
        return Decimal("1") - self.practitioner_share - self.ccc_share


@dataclass(frozen=True)
class PcaScenarioComparisonRequest:
    base_request: PcaAnalysisRequest
    session_count_modes: tuple[int, ...]
    session_duration_modes: tuple[Decimal, ...]
    device_mode_candidates: tuple[str, ...]
    management_allocations: tuple[PcaScenarioAllocation, ...]
    device_allocations: tuple[PcaScenarioAllocation, ...]
    device_day_band_weights: tuple[Decimal, Decimal, Decimal]
    device_service_eligibility: Decimal
    trials_per_scenario: int
    maximum_scenarios: int
    fixed_fee_candidates: tuple[Decimal, ...]
    maximum_payment_arrangements: int
    payment_benchmark_fee: Decimal


@dataclass(frozen=True)
class PcaScenarioResult:
    session_count_mode: int
    session_duration_mode: Decimal
    device_monitoring: str
    management_allocation: PcaScenarioAllocation
    device_allocation: PcaScenarioAllocation | None
    valid_trial_count: int
    incomplete_trial_count: int
    zero_patient_trial_count: int
    evaluable_trial_count: int
    fee_covered_trial_count: int
    fee_coverage_fraction: Decimal | None
    mean_patients_served: Decimal | None
    ccc_funding_per_patient_summary: SimulationMetricSummary | None
    funding_surplus_per_patient_summary: SimulationMetricSummary | None
    ccc_management_receipts_per_patient_mean: Decimal | None
    ccc_device_receipts_per_patient_mean: Decimal | None
    mean_funding_surplus_per_patient: Decimal | None
    management_collections_per_patient_mean: Decimal | None
    device_collections_per_patient_mean: Decimal | None
    combined_collections_per_patient_mean: Decimal | None
    combined_collections_mean: Decimal | None
    alerta_receipts_per_patient_mean: Decimal | None


@dataclass(frozen=True)
class PcaScenarioComparisonResponse:
    random_seed: int
    trials_per_scenario: int
    fee_per_patient_month: Decimal
    fee_denominator_description: str
    scenario_count: int
    scenarios: tuple[PcaScenarioResult, ...]
    payment_comparison: PcaPaymentComparisonResponse | None = None
