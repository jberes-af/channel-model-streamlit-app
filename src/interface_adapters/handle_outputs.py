# src/interface_adapters/handle_outputs.py

from collections import defaultdict
from collections.abc import Mapping
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from src.domain.entities import (
    RtmAnnualRevenuePerPatient,
    ProviderAnnualProfit,
    AlertaHomeProfitProfile,
)
from src.infrastructure.config.app_config import (
    RtmProviderAssumptions,
    RtmPlatformProviderAssumptions,
    CptCodeAssumptions,
    HostInputs,
)


def _markdown_table(
        headers: tuple[str, ...],
        rows: list[tuple[str, ...]],
        right_justify_all: bool = False,
) -> str:
    if not headers:
        raise ValueError("headers must not be empty")

    separator_cells = ["---"] * len(headers)

    if right_justify_all:
        for index in range(1, len(headers)):
            separator_cells[index] = "---:"
    else:
        separator_cells[-1] = "---:"

    header_row = "| " + " | ".join(headers) + " |"
    separator = "| " + " | ".join(separator_cells) + " |"
    body_rows = [
        "| " + " | ".join(row) + " |"
        for row in rows
    ]

    return "\n".join([header_row, separator, *body_rows])


def _display_alerta_home_economics(
        assumptions: RtmPlatformProviderAssumptions,
        economics: AlertaHomeProfitProfile,
) -> str:
    rows_inputs = [
        ("Setup Fee", f"${assumptions.installation_charge:.2f} / installation"),
        ("Provider Subscription Price", f"${assumptions.subscription_per_month_provider:.2f} / month"),
        ("Tenant Subscription Price", f"${assumptions.subscription_per_month_tenant:.2f} / month"),
        ("Hardware Cost", f"${assumptions.kit_hardware_cost:.2f} / kit"),
        ("Cloud Cost", f"${assumptions.cloud_cost_per_kit_per_month:.2f} / month / kit"),
        ("Kit Installation Rate", f"{assumptions.kit_installations_per_business_day} / day"),
        ("Installation Technician Cost", f"${assumptions.annual_cost_installation_technician:,.0f} / year"),
    ]

    installation_sales = [
        "Installation Service Revenue",
        *(f"{value:,.0f}" for value in economics.revenues.installation_service_revenues),
    ]

    provider_sales = [
        "Provider Subscription Revenue",
        *(f"{value:,.0f}" for value in economics.revenues.subscription_provider_revenues),
    ]

    tenant_sales = [
        "Tenant Subscription Revenue",
        *(f"{value:,.0f}" for value in economics.revenues.subscription_tenant_revenues),
    ]

    total_sales = [
        "**Total Revenue**",
        *(f"{value:,.0f}" for value in economics.revenues.total_revenues),
    ]

    hardware_costs = [
        "Hardware Costs",
        *(f"({value:,.0f})" for value in economics.hardware_costs),
    ]

    installation_costs = [
        "Kit Installation Costs",
        *(f"({value:,.0f})" for value in economics.kit_installation_costs),
    ]

    cloud_costs = [
        "Cloud Costs",
        *(f"({value:,.0f})" for value in economics.cloud_costs),
    ]

    total_costs = [
        "**Total Cost of Sales**",
        *(f"({value:,.0f})" for value in economics.total_costs),
    ]

    gross_profit = [
        "**Profit Before SG&A**",
        *(f"{value:,.0f}"
          if value >= 0 else f"({value:,.0f})"
          for value in economics.profit_before_sga),
    ]

    sga = [
        "SG&A Expenses",
        *(f"({value:,.0f})" for value in economics.sga_expenses),
    ]

    ebitda = [
        "**EBITDA**",
        *(f"{value:,.0f}"
          if value >= 0 else f"({value:,.0f})"
          for value in economics.ebitda),
    ]

    rows_p_and_l = [
        tuple(installation_sales),
        tuple(provider_sales),
        tuple(tenant_sales),
        tuple(total_sales),
        tuple(hardware_costs),
        tuple(installation_costs),
        tuple(cloud_costs),
        tuple(total_costs),
        tuple(gross_profit),
        tuple(sga),
        tuple(ebitda),
    ]

    table_1: str = _markdown_table(("Item", "Value"), rows_inputs)
    table_2: str = _markdown_table(
        ("Item", "1^st^ Model Year", "2^nd^ Model Year", "3^rd^ Model Year"),
        rows_p_and_l,
        right_justify_all=True,
    )

    foot_note: str = (f"_Note: Model-Year-1 does not include additional "
                      f"cash burden from current outstanding payables, ~$175K._")

    return "\n\n".join([
        f"##  ⚙️️ Alerta Home Economic Model\n",
        f"#### Assumptions",
        table_1,
        "<br>",
        f"### Alerta Home Model Results",
        table_2,
        "<br>",
        foot_note,
        "<br>",
    ])


def _display_user_inputs(
        patient_count: int,
        provider_inputs: RtmProviderAssumptions,
        cpt_code_inputs: CptCodeAssumptions,
) -> str:
    table_1_mapping = {
        "Patient count": f"{patient_count:,}",
        "Provider labor + overhead rate": f"${provider_inputs.provider_cost_rate:.2f} / hour",
        "Interaction probability": f"{provider_inputs.interaction_probability:.1%}",
        "Billing cost-of-sales": f"{provider_inputs.billing_cost_of_sales_percent}%",
        "Alerta Home subscription": f"${provider_inputs.alerta_home_subscription_provider:.2f} / month",
    }

    rows = list(table_1_mapping.items())

    rows_2 = [
        (f"{code}", f"{cpt_code_inputs.cpt_code_definitions[code]}", f"{price:.2f}")
        for code, price in sorted(cpt_code_inputs.cpt_code_prices.items())
    ]

    rows_3 = [
        (f"{low} to {high}", f"{weight:.1%}")
        for (low, high), weight in zip(
            provider_inputs.minute_bands,
            provider_inputs.minute_weights,
        )
    ]

    rows_4 = [
        (f"{months}", f"{weight:.1%}")
        for months, weight in zip(
            provider_inputs.active_month_counts,
            provider_inputs.active_month_weights,
        )
    ]

    rows_5 = [
        (f"{low} to {high}", f"{weight:.1%}")
        for (low, high), weight in zip(
            provider_inputs.device_day_bands,
            provider_inputs.device_day_weights,
        )
    ]

    table_1: str = _markdown_table(("Assumption", "Value"), rows)
    table_2: str = _markdown_table(("Code", "Definition", "Price ($)"), rows_2)
    table_3: str = _markdown_table(("Minute Range", "%-Occurrence"), rows_3)
    table_4: str = _markdown_table(("Active Months", "%-Occurrence"), rows_4)
    table_5: str = _markdown_table(("Device-Days Range", "%-Occurrence"), rows_5)

    return "\n\n".join([
        f"## 🖇️ Appendix: Model Inputs\n",
        f"#### Provider Assumptions",
        table_1,
        "<br>",
        f"#### Management Minutes per Patient-Month Assumptions",
        table_3,
        "<br>",
        f"#### Management-active Months per Patient-Year Assumptions",
        table_4,
        "<br>",
        f"#### Device-Days Assumptions",
        table_5,
        "<br>",
        f"#### CPT Code Prices Assumptions",
        table_2,
        "<br>",
    ])


def _display_patient_counts(
        revenue_profiles: tuple[RtmAnnualRevenuePerPatient, ...],
) -> str:
    total_patient_count = len(revenue_profiles)

    patients_with_revenue: int = sum(
        patient.total_revenue > Decimal("0.00")
        for patient in revenue_profiles
    )

    rows: list[tuple[str, str]] = [
        (f"Total number of patients", f"{total_patient_count:,}"),
        (f"Patients generating RTM revenue", f"{patients_with_revenue:,}"),
    ]

    table: str = _markdown_table(("Assumption", "Value"), rows)
    return "\n\n".join([
        f"## ⚕️ RTM Provider Economic Model\n",
        f"#### Inputs: Patient Count",
        table,
        "<br>",
    ])


def _display_summary_results(
        profit_profiles: ProviderAnnualProfit,
):
    lines: list[tuple[str, str]] = [
        (f"Total modeled RTM management minutes", f"{profit_profiles.total_minutes_billed:,}"),
        (f"Total RTM revenue", f"${profit_profiles.total_revenue:,.2f}"),
        (f"Provider management cost", f"${profit_profiles.total_provider_management_cost:,.2f}"),
        (f"Provider billing cost", f"${profit_profiles.total_billing_cost:,.2f}"),
        (f"Alerta Home cost", f"${profit_profiles.total_alerta_home_cost:,.2f}"),
        (f"Total provider cost", f"${profit_profiles.total_cost:,.2f}"),
        (f"Net Provider profit", f"${profit_profiles.total_profit:,.2f}"),
        (f"Profit / Sales", f"{100 * profit_profiles.profit_to_sales_ratio:.1f}%"),
    ]

    table: str = _markdown_table(("Item", "Value"), lines)
    return "\n\n".join([
        "### Provider Model Results",
        table,
        "<br>"
    ])


def _display_averages_per_patient(
        patient_count: int,
        profit_profiles: ProviderAnnualProfit,
) -> str:
    if patient_count == 0:
        return "Average per-patient results unavailable: no patients."

    average_annual_revenue_per_patient = (
            profit_profiles.total_revenue / Decimal(patient_count)
    )
    average_annual_profit_per_patient = (
            profit_profiles.total_profit / Decimal(patient_count)
    )
    average_profit_per_patient_month = (
            profit_profiles.total_profit / Decimal(patient_count * 12)
    )

    lines: list[tuple[str, str]] = [
        (f"Average annual RTM revenue per patient: ",
         f"${average_annual_revenue_per_patient:,.2f}"),

        (f"Average annual RTM profit per patient: ",
         f"${average_annual_profit_per_patient:,.2f}"),

        (f"Average profit per subscribed patient-month: ",
         f"${average_profit_per_patient_month:,.2f}"),

    ]

    table: str = _markdown_table(("Item", "Value"), lines)
    return "\n\n".join([
        f"#### Averages per Patient",
        table,
        "<br>"
    ]
    )


def _display_revenues_by_cpt_code(
        cpt_code_definitions: Mapping[str, str],
        revenue_profiles: tuple[RtmAnnualRevenuePerPatient, ...],
) -> str:
    units_by_code: dict[str, int] = defaultdict(int)
    revenue_by_code: dict[str, Decimal] = defaultdict(
        lambda: Decimal("0.00")
    )

    for patient in revenue_profiles:
        for item in patient.revenue_by_code:
            units_by_code[item.cpt_code] += item.units
            revenue_by_code[item.cpt_code] += item.total_revenue

    lines: list[tuple[str, ...]] = []
    for code in sorted(units_by_code):
        lines.append(
            (f"{code}",
             f"{cpt_code_definitions[code]}",
             f"{units_by_code[code]:,}",
             f"{revenue_by_code[code]:,.2f}"
             )
        )

    table: str = _markdown_table(("Code", "Definition", "Units", "Revenue ($)"), lines)

    description = "\n".join([
        f"A **unit** represents a different service interval depending on the CPT code:",
        f"- 98977 and 98985: one unit for an eligible 30-day device-monitoring period.",
        f"- 98979 or 98980: one unit for an eligible calendar month at the corresponding management-time tier.",
        f"- 98981: one unit for each additional qualifying 20 minutes of management time.",
    ]
    )

    return "\n\n".join([
        f"#### Annual Revenues by CPT Code",
        table,
        description,
        "<br>"
    ])


def _display_tenant_section(
        alerta_home_subscription_tenant: Decimal,
        alerta_home_installation_fee: Decimal,
        tenant_installation_discount: Decimal,
) -> str:
    net_fee = alerta_home_installation_fee - tenant_installation_discount

    rows: list[tuple[str, str]] = [
        # (f"Resident count", f"{patient_count:,}"),
        ("Tenant Subscription Price", f"${alerta_home_subscription_tenant:.2f} / month"),
        ("Kit Setup Fee", f"${alerta_home_installation_fee:.2f} / installation"),
        ("Tenant Setup Fee Discount", f"${tenant_installation_discount:.2f} / installation"),
        ("Net Kit Setup Fee", f"${net_fee:.2f} / installation"),
    ]

    table: str = _markdown_table(("Item", "Value"), rows)
    return "\n\n".join([
        f"## 🏤️ Tenant / Kit Owner Economic Model\n",
        table,
        "<br>",
    ])


def display_results(
        output_path_file: Path,
        inputs: HostInputs,
        revenue_profiles: tuple[RtmAnnualRevenuePerPatient, ...],
        provider_profit_profiles: ProviderAnnualProfit,
        # alerta_home_profit_profiles: AlertaHomeAnnualProfit,
        alerta_home_profit_profiles: AlertaHomeProfitProfile,
        version: str,
) -> None:
    header: str = "\n\n".join([
        f"# Simple RTM Economic Model: v.{version}",
        f"📅 Created: **{datetime.now().strftime('%B %#d, %Y')}**",
        "<br>",
    ]
    )

    model_inputs: str = _display_user_inputs(
        patient_count=inputs.patient_count,
        provider_inputs=inputs.rtm_provider_assumptions,
        cpt_code_inputs=inputs.cpt_code_inputs,
    )

    patient_count_section: str = _display_patient_counts(
        revenue_profiles=revenue_profiles,
    )

    provider_section: str = _display_summary_results(
        profit_profiles=provider_profit_profiles,
    )

    cpt_code_sales_detail_section = _display_revenues_by_cpt_code(
        cpt_code_definitions=inputs.cpt_code_inputs.cpt_code_definitions,
        revenue_profiles=revenue_profiles
    )

    tenant_section: str = _display_tenant_section(
        # patient_count=inputs.patient_count,
        alerta_home_subscription_tenant=(
            inputs.alerta_home_assumptions.subscription_per_month_tenant
        ),
        alerta_home_installation_fee=(
            inputs.alerta_home_assumptions.installation_charge
        ),
        tenant_installation_discount=(
            inputs.alerta_home_assumptions.tenant_installation_charge_discount
        ),
    )

    alerta_home_section: str = _display_alerta_home_economics(
        assumptions=inputs.alerta_home_assumptions,
        economics=alerta_home_profit_profiles,
    )

    sections = [
        header,
        f"",
        patient_count_section,
        provider_section,
        cpt_code_sales_detail_section,
    ]

    if len(revenue_profiles) > 0:
        sections.append(
            _display_averages_per_patient(
                patient_count=len(revenue_profiles),
                profit_profiles=provider_profit_profiles,
            )
        )

    sections.append(tenant_section)

    sections.append(alerta_home_section)
    sections.append(model_inputs)
    # sections.append(cpt_code_sales_detail_section)

    # --- WRITE MARKDOWN FILE

    content = "\n\n".join(sections)
    output_path_file.write_text(content, encoding="utf-8")
