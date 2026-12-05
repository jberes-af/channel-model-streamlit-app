# tests/test_pca_analysis_streamlit.py

from pathlib import Path
import json

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def _chart_spec(app, key):
    chart = next(item for item in app.get("plotly_chart") if item.key == key)
    return json.loads(chart.proto.spec)


def test_run_button_simulates_and_economic_edits_mark_last_result_stale():
    app = AppTest.from_file(str(ROOT / "tests" / "streamlit_pca_analysis_app.py")).run()
    assert not app.exception
    assert not app.button(key="pca_run_model").disabled
    assert app.session_state.get("test_pca_analysis_view_model") is None

    # Make the GUI assumptions match the deterministic 3 x 20 minute example.
    app.number_input(key="pca_min_count_interactions").set_value(3).run()
    app.number_input(key="pca_max_count_interactions").set_value(3).run()
    app.number_input(key="pca_min_session_minutes").set_value(20.0).run()
    app.number_input(key="pca_mode_session_minutes").set_value(20.0).run()
    app.number_input(key="pca_max_session_minutes").set_value(20.0).run()
    assert not app.exception
    assert not app.button(key="pca_run_model").disabled

    app.button(key="pca_run_model").click().run()
    assert not app.exception
    first_result = app.session_state["test_pca_analysis_view_model"]
    assert first_result.response.valid_trial_count == 500
    assert first_result.response.summaries["admitted_patients"].mean == 128
    assert first_result.response.summaries["fixed_fee_receipts"].mean == 6400

    app.number_input(key="pca_ccc_fee").set_value(55.0).run()
    assert not app.exception
    assert app.session_state["test_pca_analysis_view_model"] == first_result
    assert any("draft assumptions have changed" in item.value for item in app.warning)

    app.button(key="pca_run_model").click().run()
    assert not app.exception
    second_result = app.session_state["test_pca_analysis_view_model"]
    assert second_result.response.summaries["fixed_fee_receipts"].mean == 7040
    assert not app.warning


def test_invalid_distribution_prevents_execution():
    app = AppTest.from_file(str(ROOT / "tests" / "streamlit_pca_analysis_app.py")).run()
    app.number_input(key="pca_min_count_interactions").set_value(4).run()
    assert not app.exception
    assert app.button(key="pca_run_model").disabled
    assert any("Minimum sessions cannot exceed mode sessions" in item.value for item in app.error)
    assert app.session_state.get("test_pca_analysis_view_model") is None


def test_mode_seed_and_trial_changes_refresh_charts_and_make_page_result_stale():
    app = AppTest.from_file(str(ROOT / "tests" / "streamlit_pca_analysis_app.py")).run()
    app.button(key="pca_run_model").click().run()
    previous_result = app.session_state["test_pca_analysis_view_model"]
    previous_request = app.session_state["pca_analysis_model_last_successful_request"]

    app.number_input(key="pca_max_count_interactions").set_value(8).run()
    count_before = _chart_spec(app, "pca_interactions_triangle_chart")
    app.number_input(key="pca_mode_count_interactions").set_value(5).run()
    count_after = _chart_spec(app, "pca_interactions_triangle_chart")
    assert count_before != count_after
    assert app.session_state["test_pca_analysis_view_model"] == previous_result
    assert app.session_state["pca_analysis_model_last_successful_request"] == previous_request
    assert previous_request.mode_sessions_per_patient_month == 3
    assert app.number_input(key="pca_mode_count_interactions").value == 5
    assert any("draft assumptions have changed" in item.value for item in app.warning)

    app.number_input(key="pca_random_seed").set_value(7).run()
    assert any("draft assumptions have changed" in item.value for item in app.warning)
    app.number_input(key="pca_simulation_trials").set_value(10).run()
    assert any("draft assumptions have changed" in item.value for item in app.warning)


def test_preview_form_carries_triangular_parameters_as_active_request_inputs():
    app = AppTest.from_file(str(ROOT / "tests" / "streamlit_pca_preview_app.py")).run()
    assert not app.exception
    assert len(app.get("plotly_chart")) == 2
    before = app.session_state["test_pca_preview_inputs"]

    app.number_input(key="pca_max_count_interactions").set_value(8).run()
    count_request = app.session_state["test_pca_preview_inputs"]
    count_chart_before = _chart_spec(app, "pca_interactions_triangle_chart")
    app.number_input(key="pca_mode_count_interactions").set_value(5).run()
    count_chart_after = _chart_spec(app, "pca_interactions_triangle_chart")
    assert count_chart_before != count_chart_after
    assert app.session_state["test_pca_preview_inputs"] != before
    assert app.session_state["test_pca_preview_inputs"] != count_request
    assert app.session_state["test_pca_preview_inputs"].session_count_distribution.mode == 5

    app.number_input(key="pca_max_session_minutes").set_value(40.0).run()
    duration_request = app.session_state["test_pca_preview_inputs"]
    duration_chart_before = _chart_spec(app, "pca_session_duration_triangle_chart")
    app.number_input(key="pca_mode_session_minutes").set_value(30.0).run()
    duration_chart_after = _chart_spec(app, "pca_session_duration_triangle_chart")
    assert duration_chart_before != duration_chart_after
    assert app.session_state["test_pca_preview_inputs"] != duration_request
    assert app.session_state["test_pca_preview_inputs"].session_duration_distribution.mode == 30

