# src/interface_adapters/controllers/channel_baseline_controller.py
from src.application.sales_channel.calculate_channel_base_ccm_rpm_use_case import (
    CalculateChannelBaseCcmRpmUseCase, ChannelBaselineRequest,
)
from src.interface_adapters.presenters.channel_baseline_presenter import (
    ChannelBaselinePresenter, ChannelBaselineViewModel,
)


class ChannelBaselineController:
    def __init__(self, use_case: CalculateChannelBaseCcmRpmUseCase, presenter: ChannelBaselinePresenter):
        self._use_case = use_case
        self._presenter = presenter

    def calculate(self, request: ChannelBaselineRequest) -> None:
        response = self._use_case.execute(request)
        self._presenter.present(response)
