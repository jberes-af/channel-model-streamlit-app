# src/application/calculate_revenues_use_case.py

from collections.abc import Mapping
from decimal import Decimal
from collections import Counter, defaultdict

from src.domain.entities import (
    RtmPatientMonthProfile,
    RtmCptCodeRevenue,
    RtmAnnualRevenuePerPatient,
)


def calculate_patient_annual_revenues(
        profiles: tuple[RtmPatientMonthProfile, ...],
        cpt_price_mapping: Mapping[str, Decimal],
) -> tuple[RtmAnnualRevenuePerPatient, ...]:
    units_by_patient: dict[str, Counter[str]] = defaultdict(Counter)
    minutes_by_patient: dict[str, int] = defaultdict(int)

    for profile in profiles:
        units_by_patient[profile.patient_id].update(profile.cpt_codes)
        minutes_by_patient[profile.patient_id] += profile.cumulative_minutes

    results = []

    for patient_id, code_units in sorted(units_by_patient.items()):
        revenue_by_code = tuple(
            RtmCptCodeRevenue(
                cpt_code=code,
                units=units,
                unit_revenue=cpt_price_mapping[code],
                total_revenue=cpt_price_mapping[code] * units,
            )
            for code, units in sorted(code_units.items())
        )

        total_amount = sum(
            (item.total_revenue for item in revenue_by_code),
            Decimal("0.00"),
        )

        results.append(
            RtmAnnualRevenuePerPatient(
                patient_id=patient_id,
                total_minutes=minutes_by_patient[patient_id],
                total_revenue=total_amount,
                revenue_by_code=revenue_by_code,
            )
        )

    return tuple(results)
