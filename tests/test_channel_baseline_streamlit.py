# tests/test_channel_baseline_streamlit.py
from pathlib import Path

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]


def _by_key(elements, key):
    return next(element for element in elements if element.key == key)


def test_live_remainders_explicit_calculation_and_stale_result_handling():
    app = AppTest.from_file(str(ROOT / "tests" / "streamlit_usability_app.py")).run()
    assert len(app.exception) == 0
    assert len(app.form) == 0
    assert app.session_state["test_model_call_count"] == 0
    assert _by_key(app.text_input, "cb_v2_ccm_v2_final_band_display").value == "20.00%"

    _by_key(app.number_input, "cb_v2_ccm_v2_band_0").set_value(15.0).run()
    assert _by_key(app.text_input, "cb_v2_ccm_v2_final_band_display").value == "10.00%"
    assert app.session_state["test_model_call_count"] == 0

    _by_key(app.number_input, "cb_v2_ccm_only_percent").set_value(60.0).run()
    assert _by_key(app.text_input, "cb_v2_both_percent_display").value == "27.50%"
    assert app.session_state["test_model_call_count"] == 0

    _by_key(app.number_input, "cb_v2_rpm_only_percent").set_value(10.0).run()
    assert _by_key(app.text_input, "cb_v2_both_percent_display").value == "30.00%"
    assert app.session_state["test_model_call_count"] == 0

    _by_key(app.button, "cb_v2_calculate").click().run()
    assert app.session_state["test_model_call_count"] == 1
    assert app.session_state["test_ccc_vm"] is not None
    assert len(app.dataframe) == 4

    _by_key(app.number_input, "cb_v2_ccm_only_percent").set_value(65.0).run()
    assert _by_key(app.text_input, "cb_v2_both_percent_display").value == "25.00%"
    assert app.session_state["test_model_call_count"] == 1
    assert app.session_state["test_ccc_vm"] is not None
    assert any("Draft inputs have changed" in item.value for item in app.warning)

    _by_key(app.number_input, "cb_v2_rpm_only_percent").set_value(40.0).run()
    assert _by_key(app.text_input, "cb_v2_both_percent_display").value == "Fix cohort percentages"
    assert _by_key(app.button, "cb_v2_calculate").disabled
    assert app.session_state["test_model_call_count"] == 1
    assert any("total cannot exceed 100%" in item.value for item in app.error)
    assert any("do not represent the current draft" in item.value for item in app.warning)
    assert len(app.dataframe) == 4

