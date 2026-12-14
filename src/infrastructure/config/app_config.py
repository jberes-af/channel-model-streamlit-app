# src/infrastructure/config/app_config.py

from collections.abc import Mapping
from dataclasses import dataclass
from decimal import Decimal
from types import MappingProxyType
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonSettings,
)

CPT_CODE_PRICES: Mapping[str, Decimal] = MappingProxyType({
    "98975": Decimal("21.71"),
    "98977": Decimal("51.44"),
    "98979": Decimal("26.39"),
    "98980": Decimal("54.11"),
    "98981": Decimal("41.42"),
    "98985": Decimal("51.44"),

    "99453": Decimal("21.71"),
    "99454": Decimal("47.43"),
    "99445": Decimal("47.43"),
    "99457": Decimal("51.77"),
    "99458": Decimal("41.42"),
    "99470": Decimal("26.05"),
    "99091": Decimal("55.45"),

    "99490": Decimal("66.13"),
    "99439": Decimal("50.44"),
    "99491": Decimal("89.18"),
    "99437": Decimal("63.13"),
    "99487": Decimal("144.29"),
    "99489": Decimal("78.16"),

    "99424": Decimal("87.51"),
    "99425": Decimal("61.46"),
    "99426": Decimal("67.8"),
    "99427": Decimal("54.11"),

})

CPT_CODE_DEFINITIONS: Mapping[str, str] = MappingProxyType({
    "98975": "RTM Initial setup and education",
    "98977": "RTM MSK device-data: 16–30 days per 30-day period",
    "98979": "RTM Provider management: first 10 minutes per calendar month",
    "98980": "RTM Provider management: first 20 minutes per calendar month",
    "98981": "RTM Provider management: each additional 20 minutes",
    "98985": "RTM MSK device-data: 2–15 days per 30-day period",

    "99453": "RPM Initial setup & patient education",
    "99454": "RPM Standard device supply (16–30 days)",
    "99445": "RPM NEW shorter device supply (2–15 days)",
    "99457": "RPM First management threshold w/ live interaction",
    "99458": "RPM Additional management increments",
    "99470": "RPM NEW shorter management threshold (10 min)",
    "99091": "RPM Physician interpretation & data review",

    "99490": "CCM First 20 min clinical staff time",
    "99439": "CCM Additional 20 min increments",
    "99491": "CCM First 30 min physician/QHP time",
    "99437": "CCM Additional 30 min physician/QHP increments",
    "99487": "CCM Complex: first 60 min",
    "99489": "CCM Complex: additional 30 min",

    "99424": "PCM Physician/QHP: first 30 min",
    "99425": "PCM Physician/QHP: additional 30 min",
    "99426": "PCM Clinical staff: first 30 min",
    "99427": "PCM Clinical staff: additional 30 min",

})

# PATIENT_COUNT = 1000
# PROVIDER_COST_RATE = Decimal("55.00")
# BILLING_CO_COST_OF_SALES_PERCENT: int = 10
# ALERTA_HOME_SUBSCRIPTION_PER_MONTH_PROVIDER = Decimal("39.00")
# ALERTA_HOME_SUBSCRIPTION_PER_TENANT = Decimal("49.00")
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

# OUTPUT_FILE_SUFFIX: str = "E-1"

# ALERTA_HARDWARE_COST_PER_PATIENT = Decimal("235.00")
# KIT_INSTALLATIONS_PER_BUSINESS_DAY: int = 5
# BUSINESS_DAYS_PER_YEAR: int = 230
# CLOUD_COST_PER_KIT_PER_MONTH = Decimal("12.00")
# TECHNICIAN_ANNUAL_COST = Decimal("65_000.00")
# INSTALLATION_CHARGE = Decimal("99.00")
# NUMBER_OF_YEARS_IN_MODEL: int = 3
# TENANT_INSTALLATION_FEE_DISCOUNT = Decimal("22.00")


# Stored as fractional revenue shares (0.70 == 70% of revenue), not patients.
CHANNEL_CURRENT_SALES_PCT_RPM = Decimal("0.30")
CHANNEL_CURRENT_SALES_PCT_CCM = Decimal("0.70")

# CY 2026 phase-one scenario defaults. Cohorts are unique people, not a
# translation of the observed revenue mix. Counts and minute profiles are
# provisional editable planning assumptions.
CHANNEL_PATIENT_COUNT = 1000
# Migrated from 500/100/200/200: participating shares are 500/800, 100/800,
# 200/800. Neither is removed and the unchanged 1,000 now means participants.
CHANNEL_PROVISIONAL_COHORT_SHARES = (Decimal("0.625"), Decimal("0.125"), Decimal("0.250"))
CHANNEL_MINUTE_BANDS = ((0, 9), (10, 19), (20, 39), (40, 59))
CHANNEL_CCM_MINUTE_WEIGHTS = (Decimal("0.05"), Decimal("0.25"), Decimal("0.50"), Decimal("0.20"))
CHANNEL_RPM_MINUTE_WEIGHTS = (Decimal("0.05"), Decimal("0.25"), Decimal("0.50"), Decimal("0.20"))
CHANNEL_ACTIVE_MONTH_COUNTS = (3, 6, 12)
CHANNEL_ACTIVE_MONTH_WEIGHTS = (Decimal("0.10"), Decimal("0.30"), Decimal("0.60"))
CHANNEL_RPM_INTERACTION_PROBABILITY = Decimal("0.85")
CHANNEL_COLLECTION_RATE = Decimal("1.00")
CHANNEL_CCM_STAFF_COST_PER_HOUR = Decimal("0.00")
CHANNEL_RPM_STAFF_COST_PER_HOUR = Decimal("0.00")

CHANNEL_CPT_PRICES_2026 = MappingProxyType({
    "99490": Decimal("66.13"),
    "99439": Decimal("50.44"),
    "99470": Decimal("26.05"),
    "99457": Decimal("51.77"),
    "99458": Decimal("41.42"),
})
CHANNEL_CPT_PRICE_SOURCE = (
    "CY 2026 Medicare PFS national non-facility, non-QP reference (national GPCI 1.0); "
    "editable scenario input. Source: CMS CY 2026 MPFS final rule and MedPAC March 2026 "
    "payment table, checked 2026-12-02. Locality, QP status, payer mix, coverage, "
    "sequestration, and actual allowed amounts vary."
)

WEEKLY_PAID_HOURS: str = "40"
WEEKS_PER_MONTH: str = "4"
PRODUCTIVE_TIME_FRACTION: str = "0.95"
COORDINATION_TIME_FRACTION: str = "0"
BUNDLED_FEE_PER_PATIENT_MONTH: str = "25"
PCA_HOURLY_WAGE: str = "30"
PRACTITIONER_MINUTES_COLLECTION_SHARE: str = "0.50"
CCC_MINUTES_COLLECTION_SHARE: str = "0.10"
PRACTITIONER_DEVICE_COLLECTION_SHARE: str = "0"
CCC_DEVICE_COLLECTION_SHARE: str = "0.05"
INCLUDE_DEVICE_SERVICE_SCENARIO: bool = True
DEVICE_SERVICE_ELIGIBILITY: str = "0"
QUALIFYING_MANAGEMENT_TIME_SHARE: str = "0.95"
MANAGEMENT_SERVICE_ELIGIBILITY: str = "1"
QUALIFYING_LIVE_INTERACTION_ELIGIBILITY: str = "0.95"
COLLECTION_REALIZATION: str = "1"
RANDOM_SEED: str = "2026"
SIMULATION_TRIALS: str = "500"


PCA_SCENARIO_COMPARISON_SETTINGS = PcaScenarioComparisonSettings(
    session_count_modes=(3, 4, 5),
    # Include the current PCA default mode so a matching submitted request can
    # be reproduced exactly in the scenario sweep.
    session_duration_modes=(
        Decimal("10"), Decimal("12"), Decimal("20"), Decimal("30")
    ),
    default_session_duration_modes=(
        Decimal("10"), Decimal("20"), Decimal("30")
    ),
    device_mode_candidates=("off", "on", "both"),
    default_device_modes=("on",),
    # management_allocations_pct=((50, 25), (60, 25), (70, 20)),  # (Practitioner, CCC)
    # Shares are percentages of total device-service collections.
    management_allocations_pct=((50, 5), (50, 10), (50, 15)),  # (Practitioner, CCC)
    device_allocations_pct=(
        (0, 0), (0, 5), (0, 10), (0, 15), (0, 20),
        (50, 0), (50, 5), (50, 10), (50, 15), (50, 20),
    ),  # (Practitioner, CCC)
    # Retain the previously selected practitioner-50% candidates by default.
    # New zero-practitioner choices remain available for explicit selection.
    default_device_allocations_pct=((0, 0), (0, 5), (0, 10), (0, 15), (0, 20)),
    device_day_band_weights=(Decimal("0.07"), Decimal("0.43"), Decimal("0.50")),
    device_service_eligibility=Decimal("1"),
    trials_per_scenario=500,
    maximum_scenarios=120,
    fixed_fee_candidates=(Decimal("20"), Decimal("25"), Decimal("30")),
    maximum_payment_arrangements=500,
    payment_benchmark_fee=Decimal("25"),
)


@dataclass(frozen=True)
class AppConfig:
    channel_year: int = 2026
    channel_patient_count: int = CHANNEL_PATIENT_COUNT
    channel_provisional_cohort_shares: tuple[Decimal, Decimal, Decimal] = CHANNEL_PROVISIONAL_COHORT_SHARES
    channel_current_sales_pct_ccm: Decimal = CHANNEL_CURRENT_SALES_PCT_CCM
    channel_current_sales_pct_rpm: Decimal = CHANNEL_CURRENT_SALES_PCT_RPM
    channel_cpt_prices: Mapping[str, Decimal] = CHANNEL_CPT_PRICES_2026
    channel_minute_bands: tuple[tuple[int, int], ...] = CHANNEL_MINUTE_BANDS
    channel_ccm_minute_weights: tuple[Decimal, ...] = CHANNEL_CCM_MINUTE_WEIGHTS
    channel_rpm_minute_weights: tuple[Decimal, ...] = CHANNEL_RPM_MINUTE_WEIGHTS
    channel_active_month_counts: tuple[int, ...] = CHANNEL_ACTIVE_MONTH_COUNTS
    channel_active_month_weights: tuple[Decimal, ...] = CHANNEL_ACTIVE_MONTH_WEIGHTS
    channel_rpm_interaction_probability: Decimal = CHANNEL_RPM_INTERACTION_PROBABILITY
    channel_collection_rate: Decimal = CHANNEL_COLLECTION_RATE
    channel_ccm_staff_cost_per_hour: Decimal = CHANNEL_CCM_STAFF_COST_PER_HOUR
    channel_rpm_staff_cost_per_hour: Decimal = CHANNEL_RPM_STAFF_COST_PER_HOUR
    pca_scenario_comparison: PcaScenarioComparisonSettings = (
        PCA_SCENARIO_COMPARISON_SETTINGS
    )


def load_app_config() -> AppConfig:
    return AppConfig()


"""

@dataclass(frozen=True)
class RtmPlatformProviderAssumptions:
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
    alerta_home_assumptions: RtmPlatformProviderAssumptions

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
            RtmPlatformProviderAssumptions(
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

        output_file_name=f"rtm_billing_model_results-{OUTPUT_FILE_SUFFIX}.md",
        version=OUTPUT_FILE_SUFFIX,

    )
"""
