# src/main/compose_partnership_application.py

from src.application.use_cases.partnership.calculate_partnership_model_use_case import (
    CalculatePartnershipModelUseCase
)


# Build the partnership application use case without GUI/runtime dependencies.

def build_partnership_use_case() -> CalculatePartnershipModelUseCase:
    return CalculatePartnershipModelUseCase()
