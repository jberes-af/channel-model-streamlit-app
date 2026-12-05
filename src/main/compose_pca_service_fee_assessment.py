# src/main/compose_pca_service_fee_assessment.py

from src.application.use_cases.pca.assess_pca_service_fee_use_case import (
    AssessPcaServiceFeeUseCase,
)
from src.interface_adapters.controllers.pca_service_fee_controller import (
    PcaServiceFeeController,
)
from src.interface_adapters.ports.view_model_sink import ViewModelSink
from src.interface_adapters.presenters.pca_service_fee_presenter import (
    PcaServiceFeePresenter,
)
from src.interface_adapters.view_models.pca_service_fee_view_model import (
    PcaServiceFeeViewModel,
)


def build_pca_service_fee_assessment_controller(
    output: ViewModelSink[PcaServiceFeeViewModel],
) -> PcaServiceFeeController:
    return PcaServiceFeeController(
        AssessPcaServiceFeeUseCase(),
        PcaServiceFeePresenter(output),
    )
