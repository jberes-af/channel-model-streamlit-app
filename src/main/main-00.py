# src/main/main.py

from os import startfile
from pathlib import Path

from src.domain.entities import (
    RtmPatientMonthProfile,
    RtmAnnualRevenuePerPatient,
    ProviderAnnualProfit,
    AlertaHomeProfitProfile,
)
from src.application.legacy.generate_patient_rtm_profiles import (
    get_profiles,
)
from src.application.legacy.calculate_revenues_use_case import (
    calculate_patient_annual_revenues,
)
from src.application.legacy.calculate_provider_profit_use_case import (
    calculate_patient_profit_profiles,
)
from src.application.legacy.calculate_alerta_home_economics_use_case import (
    calculate_alerta_home_profit_profiles,
)
from src.interface_adapters.handle_outputs import (
    display_results,
)
from src.infrastructure.config.app_config import (
    CptCodeAssumptions,
    RtmProviderAssumptions,
    RtmPlatformProviderAssumptions,
    HostInputs,
    load_host_inputs,
)

ROOT_DIR = Path(__file__).parent.parent.parent


# --- PROGRAM

def main() -> None:
    # --- INPUTS

    host_inputs: HostInputs = load_host_inputs()
    provider_inputs: RtmProviderAssumptions = host_inputs.rtm_provider_assumptions
    cpt_code_inputs: CptCodeAssumptions = host_inputs.cpt_code_inputs
    alerta_home_inputs: RtmPlatformProviderAssumptions = host_inputs.alerta_home_assumptions

    # --- GENERATE RANDOM CPT CODE PROFILES PER PATIENT-MONTH

    profiles: tuple[RtmPatientMonthProfile, ...] = get_profiles(
        patient_count=host_inputs.patient_count,
        interaction_probability=provider_inputs.interaction_probability,
        minute_bands=provider_inputs.minute_bands,
        minute_weights=provider_inputs.minute_weights,
        active_month_counts=provider_inputs.active_month_counts,
        active_month_weights=provider_inputs.active_month_weights,
        device_day_bands=provider_inputs.device_day_bands,
        device_day_weights=provider_inputs.device_day_weights,
    )

    # --- CALCULATE REVENUE

    annual_revenues_per_patient: tuple[RtmAnnualRevenuePerPatient, ...] = (
        calculate_patient_annual_revenues(
            profiles=profiles,
            cpt_price_mapping=cpt_code_inputs.cpt_code_prices,
        )
    )

    # --- CALCULATE ANNUAL PROVIDER PROFIT PER PATIENT INCLUDING ALERTA HOME COSTS

    annual_provider_profit_profiles: ProviderAnnualProfit = (
        calculate_patient_profit_profiles(
            revenue_profiles=annual_revenues_per_patient,
            provider_cost_rate=provider_inputs.provider_cost_rate,
            billing_cost_of_sales_percent=provider_inputs.billing_cost_of_sales_percent,
            alerta_home_monthly_subscription=provider_inputs.alerta_home_subscription_provider,
        )
    )

    # --- CALCULATE ALERTA HOME ECONOMICS

    annual_alerta_home_profit: AlertaHomeProfitProfile = (
        calculate_alerta_home_profit_profiles(
            installation_charge=alerta_home_inputs.installation_charge,
            subscription_per_month_provider=alerta_home_inputs.subscription_per_month_provider,
            subscription_per_month_tenant=alerta_home_inputs.subscription_per_month_tenant,
            kit_hardware_cost=alerta_home_inputs.kit_hardware_cost,
            cloud_cost_per_kit_per_month=alerta_home_inputs.cloud_cost_per_kit_per_month,
            business_days_per_year=alerta_home_inputs.business_days_per_year,
            kit_installations_per_business_day=alerta_home_inputs.kit_installations_per_business_day,
            annual_technician_cost=alerta_home_inputs.annual_cost_installation_technician,
            patient_count=len(annual_revenues_per_patient),
            model_year_count=alerta_home_inputs.model_year_count,
        )
    )

    # --- PRESENT RESULTS

    output_path_file = ROOT_DIR / "data" / host_inputs.output_file_name

    display_results(
        output_path_file=output_path_file,
        inputs=host_inputs,
        revenue_profiles=annual_revenues_per_patient,
        provider_profit_profiles=annual_provider_profit_profiles,
        alerta_home_profit_profiles=annual_alerta_home_profit,
        version=host_inputs.version,
    )

    startfile(output_path_file)


if __name__ == "__main__":
    main()
