# src/interface_adapters/view_models/pca_run_scenario_validation_view_model.py

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class PcaRunScenarioAssumptionDifference:
    field: str
    pca_analysis_value: str
    scenario_value: str


@dataclass(frozen=True)
class PcaRunScenarioReceiptMetric:
    metric: str
    pca_analysis: Decimal | None
    matched_scenario: Decimal | None
    difference: Decimal | None


@dataclass(frozen=True)
class PcaRunScenarioValidationViewModel:
    pca_run_saved: bool
    comparison_saved: bool
    match_status: str
    match_detail: str
    matched_scenario_label: str | None
    pca_run_id: int | None
    pca_seed: int | None
    pca_trial_count: int | None
    sweep_seed: int | None
    sweep_trial_count: int | None
    missing_match_settings: tuple[str, ...]
    assumption_differences: tuple[PcaRunScenarioAssumptionDifference, ...]
    assumptions_match: bool | None
    trial_data_consistent: bool | None
    trial_data_note: str | None
    receipt_status: str
    receipt_metrics: tuple[PcaRunScenarioReceiptMetric, ...]
    pca_fixed_fee: Decimal | None
    sweep_fixed_fee: Decimal | None
    sweep_median_ccc_receipts: Decimal | None
    sweep_fee_shortfall_or_surplus: Decimal | None
    pca_management_post_practitioner_pool: Decimal | None
    pca_device_post_practitioner_pool: Decimal | None
    pca_combined_post_practitioner_pool: Decimal | None
    pca_pool_remaining_after_fee: Decimal | None
    pca_wage_cost_per_patient: Decimal | None
    pca_after_wages_per_patient: Decimal | None
