# src/application/calculate_provider_profit_use_case.py

from decimal import Decimal

from src.domain.entities import (
    RtmAnnualRevenuePerPatient,
    ProviderCostPerPatient,
    ProviderProfitPerPatient,
    ProviderAnnualProfit,
)


def _calculate_management_cost(
        minutes: int,
        loaded_hourly_rate: Decimal,
) -> Decimal:
    return (
            Decimal(minutes)
            / Decimal("60")
            * loaded_hourly_rate
    ).quantize(Decimal("0.01"))


def calculate_patient_profit_profiles(
        revenue_profiles: tuple[RtmAnnualRevenuePerPatient, ...],
        provider_cost_rate: Decimal,
        billing_cost_of_sales_percent: int,
        alerta_home_monthly_subscription: Decimal,
) -> ProviderAnnualProfit:
    other_annual_costs: Decimal = Decimal("0.00")

    # --- NOTE: THESE ARE ANNUAL VALUES; INITIALIZE VALUES

    provider_costs_per_patient: list[ProviderCostPerPatient] = []
    provider_profit_per_patient: list[ProviderProfitPerPatient] = []

    total_annual_management_cost: Decimal = Decimal("0.00")
    total_annual_billing_cost: Decimal = Decimal("0.00")
    total_annual_alerta_home_cost: Decimal = Decimal("0.00")
    total_annual_cost: Decimal = Decimal("0.00")
    total_annual_profit: Decimal = Decimal("0.00")

    for profile in revenue_profiles:
        # --- CALCULATE COSTS

        management_cost: Decimal = _calculate_management_cost(
            minutes=profile.total_minutes,
            loaded_hourly_rate=provider_cost_rate,
        )

        # provider_cost: Decimal = management_cost + other_annual_costs

        billing_co_cost: Decimal = (
                profile.total_revenue
                * billing_cost_of_sales_percent
                / Decimal("100")
        ).quantize(Decimal("0.01"))

        alerta_home_cost: Decimal = alerta_home_monthly_subscription * 12

        total_cost = (
                management_cost
                + other_annual_costs
                + billing_co_cost
                + alerta_home_cost
        )

        provider_costs_per_patient.append(
            ProviderCostPerPatient(
                patient_id=profile.patient_id,
                management_cost=management_cost,
                billing_cost=billing_co_cost,
                alerta_home_cost=alerta_home_cost,
                total_cost=total_cost,
            )
        )

        profit = profile.total_revenue - total_cost

        provider_profit_per_patient.append(
            ProviderProfitPerPatient(
                patient_id=profile.patient_id,
                revenue=profile.total_revenue,
                cost=total_cost,
                profit=profit,
            )
        )

        total_annual_management_cost += management_cost
        total_annual_billing_cost += billing_co_cost
        total_annual_alerta_home_cost += alerta_home_cost
        total_annual_cost += total_cost
        total_annual_profit += profit

    # --- CALCULATE TOTAL

    total_annual_revenue: Decimal = sum(
        (patient.total_revenue for patient in revenue_profiles),
        Decimal("0.00"),
    )

    total_annual_minutes: int = sum(
        patient.total_minutes for patient in revenue_profiles
    )

    profit_to_sales_ratio = float(total_annual_profit / total_annual_revenue)

    return ProviderAnnualProfit(
        total_minutes_billed=total_annual_minutes,
        total_revenue=total_annual_revenue,
        total_provider_management_cost=total_annual_management_cost,
        total_billing_cost=total_annual_billing_cost,
        total_alerta_home_cost=total_annual_alerta_home_cost,
        total_cost=total_annual_cost,
        total_profit=total_annual_profit,
        cost_profiles=tuple(provider_costs_per_patient),
        profit_profiles=tuple(provider_profit_per_patient),
        profit_to_sales_ratio=profit_to_sales_ratio,
    )
