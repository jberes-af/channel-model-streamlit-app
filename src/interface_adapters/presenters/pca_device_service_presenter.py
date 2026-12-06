# src/interface_adapters/presenters/pca_device_service_presenter.py

from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceServiceResponse,
)
from src.interface_adapters.view_models.pca_device_service_view_model import (
    PcaDeviceCodeSummaryViewModel,
    PcaDeviceServiceViewModel,
)


class PcaDeviceServicePresenter:
    def present(
        self, response: PcaDeviceServiceResponse
    ) -> PcaDeviceServiceViewModel:
        rows = tuple(
            PcaDeviceCodeSummaryViewModel(
                code=code,
                expected_units=response.code_unit_summaries.get(code),
                reference_amount=response.code_reference_summaries.get(code),
                expected_collections=response.code_collection_summaries.get(code),
            )
            for code in ("98979", "98980", "98981", "98985", "98977")
        )
        summary = response.summaries.get("combined_post_practitioner_pool_per_patient")
        return PcaDeviceServiceViewModel(
            response=response,
            code_rows=rows,
            combined_pool_per_patient_mean=summary.mean if summary is not None else None,
        )
