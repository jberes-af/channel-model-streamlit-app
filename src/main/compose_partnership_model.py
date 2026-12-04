# src/main/compose_partnership_model.py

from dataclasses import dataclass

from src.interface_adapters.controllers.partnership_model_controller import (
    PartnershipModelController
)
from src.interface_adapters.presenters.partnership_model_presenter import (
    PartnershipModelPresenter
)
from src.interface_adapters.ports.view_model_sink import (
    ViewModelSink
)
from src.interface_adapters.view_models.partnership_model_view_models import (
    PartnershipModelViewModel,
)
from src.main.compose_partnership_application import (
    build_partnership_use_case
)


@dataclass(frozen=True)
class PartnershipModelDependencies:
    controller: PartnershipModelController


def build_partnership_model_dependencies(
        output: ViewModelSink[PartnershipModelViewModel],
) -> PartnershipModelDependencies:
    presenter = PartnershipModelPresenter(output)

    controller = PartnershipModelController(
        build_partnership_use_case(),
        presenter,
    )

    return PartnershipModelDependencies(
        controller=controller,
    )
