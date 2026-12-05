# tests/test_pca_patient_sessions_streamlit.py

from pathlib import Path
import json

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def _chart_spec(app, key):
    chart = next(item for item in app.get("plotly_chart") if item.key == key)
    return json.loads(chart.proto.spec)


def test_patient_session_views_page_detail_without_rerunning_simulation():
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_patient_sessions_app.py")
    ).run()
    assert not app.exception
    assert app.session_state["test_patient_sessions_simulation_count"] == 1
    assert app.selectbox(key="pca_patient_sessions_detail_page").value == 1
    assert any(
        item.key == "pca_patient_session_detail_csv_download"
        for item in app.get("download_button")
    )

    app.selectbox(key="test_patient_sessions_result_size").set_value(25).run()
    assert not app.exception
    page_options = app.selectbox(key="pca_patient_sessions_detail_page").options
    assert len(page_options) == 2
    assert "1" in page_options[0] and "20" in page_options[0]
    assert "21" in page_options[1] and "25" in page_options[1]
    app.selectbox(key="pca_patient_sessions_detail_page").set_value(2).run()
    assert app.session_state["pca_patient_sessions_detail_page"] == 2
    stacked_spec = _chart_spec(
        app, "pca_patient_session_duration_stacked_bar"
    )
    assert len(stacked_spec["data"][0]["y"]) == 5
    assert app.session_state["test_patient_sessions_simulation_count"] == 1

    # A new result with fewer records invalidates page 2 before its widget is built.
    app.selectbox(key="test_patient_sessions_result_size").set_value(5).run()
    assert not app.exception
    page_options = app.selectbox(key="pca_patient_sessions_detail_page").options
    assert len(page_options) == 1
    assert "1" in page_options[0] and "5" in page_options[0]
    assert app.session_state["pca_patient_sessions_detail_page"] == 1
    assert len(_chart_spec(
        app, "pca_patient_session_duration_stacked_bar"
    )["data"][0]["y"]) == 5
    assert app.session_state["test_patient_sessions_simulation_count"] == 1
