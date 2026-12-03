# src/application/use_cases/partnership/calculate_partnership_model_use_case.py
from src.application.use_cases.partnership.calculate_partnership_model_service import calculate_partnership_model
from src.application.use_cases.partnership.partnership_model_dtos import PartnershipModelRequest


class CalculatePartnershipModelUseCase:
    def execute(self, request: PartnershipModelRequest):
        return calculate_partnership_model(request)
