# src/application/generate_patient_rtm_profiles.py

from random import random, choices, sample, randint
from secrets import token_hex

from src.domain.entities import RtmPatientMonthProfile


def _get_active_months(
        active_month_counts: tuple[int, ...],
        active_month_weights: tuple[float, ...],
) -> tuple[int, ...]:
    count = choices(
        active_month_counts,
        weights=active_month_weights,
        k=1,
    )[0]

    return tuple(sorted(sample(range(1, 13), k=count)))


def _generate_id():
    # minimum length: 12 characters
    return token_hex(6).upper()


def _get_device_days(
    bands: tuple[tuple[int, int], ...],
    weights: tuple[float, ...],
) -> int:
    low, high = choices(bands, weights=weights, k=1)[0]
    return randint(low, high)

def _get_management_minutes(
        minute_bands: tuple[tuple[int, int], ...],
        minute_weights: tuple[float, ...],
) -> int:
    low, high = choices(minute_bands,
                        weights=minute_weights,
                        k=1)[0]
    return randint(low, high)


def _determine_codes(
        patient_id: str,
        month: int,
        device_days: int,
        management_minutes: int,
        has_interaction: bool,
) -> RtmPatientMonthProfile:
    codes: list[str] = []

    if 2 <= device_days <= 15:
        codes.append("98985")
    elif 16 <= device_days <= 30:
        codes.append("98977")

    if has_interaction:
        if 10 <= management_minutes < 20:
            codes.append("98979")
        elif management_minutes >= 20:
            codes.append("98980")
            additional_units = (management_minutes - 20) // 20
            codes.extend(["98981"] * additional_units)

    return RtmPatientMonthProfile(
        patient_id=patient_id,
        month=month,
        device_days=device_days,
        cumulative_minutes=management_minutes,
        has_interaction=has_interaction,
        cpt_codes=tuple(codes),
    )


def get_profiles(
        patient_count: int,
        *,
        interaction_probability: float,
        minute_bands: tuple[tuple[int, int], ...],
        minute_weights: tuple[float, ...],
        active_month_counts: tuple[int, ...],
        active_month_weights: tuple[float, ...],
        device_day_bands: tuple[tuple[int, int], ...],
        device_day_weights: tuple[float, ...],
) -> tuple[RtmPatientMonthProfile, ...]:
    if patient_count < 0:
        raise ValueError("patient_count must be non-negative")

    if not 0 <= interaction_probability <= 1:
        raise ValueError("interaction_probability must be between 0 and 1")

    profiles: list[RtmPatientMonthProfile] = []

    for _ in range(patient_count):
        patient_id = _generate_id()

        management_months = set(
            _get_active_months(
                active_month_counts=active_month_counts,
                active_month_weights=active_month_weights,
            )
        )

        for month in range(1, 13):
            has_management_activity = month in management_months

            management_minutes = (
                _get_management_minutes(
                    minute_bands=minute_bands,
                    minute_weights=minute_weights,
                )
                if has_management_activity
                else 0
            )

            has_interaction = (
                    has_management_activity
                    and random() < interaction_probability
            )

            profiles.append(
                _determine_codes(
                    patient_id=patient_id,
                    month=month,
                    device_days=_get_device_days(
                        bands=device_day_bands,
                        weights=device_day_weights,
                    ),
                    management_minutes=management_minutes,
                    has_interaction=has_interaction,
                )
            )

    return tuple(profiles)
