# src/main/compose_pca_device_service.py

from src.application.use_cases.pca.model_pca_device_service_scenario import (
    ModelPcaDeviceServiceScenario,
)
from src.interface_adapters.controllers.pca_device_service_controller import (
    PcaDeviceServiceController,
)


def build_pca_device_service_controller() -> PcaDeviceServiceController:
    return PcaDeviceServiceController(ModelPcaDeviceServiceScenario())
