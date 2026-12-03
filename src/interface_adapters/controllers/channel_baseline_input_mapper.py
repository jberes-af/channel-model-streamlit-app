# src/interface_adapters/controllers/channel_baseline_input_mapper.py
"""Pure Streamlit-boundary percentage conversion and population allocation."""

from decimal import Decimal, ROUND_FLOOR


def _validate_percent(value: Decimal, label: str) -> None:
    if not value.is_finite() or value < 0 or value > 100:
        raise ValueError(f"{label} must be a finite percentage from 0 to 100")


def percentage_remainder(editable_percentages: tuple[Decimal, ...], *, label: str) -> Decimal:
    """Return a safe remainder in percentage points; never clamps or normalizes."""
    for value in editable_percentages:
        _validate_percent(value, label)
    used = sum(editable_percentages, Decimal("0"))
    if used > Decimal("100"):
        raise ValueError(f"{label} total cannot exceed 100%; reduce one or more inputs")
    return Decimal("100") - used


def percentage_to_fraction(value: Decimal, *, label: str) -> Decimal:
    _validate_percent(value, label)
    return value / Decimal("100")


def allocate_customer_counts(
    total_customers: int,
    ccm_only_percent: Decimal,
    rpm_only_percent: Decimal,
    both_percent: Decimal,
) -> tuple[int, int, int]:
    """Largest-remainder allocation; ties follow CCM-only, RPM-only, Both."""
    if not isinstance(total_customers, int) or total_customers < 0:
        raise ValueError("Unique customer count must be a non-negative integer")
    percentages = (ccm_only_percent, rpm_only_percent, both_percent)
    for value in percentages:
        _validate_percent(value, "Cohort percentage")
    if sum(percentages, Decimal("0")) != Decimal("100"):
        raise ValueError("CCM-only, RPM-only, and Both percentages must sum to 100%")

    exact = tuple(Decimal(total_customers) * percentage / Decimal("100") for percentage in percentages)
    floors = [int(value.to_integral_value(rounding=ROUND_FLOOR)) for value in exact]
    remainder = total_customers - sum(floors)
    order = sorted(range(3), key=lambda index: (-(exact[index] - floors[index]), index))
    for index in order[:remainder]:
        floors[index] += 1
    return floors[0], floors[1], floors[2]


def minute_weight_fractions(editable_percentages: tuple[Decimal, ...]) -> tuple[Decimal, ...]:
    """Convert N-1 UI percentages to a complete fraction vector once.

    An empty editable vector represents one required band whose calculated
    weight is 100%; the renderer separately rejects a missing band set.
    """
    final = percentage_remainder(editable_percentages, label="Minute-band weight")
    all_percentages = editable_percentages + (final,)
    return tuple(percentage_to_fraction(value, label="Minute-band weight") for value in all_percentages)
