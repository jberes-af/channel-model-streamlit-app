# path-file: src/interface_adapters/controllers/startup/load_dataset_controller.py

from typing import TYPE_CHECKING

# --- APPLICATION SERVICES


# --- APPLICATION USE CASES

from src.application.use_cases.startup.load_data_dtos import (
    DatasetDescription,
    LoadDatasetRequest,
    LoadDatasetResult,
)
from src.application.use_cases.startup.load_data_use_case import (
    LoadDatasetUseCase
)

# --- INFRASTRUCTURE


# --- INTERFACE ADAPTERS

from src.interface_adapters.view_models.overview.overview_view_model import (
    OverviewGuiViewModel,
)
from src.interface_adapters.presenters.overview.overview_presenter import (
    OverviewGuiPresenter,
)

if TYPE_CHECKING:
    pass


class LoadDatasetController:
    def __init__(
            self,
            use_case: LoadDatasetUseCase,
            presenter: OverviewGuiPresenter,
    ) -> None:
        self._use_case = use_case
        self._presenter = presenter

    def run_load_dataset_app(
            self,
            patient_id: str,
    ) -> tuple[LoadDatasetResult, OverviewGuiViewModel]:
        load_dataset_request = LoadDatasetRequest(
            patient_id=patient_id,
        )
        use_case_result: LoadDatasetResult = (
            self._run_load_dataset_use_case(
                load_dataset_request=load_dataset_request,
            ))

        dataset_description: DatasetDescription = (
            use_case_result.dataset_description
        )

        # view_model: DatasetViewModel = self._presenter.present(
        # response=dataset_description,
        # )

        view_model: OverviewGuiViewModel = self._presenter.present(
            response=dataset_description,
        )

        return use_case_result, view_model

    def _run_load_dataset_use_case(
            self,
            load_dataset_request: LoadDatasetRequest,
    ) -> LoadDatasetResult:
        return self._use_case.execute(
            request=load_dataset_request,
        )
