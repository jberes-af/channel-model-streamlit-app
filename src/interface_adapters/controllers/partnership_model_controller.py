# src/interface_adapters/controllers/partnership_model_controller.py
from src.application.use_cases.partnership.partnership_model_dtos import PartnershipModelRequest
from src.interface_adapters.presenters.partnership_model_presenter import PartnershipModelPresenter


class PartnershipModelController:
    def __init__(self, use_case, presenter: PartnershipModelPresenter):
        self._use_case = use_case
        self._presenter = presenter

    def calculate(self, request: PartnershipModelRequest) -> None:
        response = self._use_case.execute(request)
        self._presenter.present(response)
