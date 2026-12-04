# src/interface_adapters/view_models/partnership_model_view_models.py

from dataclasses import dataclass

from src.application.use_cases.partnership.partnership_model_dtos import (
    PartnershipModelResponse
)


@dataclass(frozen=True)
class PartnershipModelViewModel:
    response: PartnershipModelResponse
