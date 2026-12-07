# src/interface_adapters/presenters/pca_wage_fee_comparison_presenter.py

from src.application.use_cases.pca.pca_wage_fee_dtos import (
    PcaWageFeeComparisonResponse,
)
from src.interface_adapters.view_models.pca_wage_fee_view_model import (
    PcaWageFeeChartMeasure,
    PcaWageFeeComparisonViewModel,
)


class PcaWageFeeComparisonPresenter:
    def present(
        self, response: PcaWageFeeComparisonResponse
    ) -> PcaWageFeeComparisonViewModel:
        summary = response.summaries
        measures = []
        for key, label in (
            ("wage_cost_per_patient", "PCA Wage"),
            ("proposed_fee_per_patient", "CCC Fee"),
            ("combined_pool_per_patient", "Net Post-practitioner"),
        ):
            values = summary.get(key)
            if values is not None:
                measures.append(PcaWageFeeChartMeasure(
                    label=label,
                    mean=values.mean,
                    p10=values.p10,
                    p90=values.p90,
                ))
        return PcaWageFeeComparisonViewModel(
            response=response,
            chart_measures=tuple(measures),
        )
