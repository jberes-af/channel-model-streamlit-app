# src/application/calculate_alerta_home_economics_use_case.py

from decimal import Decimal

from src.domain.entities import (
    AlertaHomeRevenues,
    AlertaHomeAnnualProfit,
    AlertaHomeProfitProfile,
)

CENT = Decimal("0.01")
MONTHS_PER_YEAR = 12


def _calculate_revenues(
        new_installations: int,
        installation_charge: Decimal,
        subscription_per_month_provider: Decimal,
        subscription_per_month_tenant: Decimal,
        model_year_count: int,
) -> AlertaHomeRevenues:
    if new_installations < 0:
        raise ValueError("new_installations must be non-negative")
    if model_year_count < 0:
        raise ValueError("model_year_count must be non-negative")

    installation_revenue_per_year: Decimal = (
        (new_installations * installation_charge).quantize(CENT)
    )

    installation_revenues: tuple[Decimal, ...] = tuple(
        installation_revenue_per_year
        for _ in range(model_year_count)
    )

    provider_subscription_revenues: tuple[Decimal, ...] = tuple(
        (
                year_number
                * new_installations
                * subscription_per_month_provider
                * MONTHS_PER_YEAR
        ).quantize(CENT)
        for year_number in range(1, model_year_count + 1)
    )

    tenant_subscription_revenues: tuple[Decimal, ...] = tuple(
        (
                year_number
                * new_installations
                * subscription_per_month_tenant
                * MONTHS_PER_YEAR
        ).quantize(CENT)
        for year_number in range(1, model_year_count + 1)
    )

    total_revenues: tuple[Decimal, ...] = tuple(
        (
                installation_revenues[i]
                + provider_subscription_revenues[i]
                + tenant_subscription_revenues[i]
        )
        for i in range(model_year_count)
    )

    return AlertaHomeRevenues(
        installation_service_revenues=installation_revenues,
        subscription_provider_revenues=provider_subscription_revenues,
        subscription_tenant_revenues=tenant_subscription_revenues,
        total_revenues=total_revenues,
    )


def _calculate_kit_hardware_costs(
        new_installations: int,
        kit_hardware_cost: Decimal,
        model_year_count: int,
) -> tuple[Decimal, ...]:
    if new_installations < 0:
        raise ValueError("new_installations must be non-negative")
    if model_year_count < 0:
        raise ValueError("model_year_count must be non-negative")

    kit_costs_per_year = (
            new_installations * kit_hardware_cost
    ).quantize(CENT)

    return tuple(
        kit_costs_per_year
        for _ in range(model_year_count)
    )


def _calculate_cloud_costs(
        new_installations: int,
        cloud_cost_per_kit_per_month: Decimal,
        model_year_count: int,
) -> tuple[Decimal, ...]:
    if new_installations < 0:
        raise ValueError("new_installations must be non-negative")
    if model_year_count < 0:
        raise ValueError("model_year_count must be non-negative")

    return tuple(
        (
                year_number
                * new_installations
                * cloud_cost_per_kit_per_month
                * MONTHS_PER_YEAR
        ).quantize(CENT)
        for year_number in range(1, model_year_count + 1)
    )


def _calculate_annual_installation_cost(
        new_installations: int,
        days_per_year: int,
        installations_per_day: int,
        annual_technician_cost: Decimal,
        model_year_count: int,
) -> tuple[Decimal, ...]:
    if new_installations < 0:
        raise ValueError("new_installations must be non-negative")
    if model_year_count < 0:
        raise ValueError("model_year_count must be non-negative")

    capacity_per_technician: int = installations_per_day * days_per_year

    if capacity_per_technician <= 0:
        raise ValueError("Annual installation capacity must be positive")

    # rule: fixed cost up to capacity; variable cost beyond capacity

    if new_installations <= capacity_per_technician:
        return tuple(
            annual_technician_cost.quantize(CENT)
            for _ in range(model_year_count)
        )

    else:
        cost: Decimal = (
                new_installations
                * annual_technician_cost
                / capacity_per_technician
        )

        return tuple(
            cost.quantize(CENT)
            for _ in range(model_year_count)
        )


def _calculate_alerta_home_profit(
        subscription_per_month_provider: Decimal,
        subscription_per_month_tenant: Decimal,
        kit_hardware_cost: Decimal,
        cloud_cost_per_kit_per_month: Decimal,
        business_days_per_year: int,
        kit_installations_per_business_day: int,
        annual_technician_cost: Decimal,
        patient_count: int,
) -> AlertaHomeAnnualProfit:
    installation_count: int = patient_count
    revenue: Decimal = patient_count * subscription_per_month_provider * 12
    hardware_cost: Decimal = installation_count * kit_hardware_cost

    kit_installation_costs: Decimal = _calculate_annual_installation_cost(
        days_per_year=business_days_per_year,
        installations_per_day=kit_installations_per_business_day,
        annual_technician_cost=annual_technician_cost,
        installations=installation_count,
    )

    cloud_costs: Decimal = installation_count * cloud_cost_per_kit_per_month * 12

    total_cost: Decimal = (
            hardware_cost
            + kit_installation_costs
            + cloud_costs
    )

    profit_before_sga: Decimal = revenue - total_cost

    return AlertaHomeAnnualProfit(
        installation_count=installation_count,
        revenue=revenue,
        hardware_costs=hardware_cost,
        kit_installation_costs=kit_installation_costs,
        cloud_costs=cloud_costs,
        profit_before_sga=profit_before_sga,
    )


def calculate_alerta_home_profit_profiles(
        installation_charge: Decimal,
        subscription_per_month_provider: Decimal,
        subscription_per_month_tenant: Decimal,
        kit_hardware_cost: Decimal,
        cloud_cost_per_kit_per_month: Decimal,
        business_days_per_year: int,
        kit_installations_per_business_day: int,
        annual_technician_cost: Decimal,
        patient_count: int,
        model_year_count: int,
) -> AlertaHomeProfitProfile:
    new_installations_annual: int = patient_count

    revenues = _calculate_revenues(
        new_installations=new_installations_annual,
        installation_charge=installation_charge,
        subscription_per_month_provider=subscription_per_month_provider,
        subscription_per_month_tenant=subscription_per_month_tenant,
        model_year_count=model_year_count,
    )

    hardware_costs: tuple[Decimal, ...] = _calculate_kit_hardware_costs(
        new_installations=new_installations_annual,
        kit_hardware_cost=kit_hardware_cost,
        model_year_count=model_year_count,
    )

    kit_installation_costs: tuple[Decimal, ...] = _calculate_annual_installation_cost(
        new_installations=new_installations_annual,
        days_per_year=business_days_per_year,
        installations_per_day=kit_installations_per_business_day,
        annual_technician_cost=annual_technician_cost,
        model_year_count=model_year_count,
    )

    cloud_costs: tuple[Decimal, ...] = _calculate_cloud_costs(
        new_installations=new_installations_annual,
        cloud_cost_per_kit_per_month=cloud_cost_per_kit_per_month,
        model_year_count=model_year_count,
    )

    total_costs: tuple[Decimal, ...] = tuple(
        (
                hardware_costs[i]
                + kit_installation_costs[i]
                + cloud_costs[i]
        )

        for i in range(model_year_count)
    )

    profit_before_sga: tuple[Decimal, ...] = tuple(
        (
                revenues.total_revenues[i]
                - total_costs[i]
        )

        for i in range(model_year_count)
    )

    sga: tuple[Decimal, ...] = (
        Decimal("1_229_000.00"),
        Decimal("1_528_000.00"),
        Decimal("1_888_000.00")
    )

    ebitda: tuple[Decimal, ...] = tuple(
        (
                profit_before_sga[i]
                - sga[i]
        )

        for i in range(model_year_count)
    )

    return AlertaHomeProfitProfile(
        revenues=revenues,
        hardware_costs=hardware_costs,
        kit_installation_costs=kit_installation_costs,
        cloud_costs=cloud_costs,
        total_costs=total_costs,
        profit_before_sga=profit_before_sga,
        sga_expenses=sga,
        ebitda=ebitda,
    )
