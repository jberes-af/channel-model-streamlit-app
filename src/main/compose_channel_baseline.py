# src/main/compose_channel_baseline.py

from dataclasses import dataclass

from src.application.use_cases.sales_channel import CalculateChannelBaseCcmRpmUseCase
from src.interface_adapters.controllers.channel_baseline_controller import ChannelBaselineController
from src.interface_adapters.presenters.channel_baseline_presenter import ChannelBaselinePresenter
from src.interface_adapters.ports.view_model_sink import ViewModelSink
from src.interface_adapters.presenters.channel_baseline_presenter import (
    ChannelBaselineViewModel,
)


@dataclass(frozen=True)
class ChannelBaselineDependencies:
    controller: ChannelBaselineController


def build_channel_baseline_dependencies(
        output: ViewModelSink[ChannelBaselineViewModel],
) -> ChannelBaselineDependencies:
    presenter = ChannelBaselinePresenter(output)

    return ChannelBaselineDependencies(
        ChannelBaselineController(
            CalculateChannelBaseCcmRpmUseCase(), presenter)
    )
