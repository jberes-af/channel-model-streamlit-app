# tests/test_pca_analysis_streamlit.py

from pathlib import Path
import json
from decimal import Decimal as D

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
    app.slider(key="pca_productivity_pct").set_value(90).run()
    app.slider(key="pca_coordination_pct").set_value(10).run()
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
    first_request = app.session_state["pca_analysis_model_last_successful_request"]
    assert first_result.response.valid_trial_count == 500
    assert first_result.response.summaries["admitted_patients"].mean == 128
    assert first_result.response.summaries["fixed_fee_receipts"].mean == 6400
    chart_keys = {item.key for item in app.get("plotly_chart")}
    assert "pca_patient_sessions_overview_scatter" in chart_keys
    assert "pca_patient_session_duration_stacked_bar" in chart_keys
    assert sum(
        item.key == "pca_patient_session_detail_csv_download"
        for item in app.get("download_button")
    ) == 1

    app.checkbox(key="pca_ccc_minutes_share_locked").check().run()
    assert app.session_state["test_pca_analysis_view_model"] == first_result
    assert app.session_state["pca_analysis_model_last_successful_request"] == first_request
    assert not any("model inputs have changed" in item.value.lower()
                   for item in app.warning)
    app.checkbox(key="pca_ccc_minutes_share_locked").uncheck().run()
    assert app.session_state["pca_analysis_model_last_successful_request"] == first_request

    app.number_input(key="pca_ccc_fee").set_value(55.0).run()
    assert not app.exception
    assert app.session_state["test_pca_analysis_view_model"] == first_result
    assert any("model inputs have changed" in item.value.lower()
               for item in app.warning)

    app.button(key="pca_run_model").click().run()
    assert not app.exception
    second_result = app.session_state["test_pca_analysis_view_model"]
    assert second_result.response.summaries["fixed_fee_receipts"].mean == 7040
    assert not any("model inputs have changed" in item.value.lower()
                   for item in app.warning)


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
    assert any("model inputs have changed" in item.value.lower()
               for item in app.warning)

    app.number_input(key="pca_random_seed").set_value(7).run()
    assert any("model inputs have changed" in item.value.lower()
               for item in app.warning)
    app.number_input(key="pca_simulation_trials").set_value(10).run()
    assert any("model inputs have changed" in item.value.lower()
               for item in app.warning)


def test_device_inputs_mark_result_stale_and_exclusion_leaves_workload_unchanged():
    app = AppTest.from_file(str(ROOT / "tests" / "streamlit_pca_analysis_app.py")).run()
    app.checkbox(key="pca_include_device_service_scenario").check().run()
    app.button(key="pca_run_model").click().run()
    first_result = app.session_state["test_pca_analysis_view_model"]
    first_request = app.session_state["pca_analysis_model_last_successful_request"]
    assert first_result.response.device_service.include_device_service_scenario

    app.number_input(key="pca_device_day_2_15_weight_pct").set_value(40).run()
    assert app.session_state["test_pca_analysis_view_model"] == first_result
    assert app.session_state["pca_analysis_model_last_successful_request"] == first_request
    assert any("model inputs have changed" in item.value.lower()
               for item in app.warning)

    app.slider(key="pca_practitioner_device_monitoring_share_pct").set_value(60).run()
    app.slider(key="pca_ccc_device_monitoring_share_pct").set_value(30).run()
    assert app.session_state["test_pca_current_draft_request"].practitioner_device_collection_share == D("0.6")

    app.checkbox(key="pca_include_device_service_scenario").uncheck().run()
    assert app.session_state["test_pca_analysis_view_model"] == first_result
    assert any("model inputs have changed" in item.value.lower()
               for item in app.warning)
    excluded_request = app.session_state["test_pca_current_draft_request"]
    assert excluded_request.device_day_band_weights == (0, 0, 0)
    assert excluded_request.device_service_eligibility == 0
    assert excluded_request.practitioner_device_collection_share == 0
    assert excluded_request.ccc_device_collection_share == 0
    assert app.session_state["pca_saved_practitioner_device_share_pct"] == 60
    assert app.session_state["pca_saved_ccc_device_share_pct"] == 30

    app.button(key="pca_run_model").click().run()
    excluded_result = app.session_state["test_pca_analysis_view_model"]
    response = excluded_result.response
    assert not response.device_service.include_device_service_scenario
    assert response.summaries["admitted_patients"] == first_result.response.summaries["admitted_patients"]
    assert response.selected_trial_patients == first_result.response.selected_trial_patients
    assert response.device_service.summaries["device_expected_collections"].mean == 0
    assert response.device_service.summaries["combined_expected_collections"].mean == (
        response.device_service.summaries["management_expected_collections"].mean
    )

    app.checkbox(key="pca_include_device_service_scenario").check().run()
    assert app.slider(key="pca_practitioner_device_monitoring_share_pct").value == 60
    assert app.slider(key="pca_ccc_device_monitoring_share_pct").value == 30
    assert any("model inputs have changed" in item.value.lower()
               for item in app.warning)


def test_preview_form_carries_triangular_parameters_as_active_request_inputs():
    app = AppTest.from_file(str(ROOT / "tests" / "streamlit_pca_preview_app.py")).run()
    assert not app.exception
    assert {item.key for item in app.get("plotly_chart")} == {
        "pca_interactions_triangle_chart",
        "pca_session_duration_triangle_chart",
        "pca_rtm_minutes_share_donut",
    }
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


def _allocation_app():
    return AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_allocation_app.py")
    ).run()


def _allocation_values(app):
    return (
        app.slider(key="pca_practitioner_minutes_share_pct").value,
        app.slider(key="pca_ccc_minutes_share_pct").value,
        app.session_state["test_pca_allocation_shares"][2] * 100,
    )


def _donut_values(app):
    spec = _chart_spec(app, "pca_rtm_minutes_share_donut")
    return tuple(spec["data"][0]["values"])


def test_allocation_defaults_live_reconciliation_and_percentage_return_contract():
    app = _allocation_app()
    assert not app.exception
    assert _allocation_values(app) == (50, 25, 25)
    assert _donut_values(app) == (50, 25, 25)
    assert tuple(map(str, app.session_state["test_pca_allocation_shares"])) == (
        "0.5", "0.25", "0.25", "0.5", "0.25", "0.25"
    )

    app.slider(key="pca_practitioner_minutes_share_pct").set_value(60).run()
    assert _allocation_values(app) == (60, 25, 15)
    assert _donut_values(app) == (60, 25, 15)

    app.slider(key="pca_practitioner_minutes_share_pct").set_value(90).run()
    assert _allocation_values(app) == (90, 10, 0)
    assert _donut_values(app) == (90, 10, 0)


def test_locked_and_symmetric_reconciliation_and_lock_value_preservation():
    app = _allocation_app()
    app.checkbox(key="pca_ccc_minutes_share_locked").check().run()
    assert app.slider(key="pca_ccc_minutes_share_pct").disabled
    app.slider(key="pca_practitioner_minutes_share_pct").set_value(90).run()
    assert _allocation_values(app) == (75, 25, 0)

    app.checkbox(key="pca_ccc_minutes_share_locked").uncheck().run()
    assert _allocation_values(app) == (75, 25, 0)
    app.checkbox(key="pca_practitioner_minutes_share_locked").check().run()
    app.checkbox(key="pca_ccc_minutes_share_locked").check().run()
    assert app.slider(key="pca_practitioner_minutes_share_pct").disabled
    assert app.slider(key="pca_ccc_minutes_share_pct").disabled
    assert _allocation_values(app) == (75, 25, 0)
    app.checkbox(key="pca_practitioner_minutes_share_locked").uncheck().run()
    assert _allocation_values(app) == (75, 25, 0)

    symmetric = _allocation_app()
    symmetric.checkbox(key="pca_practitioner_minutes_share_locked").check().run()
    symmetric.slider(key="pca_ccc_minutes_share_pct").set_value(90).run()
    assert _allocation_values(symmetric) == (50, 50, 0)


def test_allocation_handles_zero_and_full_share_endpoints():
    app = _allocation_app()
    app.slider(key="pca_practitioner_minutes_share_pct").set_value(0).run()
    app.slider(key="pca_ccc_minutes_share_pct").set_value(0).run()
    assert _allocation_values(app) == (0, 0, 100)
    assert _donut_values(app) == (0, 0, 100)

    app.slider(key="pca_practitioner_minutes_share_pct").set_value(100).run()
    assert _allocation_values(app) == (100, 0, 0)
    assert _donut_values(app) == (100, 0, 0)

    app.slider(key="pca_ccc_minutes_share_pct").set_value(100).run()
    assert _allocation_values(app) == (0, 100, 0)
    assert _donut_values(app) == (0, 100, 0)


def test_invalid_existing_allocation_state_is_recovered_before_widgets(monkeypatch):
    from src.gui.streamlit.screens.pca_model.inputs import subsection_inputs_revenue_shares as shares

    state = {
        shares.PRACTITIONER_MINUTES_SHARE_KEY: 55,
        shares.CCC_MINUTES_SHARE_KEY: 90,
        shares.PRACTITIONER_MINUTES_LOCK_KEY: False,
        shares.CCC_MINUTES_LOCK_KEY: True,
    }
    monkeypatch.setattr(shares.st, "session_state", state)
    shares._initialize_allocation_state(
        shares.PRACTITIONER_MINUTES_SHARE_KEY,
        shares.PRACTITIONER_MINUTES_LOCK_KEY,
        shares.CCC_MINUTES_SHARE_KEY,
        shares.CCC_MINUTES_LOCK_KEY,
    )
    assert (state[shares.PRACTITIONER_MINUTES_SHARE_KEY], state[shares.CCC_MINUTES_SHARE_KEY]) == (
        10, 90
    )

    state[shares.PRACTITIONER_MINUTES_SHARE_KEY] = 70
    state[shares.CCC_MINUTES_SHARE_KEY] = 40
    state[shares.PRACTITIONER_MINUTES_LOCK_KEY] = True
    shares._initialize_allocation_state(
        shares.PRACTITIONER_MINUTES_SHARE_KEY,
        shares.PRACTITIONER_MINUTES_LOCK_KEY,
        shares.CCC_MINUTES_SHARE_KEY,
        shares.CCC_MINUTES_LOCK_KEY,
    )
    assert (state[shares.PRACTITIONER_MINUTES_SHARE_KEY], state[shares.CCC_MINUTES_SHARE_KEY]) == (
        70, 30
    )

