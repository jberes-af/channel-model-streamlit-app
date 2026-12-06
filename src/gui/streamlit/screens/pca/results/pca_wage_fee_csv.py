# src/gui/streamlit/screens/pca/results/pca_wage_fee_csv.py

import csv
from io import StringIO

from src.application.use_cases.pca.pca_wage_fee_dtos import (
    PcaWageFeeComparisonResponse,
)


def pca_wage_fee_csv(response: PcaWageFeeComparisonResponse) -> str:
    output = StringIO(newline="")
    fields = (
        "source_simulation_id", "random_seed", "requested_trial_count",
        "valid_trial_count", "incomplete_trial_count",
        "trial_id", "patients_admitted", "zero_workload_admitted_patients",
        "paid_pca_hours", "expected_management_collections", "practitioner_share",
        "pca_hourly_wage", "proposed_fee_per_patient_month", "wage_expense",
        "wage_cost_per_patient", "proposed_fee_receipts", "receipts_after_wages",
        "post_practitioner_pool", "pool_per_patient",
        "collections_remaining_after_fee", "collections_remaining_after_fee_per_patient",
        "ccc_receipts_per_paid_hour", "fee_covered_by_post_practitioner_pool",
    )
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for trial in response.trial_comparisons:
        writer.writerow({
            "source_simulation_id": response.source_simulation_id,
            "random_seed": response.random_seed,
            "requested_trial_count": response.requested_trial_count,
            "valid_trial_count": response.valid_trial_count,
            "incomplete_trial_count": response.incomplete_trial_count,
            "trial_id": trial.trial_id,
            "patients_admitted": trial.patients_admitted,
            "zero_workload_admitted_patients": trial.zero_workload_admitted_patients,
            "paid_pca_hours": trial.paid_pca_hours,
            "expected_management_collections": trial.expected_management_collections,
            "practitioner_share": trial.practitioner_share,
            "pca_hourly_wage": response.wage,
            "proposed_fee_per_patient_month": response.proposed_fee,
            "wage_expense": trial.wage_expense,
            "wage_cost_per_patient": trial.wage_cost_per_patient,
            "proposed_fee_receipts": trial.proposed_fee_receipts,
            "receipts_after_wages": trial.receipts_after_wages,
            "post_practitioner_pool": trial.post_practitioner_pool,
            "pool_per_patient": trial.pool_per_patient,
            "collections_remaining_after_fee": trial.collections_remaining_after_fee,
            "collections_remaining_after_fee_per_patient": trial.collections_remaining_after_fee_per_patient,
            "ccc_receipts_per_paid_hour": trial.ccc_receipts_per_paid_hour,
            "fee_covered_by_post_practitioner_pool": trial.fee_covered_by_post_practitioner_pool,
        })
    return output.getvalue()
