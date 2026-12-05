# src/interface_adapters/presenters/pca_service_fee_presenter.py

from src.application.use_cases.pca.pca_service_fee_dtos import (
    PcaServiceFeeAssessmentResponse,
)
from src.interface_adapters.ports.view_model_sink import ViewModelSink
from src.interface_adapters.view_models.pca_service_fee_view_model import (
    PcaServiceFeeViewModel,
)


class PcaServiceFeePresenter:
    def __init__(self, output: ViewModelSink[PcaServiceFeeViewModel]) -> None:
        self._output = output

    def present(self, response: PcaServiceFeeAssessmentResponse) -> None:
        self._output.set(PcaServiceFeeViewModel(
            response=response,
            cost_supported_fees=tuple(
                item.cost_supported_fee
                for item in response.trial_assessments
                if item.cost_supported_fee is not None
            ),
            alerta_affordable_fees=tuple(
                item.alerta_affordable_fee
                for item in response.trial_assessments
                if item.alerta_affordable_fee is not None
            ),
        ))
