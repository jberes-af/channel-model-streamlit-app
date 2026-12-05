# src/application/use_cases/pca/ccc_fee_funding_dtos.py

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class CccFeeFundingTrial:
    trial_number: int
    expected_management_collections: Decimal
    practitioner_receipts: Decimal
    patient_count: int
