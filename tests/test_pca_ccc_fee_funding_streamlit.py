# tests/test_pca_ccc_fee_funding_streamlit.py

from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.application.use_cases.pca.pca_analysis_use_case import (
    summarize_simulation_values,
)

ROOT = Path(__file__).resolve().parents[1]


def test_fee_funding_expander_uses_last_successful_response_without_rerunning_model():
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_analysis_app.py")
    ).run()
    app.button(key="pca_run_model").click().run()
    assert not app.exception
    successful_view_model = app.session_state["test_pca_analysis_view_model"]
    successful_request = app.session_state[
        "pca_analysis_model_last_successful_request"
    ]
    analysis = successful_view_model.ccc_fee_funding.analysis
    assert analysis.positive_patient_trial_count == 500
    source_trials = successful_view_model.response.ccc_fee_funding_trials
    expected_per_patient = [
        (trial.expected_management_collections - trial.practitioner_receipts)
        / trial.patient_count
        for trial in source_trials
        if trial.patient_count > 0
    ]
    assert analysis.available_pool_per_patient_summary == (
        summarize_simulation_values(expected_per_patient)
    )
    chart_keys = {chart.key for chart in app.get("plotly_chart")}
    assert "pca_ccc_fee_funding_analysis_chart" in chart_keys

    # AppTest exposes the expander subtree but does not emulate its browser toggle.
    app.run()
    assert not app.exception
    assert app.session_state["test_pca_analysis_view_model"] == successful_view_model
    assert app.session_state["pca_analysis_model_last_successful_request"] == (
        successful_request
    )

    app.number_input(key="pca_ccc_fee").set_value(55.0).run()
    assert app.session_state["test_pca_analysis_view_model"] == successful_view_model
    assert app.session_state["pca_analysis_model_last_successful_request"] == (
        successful_request
    )
    assert any("model inputs have changed" in item.value.lower() for item in app.warning)
