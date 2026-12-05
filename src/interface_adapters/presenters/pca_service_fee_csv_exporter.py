# src/interface_adapters/presenters/pca_service_fee_csv_exporter.py

import csv
from io import StringIO

from src.application.use_cases.pca.pca_service_fee_dtos import (
    PcaServiceFeeAssessmentResponse,
)


def build_pca_service_fee_csv(response: PcaServiceFeeAssessmentResponse) -> str:
    output = StringIO(newline="")
    fields = (
        "source_simulation_id", "trial_id", "patients_admitted", "paid_pca_hours",
        "source_simulation_random_seed", "source_simulation_requested_trial_count",
        "source_simulation_valid_trial_count", "source_simulation_incomplete_trial_count",
        "source_simulation_fee_benchmark",
        "expected_management_collections", "practitioner_share", "pca_hourly_wage",
        "labor_burden_fraction", "other_ccc_variable_cost_per_patient",
        "other_ccc_fixed_monthly_cost", "ccc_target_margin",
        "proposed_ccc_fee_per_patient", "alerta_delivery_cost_per_patient",
        "alerta_required_contribution_per_patient", "post_practitioner_pool",
        "wage_expense", "wage_only_cost_per_patient",
        "proposed_fee_minus_wage_only_cost_per_patient", "ccc_total_cost",
        "ccc_cost_per_patient", "cost_supported_fee",
        "proposed_fee_minus_cost_supported_fee", "proposed_fee_receipts",
        "proposed_fee_receipts_per_paid_hour", "receipts_after_wages",
        "ccc_contribution", "ccc_contribution_margin",
        "post_practitioner_pool_per_patient", "alerta_affordable_fee",
        "proposed_fee_minus_alerta_affordable_fee",
        "alerta_residual_after_proposed_fee", "fee_covers_ccc_costs",
        "proposed_fee_meets_ccc_target_margin",
        "proposed_fee_leaves_alerta_contribution",
        "cost_supported_fee_within_alerta_ceiling", "status",
    )
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    request = response.request
    assumptions = {
        "source_simulation_id": response.source_simulation_id,
        "source_simulation_random_seed": request.source_simulation_random_seed,
        "source_simulation_requested_trial_count": request.source_simulation_requested_trial_count,
        "source_simulation_valid_trial_count": request.source_simulation_valid_trial_count,
        "source_simulation_incomplete_trial_count": request.source_simulation_incomplete_trial_count,
        "source_simulation_fee_benchmark": request.source_simulation_fee_benchmark,
        "pca_hourly_wage": request.pca_hourly_wage,
        "labor_burden_fraction": request.labor_burden_fraction,
        "other_ccc_variable_cost_per_patient": request.other_ccc_variable_cost_per_patient,
        "other_ccc_fixed_monthly_cost": request.other_ccc_fixed_monthly_cost,
        "ccc_target_margin": request.ccc_target_margin,
        "proposed_ccc_fee_per_patient": request.proposed_ccc_fee_per_patient,
        "alerta_delivery_cost_per_patient": request.alerta_delivery_cost_per_patient,
        "alerta_required_contribution_per_patient": request.alerta_required_contribution_per_patient,
    }
    for trial in response.trial_assessments:
        row = {name: getattr(trial, name) for name in fields if hasattr(trial, name)}
        row.update(assumptions)
        writer.writerow(row)
    return output.getvalue()
