# src/interface_adapters/presenters/partnership_model_presenter.py
from dataclasses import dataclass
from src.application.use_cases.partnership.partnership_model_dtos import PartnershipModelResponse

from src.interface_adapters.ports.view_model_sink import ViewModelSink


@dataclass(frozen=True)
class PartnershipModelViewModel:
    response: PartnershipModelResponse


class PartnershipModelPresenter:
    def __init__(
            self,
            output: ViewModelSink[PartnershipModelViewModel],
    ) -> None:
        self._output = output

    def present(
            self,
            response: PartnershipModelResponse,
    ) -> None:
        self._output.set(
            PartnershipModelViewModel(
                response=response
            )
        )
