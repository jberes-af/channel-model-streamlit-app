# tests/test_pca_ccc_fee_funding_analysis.py

from decimal import Decimal as D

import pytest

from src.application.use_cases.pca.ccc_fee_funding_analysis import (
    CccFeeFundingAnalysisService,
)
from src.application.use_cases.pca.ccc_fee_funding_dtos import CccFeeFundingTrial
from src.infrastructure.visualization.plotly.ccc_fee_funding_renderer import (
    PlotlyCccFeeFundingRenderer,
)
from src.interface_adapters.view_models.pca_ccc_fee_funding_view_model import (
    CccFeeFundingChartViewModel,
    CccFeeFundingChartPointViewModel,
)


def _trial(
    number: int,
    collections: str,
    practitioner: str,
    patients: int,
) -> CccFeeFundingTrial:
    return CccFeeFundingTrial(
        trial_number=number,
        expected_management_collections=D(collections),
        practitioner_receipts=D(practitioner),
        patient_count=patients,
    )


def test_fee_funding_baseline_and_allocation_endpoints():
    analysis = CccFeeFundingAnalysisService().analyze(
        (_trial(1, "1000", "500", 10),), D(50), 0
    )

    assert analysis.available_pool_per_patient_summary.median == D(50)
    assert analysis.required_allocation_summary.median == D(1)
    assert analysis.fundable_trial_percentage == D(1)
    assert analysis.curve[0].median_receipts_per_patient == D(0)
    assert analysis.curve[-1].median_receipts_per_patient == D(50)
    assert analysis.median_line_intersection_fraction == D(1)


@pytest.mark.parametrize(
    ("fee", "required", "fundable"),
    (("25", D("0.5"), 1), ("60", D("1.2"), 0)),
)
def test_required_allocation_is_trial_level_and_can_exceed_one(
    fee: str,
    required: D,
    fundable: int,
):
    analysis = CccFeeFundingAnalysisService().analyze(
        (_trial(1, "1000", "500", 10),), D(fee), 0
    )
    assert analysis.required_allocation_summary.median == required
    assert analysis.fundable_trial_count == fundable
    assert analysis.fundable_trial_percentage == D(fundable)
    assert analysis.median_line_intersection_fraction == (
        D("0.5") if fee == "25" else None
    )


def test_zero_patient_and_zero_pool_trials_are_handled_with_correct_denominator():
    analysis = CccFeeFundingAnalysisService().analyze(
        (
            _trial(1, "1000", "500", 10),
            _trial(2, "500", "500", 10),
            _trial(3, "0", "0", 0),
        ),
        D(50),
        2,
    )

    assert analysis.positive_patient_trial_count == 2
    assert analysis.zero_patient_trial_count == 1
    assert analysis.required_allocation_summary.unbounded_trial_count == 1
    assert analysis.required_allocation_summary.finite_trial_count == 1
    assert analysis.required_allocation_summary.p10 == D(1)
    assert analysis.required_allocation_summary.median is None
    assert analysis.required_allocation_summary.p90 is None
    assert analysis.fundable_trial_count == 1
    assert analysis.fundable_trial_percentage == D("0.5")
    assert analysis.incomplete_trial_count == 2


def test_zero_fee_has_zero_required_allocation_even_with_zero_pool():
    analysis = CccFeeFundingAnalysisService().analyze(
        (_trial(1, "0", "0", 4),), D(0), 0
    )
    assert analysis.required_allocation_summary.median == D(0)
    assert analysis.required_allocation_summary.unbounded_trial_count == 0
    assert analysis.fundable_trial_percentage == D(1)


def test_no_positive_patient_trials_and_invalid_negative_pool():
    service = CccFeeFundingAnalysisService()
    empty = service.analyze((_trial(1, "0", "0", 0),), D(50), 0)
    assert empty.positive_patient_trial_count == 0
    assert empty.curve == ()
    assert empty.available_pool_per_patient_summary is None
    assert empty.fundable_trial_percentage is None

    all_excluded = service.analyze((), D(50), 3)
    assert all_excluded.valid_trial_count == 0
    assert all_excluded.incomplete_trial_count == 3
    assert all_excluded.positive_patient_trial_count == 0
    assert all_excluded.curve == ()

    with pytest.raises(ValueError, match="cannot exceed management collections"):
        service.analyze((_trial(1, "100", "101", 1),), D(50), 0)


def test_trial_level_required_ratio_summary_differs_from_ratio_of_median():
    trials = tuple(
        _trial(index, str(pool), "0", 1)
        for index, pool in enumerate((1, 2, 100, 200), start=1)
    )
    analysis = CccFeeFundingAnalysisService().analyze(trials, D(10), 0)

    assert analysis.available_pool_per_patient_summary.median == D(51)
    assert analysis.required_allocation_summary.median == D("2.55")
    assert analysis.median_line_intersection_fraction == D(10) / D(51)
    assert analysis.required_allocation_summary.median != (
        D(10) / analysis.available_pool_per_patient_summary.median
    )


def test_chart_fee_line_range_and_unreached_median_annotation():
    chart = CccFeeFundingChartViewModel(
        fee_per_patient_month=D(60),
        points=tuple(
            # Median reaches only $50 at 100%, below this $60 fee.
            CccFeeFundingChartPointViewModel(
                allocation_percent=D(percent),
                p10_receipts_per_patient=D(percent) / 2,
                median_receipts_per_patient=D(percent) / 2,
                p90_receipts_per_patient=D(percent) / 2,
            )
            for percent in range(101)
        ),
        median_line_intersection_percent=None,
    )
    figure = PlotlyCccFeeFundingRenderer().render(chart)
    assert list(figure.layout.xaxis.range) == [0, 100]
    assert figure.layout.yaxis.range[0] == 0
    assert figure.layout.yaxis.range[1] >= 60
    assert any("do not reach the fee" in item.text for item in figure.layout.annotations)
    assert figure.layout.shapes[0].y0 == 60

