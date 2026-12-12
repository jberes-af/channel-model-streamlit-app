# src/interface_adapters/presenters/pca_collection_splits_presenter.py

from src.application.use_cases.pca.pca_collection_splits_dtos import (
    PcaCollectionSplitsResponse,
)
from src.interface_adapters.view_models.pca_collection_splits_view_model import (
    PcaCollectionSplitsDistributionRow,
    PcaCollectionSplitsTableRow,
    PcaCollectionSplitsViewModel,
)


class PcaCollectionSplitsPresenter:
    def present(
        self, response: PcaCollectionSplitsResponse
    ) -> PcaCollectionSplitsViewModel:
        table_rows = tuple(
            PcaCollectionSplitsTableRow(
                label=label,
                metric_key=key,
                mean_per_patient_month=(
                    summary.mean if (summary := response.per_patient_summaries.get(key))
                    else None
                ),
            )
            for label, key in (
                ("Total management collections", "management_collections"),
                ("Total device collections", "device_collections"),
                ("Combined collections", "combined_collections"),
                ("Practitioner receipts", "practitioner_receipts"),
                ("Post-practitioner pool", "post_practitioner_pool"),
                (
                    "CCC management percentage receipts",
                    "ccc_management_percentage_receipts",
                ),
                (
                    "CCC device percentage receipts",
                    "ccc_device_percentage_receipts",
                ),
                ("CCC fixed-fee payment", "fixed_ccc_fee"),
                ("CCC variable receipts", "ccc_variable_receipts"),
                ("CCC total payment", "ccc_total_payment"),
                (
                    "Available to Alerta before its costs",
                    "alerta_available_collections",
                ),
            )
        )
        distribution_rows = tuple(
            PcaCollectionSplitsDistributionRow(
                label=label,
                summary=response.per_patient_summaries.get(key),
            )
            for label, key in (
                ("CCC total payment per patient-month", "ccc_total_payment"),
                (
                    "Available to Alerta per patient-month",
                    "alerta_available_collections",
                ),
            )
        )
        return PcaCollectionSplitsViewModel(
            response=response,
            table_rows=table_rows,
            distribution_rows=distribution_rows,
        )
