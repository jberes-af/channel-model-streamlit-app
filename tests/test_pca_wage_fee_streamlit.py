# tests/test_pca_wage_fee_streamlit.py

from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_run_model_presents_comparison_once_and_draft_changes_keep_last_result():
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_wage_fee_app.py")
    ).run()
    assert not app.exception
    assert app.session_state.get("test_pca_simulation_call_count", 0) == 0

    app.button(key="pca_run_model").click().run()
    assert not app.exception
    saved = app.session_state["test_pca_wage_fee_view_model"]
    comparison = saved.wage_fee_comparison.response
    assert comparison.source_simulation_id == 1
    assert comparison.valid_trial_count == saved.response.valid_trial_count
    assert app.session_state["test_pca_simulation_call_count"] == 1
    assert sum(item.key == "pca_ccc_fee" for item in app.number_input) == 1
    assert all(button.label != "Assess Fee" for button in app.button)

    app.number_input(key="pca_hourly_wage").set_value(35.0).run()
    assert not app.exception
    assert app.session_state["test_pca_wage_fee_view_model"] == saved
    assert app.session_state["test_pca_simulation_call_count"] == 1
    assert any("draft assumptions have changed" in warning.value.lower() for warning in app.warning)

    app.number_input(key="pca_ccc_fee").set_value(55.0).run()
    assert not app.exception
    assert app.session_state["test_pca_wage_fee_view_model"] == saved
    assert app.session_state["test_pca_simulation_call_count"] == 1

    app.button(key="pca_run_model").click().run()
    assert not app.exception
    revised = app.session_state["test_pca_wage_fee_view_model"]
    assert revised.wage_fee_comparison.response.source_simulation_id == 2
    assert revised.wage_fee_comparison.response.wage == 35
    assert revised.wage_fee_comparison.response.proposed_fee == 55
    assert app.session_state["test_pca_simulation_call_count"] == 2
