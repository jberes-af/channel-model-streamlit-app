# tests/test_pca_service_fee_streamlit.py

from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_assessment_does_not_rerun_pca_and_marks_changes_stale():
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_analysis_app.py")
    ).run()
    app.button(key="pca_run_model").click().run()
    assert not app.exception
    source_view_model = app.session_state["test_pca_analysis_view_model"]
    source_run_id = app.session_state["pca_analysis_model_successful_run_id"]

    app.button(key="pca_service_fee_assess_button").click().run()
    assert not app.exception
    assert app.session_state["test_pca_analysis_view_model"] == source_view_model
    assert app.session_state["pca_analysis_model_successful_run_id"] == source_run_id
    assert app.session_state["test_pca_service_fee_assessment_view_model"] is not None
    fee_result = app.session_state[
        "test_pca_service_fee_assessment_view_model"
    ].response
    assert fee_result.valid_source_trial_count == source_view_model.response.valid_trial_count
    assert fee_result.metric_summaries["wage_only_cost_per_patient"].sample_count == (
        source_view_model.response.valid_trial_count
    )

    for key in (
        "pca_service_fee_burden_enabled",
        "pca_service_fee_variable_enabled",
        "pca_service_fee_fixed_enabled",
        "pca_service_fee_af_cost_enabled",
        "pca_service_fee_af_contribution_enabled",
    ):
        app.checkbox(key=key).check().run()
    app.button(key="pca_service_fee_assess_button").click().run()
    assert not app.exception
    chart_keys = {chart.key for chart in app.get("plotly_chart")}
    assert "pca_service_fee_cost_histogram" in chart_keys
    assert "pca_service_fee_comparison_chart" in chart_keys
    assert app.session_state["pca_analysis_model_successful_run_id"] == source_run_id

    app.number_input(key="pca_service_fee_hourly_wage").set_value(31.0).run()
    assert not app.exception
    assert app.session_state["test_pca_analysis_view_model"] == source_view_model
    assert app.session_state["pca_analysis_model_successful_run_id"] == source_run_id
    assert any("Fee assessment results are stale" in item.value for item in app.warning)

    app.number_input(key="pca_paid_hours").set_value(41.0).run()
    assert not app.exception
    assert app.session_state["test_pca_analysis_view_model"] == source_view_model
    assert any("Current PCA workload inputs differ" in item.value for item in app.warning)

    app.button(key="pca_run_model").click().run()
    assert not app.exception
    assert app.session_state["pca_analysis_model_successful_run_id"] == source_run_id + 1
    assert app.session_state["test_pca_service_fee_assessment_view_model"] is not None
    assert any("Fee assessment results are stale" in item.value for item in app.warning)
