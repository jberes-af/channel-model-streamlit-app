# src/main/compose_pca_collection_splits.py

from src.application.use_cases.pca.calculate_pca_collection_splits_use_case import (
    CalculatePcaCollectionSplitsUseCase,
)
from src.interface_adapters.controllers.pca_collection_splits_controller import (
    PcaCollectionSplitsController,
)
from src.interface_adapters.presenters.pca_collection_splits_presenter import (
    PcaCollectionSplitsPresenter,
)


def build_pca_collection_splits_controller() -> PcaCollectionSplitsController:
    return PcaCollectionSplitsController(
        CalculatePcaCollectionSplitsUseCase(),
        PcaCollectionSplitsPresenter(),
    )
