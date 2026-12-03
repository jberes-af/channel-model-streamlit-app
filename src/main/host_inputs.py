# src/main/host_inputs.py

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from types import MappingProxyType

CPT_CODE_PRICES: Mapping[str, Decimal] = MappingProxyType({
    "98975": Decimal("21.71"),
    "98977": Decimal("51.44"),
    "98979": Decimal("26.39"),
    "98980": Decimal("54.11"),
    "98981": Decimal("41.42"),
    "98985": Decimal("51.44"),
})

CPT_CODE_DEFINITIONS: Mapping[str, str] = MappingProxyType({
    "98975": "Initial setup and education",
    "98977": "MSK device-data: 16–30 days per 30-day period",
    "98979": "Provider management: first 10 minutes per calendar month",
    "98980": "Provider management: first 20 minutes per calendar month",
    "98981": "Provider management: each additional 20 minutes",
    "98985": 'MSK device-data: 2–15 days per 30-day period',
})

PATIENT_COUNT = 1000
PROVIDER_COST_RATE = Decimal("55.00")
BILLING_CO_COST_OF_SALES_PERCENT: int = 10
ALERTA_HOME_SUBSCRIPTION_PER_MONTH_PROVIDER = Decimal("39.00")
ALERTA_HOME_SUBSCRIPTION_PER_TENANT = Decimal("49.00")
INTERACTION_PROBABILITY: float = 0.85

# the index of `weights` and `bands` match
MINUTE_BANDS = ((0, 9), (10, 19), (20, 39), (40, 59))
MINUTE_WEIGHTS = (0.05, 0.25, 0.50, 0.20)

DEVICE_DAY_BANDS = ((0, 1), (2, 15), (16, 30))
DEVICE_DAY_WEIGHTS = (0.07, 0.43, 0.5)

# the index of `weights` and `counts` match
ACTIVE_MONTH_COUNTS = (3, 6, 12)
# ACTIVE_MONTH_WEIGHTS = (0.25, 0.50, 0.25)  # A
# ACTIVE_MONTH_WEIGHTS = (0., 0.0, 1.0)  # B
# ACTIVE_MONTH_WEIGHTS = (0.1, 0.2, 0.7) # D-1
# ACTIVE_MONTH_WEIGHTS = (0.1, 0.3, 0.6) # D-2
ACTIVE_MONTH_WEIGHTS = (0.1, 0.3, 0.6)  # E-1

OUTPUT_FILE_SUFFIX: str = "E-1"

ALERTA_HARDWARE_COST_PER_PATIENT = Decimal("235.00")
KIT_INSTALLATIONS_PER_BUSINESS_DAY: int = 5
BUSINESS_DAYS_PER_YEAR: int = 230
CLOUD_COST_PER_KIT_PER_MONTH = Decimal("12.00")
TECHNICIAN_ANNUAL_COST = Decimal("65_000.00")
INSTALLATION_CHARGE = Decimal("99.00")
NUMBER_OF_YEARS_IN_MODEL: int = 3
TENANT_INSTALLATION_FEE_DISCOUNT = Decimal("22.00")

@dataclass(frozen=True)
class AlertaHomeAssumptions:
    installation_charge: Decimal
    subscription_per_month_provider: Decimal
    subscription_per_month_tenant: Decimal
    kit_hardware_cost: Decimal
    cloud_cost_per_kit_per_month: Decimal
    tenant_installation_charge_discount: Decimal

    business_days_per_year: int
    kit_installations_per_business_day: int
    annual_cost_installation_technician: Decimal

    model_year_count: int


@dataclass(frozen=True)
class RtmProviderAssumptions:
    provider_cost_rate: Decimal
    billing_cost_of_sales_percent: int
    alerta_home_subscription_provider: Decimal
    interaction_probability: float

    minute_bands: tuple[tuple[int, int], ...]
    minute_weights: tuple[float, ...]
    active_month_counts: tuple[int, ...]
    active_month_weights: tuple[float, ...]
    device_day_bands: tuple[tuple[int, int], ...]
    device_day_weights: tuple[float, ...]


@dataclass(frozen=True)
class CptCodeAssumptions:
    cpt_code_prices: Mapping[str, Decimal]
    cpt_code_definitions: Mapping[str, str]


@dataclass(frozen=True)
class HostInputs:
    patient_count: int

    cpt_code_inputs: CptCodeAssumptions

    rtm_provider_assumptions: RtmProviderAssumptions
    alerta_home_assumptions: AlertaHomeAssumptions

    output_file_name: str
    version: str


def load_host_inputs() -> HostInputs:
    return HostInputs(
        patient_count=PATIENT_COUNT,

        cpt_code_inputs=CptCodeAssumptions(
            cpt_code_prices=CPT_CODE_PRICES,
            cpt_code_definitions=CPT_CODE_DEFINITIONS,
        ),

        rtm_provider_assumptions=RtmProviderAssumptions(
            provider_cost_rate=PROVIDER_COST_RATE,
            billing_cost_of_sales_percent=BILLING_CO_COST_OF_SALES_PERCENT,
            alerta_home_subscription_provider=(
                ALERTA_HOME_SUBSCRIPTION_PER_MONTH_PROVIDER
            ),
            interaction_probability=INTERACTION_PROBABILITY,
            minute_bands=MINUTE_BANDS,
            minute_weights=MINUTE_WEIGHTS,
            active_month_counts=ACTIVE_MONTH_COUNTS,
            active_month_weights=ACTIVE_MONTH_WEIGHTS,
            device_day_bands=DEVICE_DAY_BANDS,
            device_day_weights=DEVICE_DAY_WEIGHTS,
        ),

        alerta_home_assumptions=(
            AlertaHomeAssumptions(
                installation_charge=INSTALLATION_CHARGE,
                subscription_per_month_provider=ALERTA_HOME_SUBSCRIPTION_PER_MONTH_PROVIDER,
                subscription_per_month_tenant=ALERTA_HOME_SUBSCRIPTION_PER_TENANT,
                kit_hardware_cost=ALERTA_HARDWARE_COST_PER_PATIENT,
                cloud_cost_per_kit_per_month=CLOUD_COST_PER_KIT_PER_MONTH,
                tenant_installation_charge_discount=TENANT_INSTALLATION_FEE_DISCOUNT,
                business_days_per_year=BUSINESS_DAYS_PER_YEAR,
                kit_installations_per_business_day=KIT_INSTALLATIONS_PER_BUSINESS_DAY,
                annual_cost_installation_technician=TECHNICIAN_ANNUAL_COST,
                model_year_count=NUMBER_OF_YEARS_IN_MODEL,
            )),

        output_file_name = f"rtm_billing_model_results-{OUTPUT_FILE_SUFFIX}.md",
        version = OUTPUT_FILE_SUFFIX,

    )
