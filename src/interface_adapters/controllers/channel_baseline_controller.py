# src/interface_adapters/controllers/channel_baseline_controller.py
from src.application.use_cases.sales_channel import (
    CalculateChannelBaseCcmRpmUseCase, ChannelBaselineRequest,
)
from src.interface_adapters.presenters.channel_baseline_presenter import (
    ChannelBaselinePresenter, )


class ChannelBaselineController:
    def __init__(self, use_case: CalculateChannelBaseCcmRpmUseCase, presenter: ChannelBaselinePresenter):
        self._use_case = use_case
        self._presenter = presenter

    def calculate(self, request: ChannelBaselineRequest) -> None:
        response = self._use_case.execute(request)
        self._presenter.present(response)
