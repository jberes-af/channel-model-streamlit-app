# src/domain/entities.py

from dataclasses import dataclass

from decimal import Decimal


@dataclass(frozen=True)
class RtmPatientMonthProfile:
    patient_id: str
    month: int
    device_days: int
    cumulative_minutes: int
    has_interaction: bool
    cpt_codes: tuple[str, ...]


@dataclass(frozen=True)
class RtmCptCodeRevenue:
    cpt_code: str
    units: int
    unit_revenue: Decimal
    total_revenue: Decimal


@dataclass(frozen=True)
class ProviderCostPerPatient:
    patient_id: str
    management_cost: Decimal
    billing_cost: Decimal
    alerta_home_cost: Decimal
    total_cost: Decimal


@dataclass(frozen=True)
class ProviderProfitPerPatient:
    patient_id: str
    revenue: Decimal
    cost: Decimal
    profit: Decimal


@dataclass(frozen=True)
class RtmAnnualRevenuePerPatient:
    patient_id: str
    total_minutes: int
    total_revenue: Decimal
    revenue_by_code: tuple[RtmCptCodeRevenue, ...]


@dataclass(frozen=True)
class ProviderAnnualProfit:
    total_minutes_billed: int
    total_revenue: Decimal
    total_provider_management_cost: Decimal
    total_billing_cost: Decimal
    total_alerta_home_cost: Decimal
    total_cost: Decimal
    total_profit: Decimal
    cost_profiles: tuple[ProviderCostPerPatient, ...]
    profit_profiles: tuple[ProviderProfitPerPatient, ...]
    profit_to_sales_ratio: float


# --- ALERTA HOME

@dataclass(frozen=True)
class AlertaHomeRevenues:
    installation_service_revenues: tuple[Decimal, ...]
    subscription_provider_revenues: tuple[Decimal, ...]
    subscription_tenant_revenues: tuple[Decimal, ...]
    total_revenues: tuple[Decimal, ...]


@dataclass(frozen=True)
class AlertaHomeAnnualProfit:
    installation_count: int
    revenue: Decimal
    hardware_costs: Decimal
    kit_installation_costs: Decimal
    cloud_costs: Decimal
    profit_before_sga: Decimal


@dataclass(frozen=True)
class AlertaHomeProfitProfile:
    revenues: AlertaHomeRevenues
    hardware_costs: tuple[Decimal, ...]
    kit_installation_costs: tuple[Decimal, ...]
    cloud_costs: tuple[Decimal, ...]
    total_costs: tuple[Decimal, ...]
    profit_before_sga: tuple[Decimal, ...]
    sga_expenses: tuple[Decimal, ...]
    ebitda: tuple[Decimal, ...]
