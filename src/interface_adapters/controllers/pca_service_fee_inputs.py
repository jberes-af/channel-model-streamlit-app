# src/interface_adapters/controllers/pca_service_fee_inputs.py

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class PcaServiceFeeAssumptions:
    pca_hourly_wage: Decimal
    labor_burden_fraction: Decimal | None
    other_ccc_variable_cost_per_patient: Decimal | None
    other_ccc_fixed_monthly_cost: Decimal | None
    ccc_target_margin: Decimal
    proposed_ccc_fee_per_patient: Decimal
    alerta_delivery_cost_per_patient: Decimal | None
    alerta_required_contribution_per_patient: Decimal | None
