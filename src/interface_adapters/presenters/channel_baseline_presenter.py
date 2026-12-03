# src/interface_adapters/presenters/channel_baseline_presenter.py
from dataclasses import dataclass
from decimal import Decimal

from src.application.sales_channel.calculate_channel_base_ccm_rpm_use_case import ChannelBaselineResponse
from src.interface_adapters.ports.view_model_sink import ViewModelSink


@dataclass(frozen=True)
class ChannelBaselineViewModel:
    response: ChannelBaselineResponse
    per_unique_patient_year: Decimal | None
    per_active_service_month: Decimal | None


class ChannelBaselinePresenter:
    """Prepare display denominators; monetary rounding is handled in the use case."""
    def __init__(self, output: ViewModelSink[ChannelBaselineViewModel]) -> None:
        self._output = output

    def present(self, response: ChannelBaselineResponse) -> None:
        total_active = response.ccm_active_patient_months + response.rpm_active_patient_months
        view_model = ChannelBaselineViewModel(
            response=response,
            per_unique_patient_year=(response.total_management_revenue / response.patient_count if response.patient_count else None),
            per_active_service_month=(response.total_management_revenue / total_active if total_active else None),
        )
        self._output.set(view_model)
