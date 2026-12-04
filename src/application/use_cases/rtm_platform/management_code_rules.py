# src/application/use_cases/rtm_platform/management_code_rules.py

from decimal import Decimal


def management_units_for_minutes(minutes: int) -> dict[str, Decimal]:
    """Return the repository's modeled RTM management units for whole minutes."""
    if minutes < 0:
        raise ValueError("Management minutes must be nonnegative")
    if 10 <= minutes <= 19:
        return {"98979": Decimal(1)}
    if minutes >= 20:
        return {
            "98980": Decimal(1),
            "98981": Decimal(min(3, (minutes - 20) // 20)),
        }
    return {}
