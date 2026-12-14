# tests/test_pca_scenario_dashboard.py

from decimal import Decimal as D
from unittest.mock import patch

from src.application.use_cases.pca.pca_analysis_dtos import (
    PcaAnalysisRequest,
    SimulationMetricSummary,
)
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioAllocation,
    PcaScenarioComparisonRequest,
    PcaScenarioComparisonResponse,
    PcaScenarioResult,
)
from src.infrastructure.visualization.plotly.pca_scenario_funding_range_renderer import (
    render_pca_scenario_funding_ranges,
)
from src.infrastructure.visualization.plotly.pca_scenario_scatter_renderer import (
    render_pca_scenario_scatter,
)
from src.gui.streamlit.screens.pca_comparison import results_dashboard_pca_comparison as dashboard_gui
from src.interface_adapters.presenters.pca_scenario_dashboard_presenter import (
    PcaScenarioDashboardPresenter,
)
from src.interface_adapters.view_models.pca_scenario_comparison_view_model import (
    PcaScenarioComparisonViewModel,
)
from src.interface_adapters.view_models.pca_scenario_dashboard_view_model import (
    PcaScenarioDashboardRow,
    PcaScenarioDashboardViewModel,
    PcaScenarioFundingRangeChartViewModel,
    PcaScenarioFundingRangePoint,
)


def test_72_scenario_acceptance_summary_and_fee_reference_chart():
    results = tuple(
        _scenario(
            count=index + 1,
            median=D("33.58") if index == 0 else D("20") + D(index) / 100,
            p10=D("32.89") if index == 0 else D("19"),
            p90=D("34.28") if index == 0 else D("21"),
            alerta_mean=D("33.58") if index == 0 else D("10"),
        )
        for index in range(72)
    )
    request = _comparison_request(fee=D("50"))
    response = PcaScenarioComparisonResponse(
        random_seed=42,
        trials_per_scenario=500,
        fee_per_patient_month=D("50"),
        fee_denominator_description="admitted patients",
        scenario_count=len(results),
        scenarios=results,
    )
    dashboard = PcaScenarioDashboardPresenter().present(
        PcaScenarioComparisonViewModel(response), request
    )

    assert dashboard.evaluable_scenario_count == 72
    assert dashboard.excluded_scenario_count == 0
    assert dashboard.scenarios_meeting_fee_count == 0
    leader = dashboard.rows[0].result
    assert leader.ccc_funding_per_patient_summary.median == D("33.58")
    assert D("50") - leader.ccc_funding_per_patient_summary.median == D("16.42")
    assert leader.alerta_receipts_per_patient_mean == D("33.58")
    assert leader.ccc_funding_per_patient_summary.p10 == D("32.89")
    assert leader.ccc_funding_per_patient_summary.p90 == D("34.28")

    scatter = render_pca_scenario_scatter(dashboard, dashboard.rows[0].scenario_id)
    assert sum(len(trace.x) for trace in scatter.data if trace.mode == "markers") == 73
    assert scatter.layout.xaxis.range[1] > 50
    assert "total component collections" in scatter.data[0].hovertemplate
    assert any(shape.x0 == 50 for shape in scatter.layout.shapes)


def test_nonstandard_fee_and_no_evaluable_scenarios_remain_distinct_from_zero():
    request = _comparison_request(fee=D("45"))
    empty_result = _scenario(count=1, median=None, p10=None, p90=None, alerta_mean=None)
    response = PcaScenarioComparisonResponse(
        random_seed=42,
        trials_per_scenario=500,
        fee_per_patient_month=D("99"),
        fee_denominator_description="admitted patients",
        scenario_count=1,
        scenarios=(empty_result,),
    )
    dashboard = PcaScenarioDashboardPresenter().present(
        PcaScenarioComparisonViewModel(response), request
    )
    assert dashboard.fee_per_patient_month == D("45")
    assert dashboard.evaluable_scenario_count == 0
    assert dashboard.excluded_scenario_count == 1
    assert dashboard.highest_median_scenario_id is None
    assert dashboard.rows[0].result.ccc_funding_per_patient_summary is None


def test_shortlist_chart_uses_range_values_and_exact_reference_difference():
    figure = render_pca_scenario_funding_ranges(
        PcaScenarioFundingRangeChartViewModel(
            fee_per_patient_month=D("45"),
            points=(PcaScenarioFundingRangePoint(
                scenario_id="case-a",
                label="3 sess × 20 min · Off · M 50%/25%",
                detail_label="3 sessions, 20 minutes, device off",
                p10=D("32.89"),
                median=D("33.58"),
                p90=D("34.28"),
                difference_from_reference=D("-1.125"),
            ),),
        )
    )
    assert figure.data[0].x == (32.89, 34.28)
    assert figure.data[1].x == (33.58,)
    assert figure.data[1].customdata[0][3] == -1.125
    assert figure.layout.xaxis.range[1] >= 45
    assert "Simulation P10–P90" in figure.data[0].name
    assert "Median difference from reference" in figure.data[1].hovertemplate


def test_shortlist_omits_missing_device_off_match_and_deduplicates_roles():
    leader = _scenario(
        count=3, median=D("33"), p10=D("32"), p90=D("34"), alerta_mean=D("20")
    )
    other = _scenario(
        count=4, median=D("30"), p10=D("29"), p90=D("31"), alerta_mean=D("22")
    )
    dashboard = PcaScenarioDashboardViewModel(
        fee_per_patient_month=D("50"),
        rows=(
            PcaScenarioDashboardRow("leader", "Leader", leader),
            PcaScenarioDashboardRow("other", "Other", other),
        ),
        evaluable_scenario_count=2,
        excluded_scenario_count=0,
        scenarios_meeting_fee_count=0,
        highest_median_scenario_id="leader",
    )
    with patch.object(
        dashboard_gui.st,
        "session_state",
        {dashboard_gui.SHORTLIST_KEY: ["leader", "other"]},
    ):
        rows = dashboard_gui._shortlist_rows(dashboard, "leader")
    assert [row.scenario_id for row in rows] == ["leader", "other"]


def _comparison_request(*, fee: D) -> PcaScenarioComparisonRequest:
    base = PcaAnalysisRequest(
        weekly_paid_hours=D("40"),
        weeks_per_month=D("4"),
        productive_time_fraction=D(".9"),
        coordination_time_fraction=D(".1"),
        minimum_sessions_per_patient_month=1,
        mode_sessions_per_patient_month=3,
        maximum_sessions_per_patient_month=5,
        minimum_minutes_per_session=D("1"),
        mode_minutes_per_session=D("20"),
        maximum_minutes_per_session=D("30"),
        random_seed=42,
        simulation_trials=500,
        bundled_fee_per_patient_month=fee,
        pca_hourly_wage=D("30"),
        practitioner_collection_share=D(".5"),
        ccc_collection_share=D(".25"),
        qualifying_management_time_share=D(".5"),
        management_service_eligibility=D(1),
        qualifying_live_interaction_eligibility=D(1),
        collection_realization=D(1),
        management_code_prices={},
        include_device_service_scenario=False,
        device_day_band_weights=(D(0), D(0), D(0)),
        device_service_eligibility=D(0),
        practitioner_device_collection_share=D(0),
        ccc_device_collection_share=D(0),
        device_code_prices={},
    )
    allocation = PcaScenarioAllocation(D(".5"), D(".25"))
    return PcaScenarioComparisonRequest(
        base_request=base,
        session_count_modes=(3,),
        session_duration_modes=(D("20"),),
        device_mode_candidates=("off",),
        management_allocations=(allocation,),
        device_allocations=(),
        device_day_band_weights=(D(0), D(0), D(0)),
        device_service_eligibility=D(0),
        trials_per_scenario=500,
        maximum_scenarios=72,
        fixed_fee_candidates=(D("20"), D("25"), D("30")),
        maximum_payment_arrangements=500,
        payment_benchmark_fee=D("50"),
    )


def _scenario(
    *,
    count: int,
    median: D | None,
    p10: D | None,
    p90: D | None,
    alerta_mean: D | None,
) -> PcaScenarioResult:
    allocation = PcaScenarioAllocation(D(".5"), D(".25"))
    summary = (
        SimulationMetricSummary(
            mean=median,
            median=median,
            p10=p10,
            p90=p90,
            minimum=p10,
            maximum=p90,
            sample_count=500,
        )
        if median is not None else None
    )
    return PcaScenarioResult(
        session_count_mode=count,
        session_duration_mode=D("20"),
        device_monitoring="Off",
        management_allocation=allocation,
        device_allocation=None,
        valid_trial_count=500,
        incomplete_trial_count=0,
        zero_patient_trial_count=0 if median is not None else 500,
        evaluable_trial_count=500 if median is not None else 0,
        fee_covered_trial_count=0,
        fee_coverage_fraction=D(0) if median is not None else None,
        mean_patients_served=D("128") if median is not None else D(0),
        ccc_funding_per_patient_summary=summary,
        funding_surplus_per_patient_summary=summary,
        ccc_management_receipts_per_patient_mean=median,
        ccc_device_receipts_per_patient_mean=D(0) if median is not None else None,
        mean_funding_surplus_per_patient=median,
        management_collections_per_patient_mean=median,
        device_collections_per_patient_mean=D(0) if median is not None else None,
        combined_collections_per_patient_mean=median,
        combined_collections_mean=median,
        alerta_receipts_per_patient_mean=alerta_mean,
    )
