# tests/test_pca_scenario_comparison_streamlit.py

from pathlib import Path
from dataclasses import replace
from decimal import Decimal

from streamlit.testing.v1 import AppTest
from src.application.use_cases.pca.pca_analysis_use_case import validate_request
from src.gui.streamlit.screens.session_state_keys import PCA_ANALYSIS_LAST_REQUEST_KEY
from src.gui.streamlit.screens.pca_shared.pca_state_keys import (
    PCA_COMPARE_SCENARIOS_BUTTON_KEY,
)
from src.infrastructure.config.app_config import (
    CPT_CODE_PRICES,
    PCA_SCENARIO_COMPARISON_SETTINGS,
)
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.main.compose_pca_analysis import build_pca_analysis_dependencies
from src.gui.streamlit.screens.pca_comparison.input_section_parameters_pca_comparison import (
    FIXED_FEE_KEY,
    SUBMITTED_BASE_SOURCE_KEY,
)
from src.gui.streamlit.screens.pca_comparison.page_pca_comparison import (
    BASE_SOURCE_SELECTION_KEY,
    LAST_SUBMITTED_SOURCE_OPTION,
)

ROOT = Path(__file__).resolve().parents[1]


def test_scenario_page_runs_only_on_its_button_and_marks_selector_changes_stale():
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_scenario_app.py")
    ).run()
    assert not app.exception
    assert any(item.value == "PCA Scenario Comparison" for item in app.title)
    base = app.session_state["pca_scenario_comparison_base_request"]
    assert base.weekly_paid_hours == Decimal("40")
    assert base.bundled_fee_per_patient_month == Decimal("50")
    assert app.session_state.get("pca_scenario_comparison_last_result") is None
    assert not app.button(key=PCA_COMPARE_SCENARIOS_BUTTON_KEY).disabled
    assert app.multiselect(key="pca_scenario_duration_modes").value == [
        Decimal("10"), Decimal("20")
    ]

    app.multiselect(key="pca_scenario_count_modes").set_value([2]).run()
    assert app.session_state.get("pca_scenario_comparison_last_result") is None
    assert app.session_state["pca_scenario_draft_count_modes"] == (2,)

    app.button(key=PCA_COMPARE_SCENARIOS_BUTTON_KEY).click().run()
    assert not app.exception
    result = app.session_state["pca_scenario_comparison_last_result"]
    assert app.session_state["scenario_test_comparison_calls"] == 1
    assert result.response.scenario_count == 2
    assert app.session_state.get("scenario_test_primary_holder") is None
    summary_labels = (
        "Scenarios Meeting Fee",
        "Highest Median CCC Funding",
        "Gap at That-median",
        "Alerta Family Receipts",
    )
    rendered_metric_labels = [metric.label for metric in app.metric]
    assert all(rendered_metric_labels.count(label) == 1 for label in summary_labels)
    assert any(
        item.key == "pca_scenario_comparison_csv"
        for item in app.get("download_button")
    )
    assert len(app.dataframe) >= 2  # Active assumptions and published ranking.

    reference_options = app.selectbox(key="pca_scenario_dashboard_reference_id").options
    reference_id = next(value for value in reference_options if value)
    app.selectbox(key="pca_scenario_dashboard_reference_id").set_value(reference_id).run()
    assert app.session_state["scenario_test_comparison_calls"] == 1
    app.multiselect(key="pca_scenario_dashboard_additional_ids").set_value(
        [reference_id]
    ).run()
    assert app.session_state["scenario_test_comparison_calls"] == 1
    assert "pca_scenario_dashboard_full_sweep_scatter" in {
        chart.key for chart in app.get("plotly_chart")
    }
    assert "pca_scenario_dashboard_shortlist_funding_ranges" in {
        chart.key for chart in app.get("plotly_chart")
    }

    app.multiselect(key="pca_scenario_count_modes").set_value([3]).run()
    assert app.session_state["pca_scenario_comparison_last_result"] == result
    assert any("Scenario pca_comparison is stale" in item.value for item in app.warning)


def test_fixed_fee_payment_comparison_publishes_with_sweep_and_controls_do_not_run_it():
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_scenario_app.py")
    ).run()
    assert not app.exception
    assert app.multiselect(key=FIXED_FEE_KEY).value == [
        Decimal("20"), Decimal("25"), Decimal("30")
    ]
    assert Decimal("12") in PCA_SCENARIO_COMPARISON_SETTINGS.session_duration_modes

    app.button(key=PCA_COMPARE_SCENARIOS_BUTTON_KEY).click().run()
    assert not app.exception
    assert app.session_state["scenario_test_comparison_calls"] == 1
    published = app.session_state["pca_scenario_comparison_last_result"]
    assert app.session_state[SUBMITTED_BASE_SOURCE_KEY] == "Configured PCA Defaults"
    payment = published.payment_comparison.response
    assert payment.fixed_fee_candidates == (
        Decimal("20"), Decimal("25"), Decimal("30")
    )
    assert payment.candidate_arrangement_count == 12
    assert payment.unique_benchmark_count == 4
    assert payment.total_distinct_arrangement_count == 16
    assert "Fixed Fee + Collection Share Comparison" in {
        item.label for item in app.get("expander")
    }
    assert "pca_payment_arrangements_scatter" in {
        chart.key for chart in app.get("plotly_chart")
    }
    assert any(metric.label == "CCC total payment" for metric in app.metric)

    app.multiselect(key=FIXED_FEE_KEY).set_value([Decimal("20")]).run()
    assert not app.exception
    assert app.session_state["scenario_test_comparison_calls"] == 1
    assert app.session_state["pca_scenario_comparison_last_result"] == published
    assert any("Scenario pca_comparison is stale" in warning.value for warning in app.warning)

    app.number_input(key="pca_payment_min_ccc_after_wages_filter").set_value(0.0).run()
    assert not app.exception
    assert app.session_state["scenario_test_comparison_calls"] == 1

    app.button(key=PCA_COMPARE_SCENARIOS_BUTTON_KEY).click().run()
    assert not app.exception
    assert app.session_state["scenario_test_comparison_calls"] == 2
    updated = app.session_state["pca_scenario_comparison_last_result"]
    assert updated.payment_comparison.response.fixed_fee_candidates == (Decimal("20"),)


def test_page_can_snapshot_last_successful_pca_request():
    holder = SessionViewModelHolder[PcaAnalysisViewModel]("unused_test_holder")
    dependencies = build_pca_analysis_dependencies(
        holder,
        {code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")},
        {code: CPT_CODE_PRICES[code] for code in ("98985", "98977")},
    )
    submitted = replace(
        dependencies.controller.prepare_default_request(),
        weekly_paid_hours=Decimal("32"),
    )
    validate_request(submitted)
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_scenario_app.py")
    )
    app.session_state[PCA_ANALYSIS_LAST_REQUEST_KEY] = submitted
    app.run()
    assert not app.exception
    app.radio(key=BASE_SOURCE_SELECTION_KEY).set_value(
        LAST_SUBMITTED_SOURCE_OPTION
    ).run()
    assert app.session_state["pca_scenario_comparison_base_request"] == submitted
    assert app.session_state["pca_scenario_comparison_base_source"] == (
        "Last successfully submitted PCA request"
    )


def test_loading_identical_submitted_base_snapshot_marks_existing_result_stale():
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_scenario_app.py")
    ).run()
    app.button(key=PCA_COMPARE_SCENARIOS_BUTTON_KEY).click().run()
    result = app.session_state["pca_scenario_comparison_last_result"]
    active_base = app.session_state["pca_scenario_comparison_base_request"]

    app.session_state[PCA_ANALYSIS_LAST_REQUEST_KEY] = active_base
    app.run()
    app.radio(key=BASE_SOURCE_SELECTION_KEY).set_value(
        LAST_SUBMITTED_SOURCE_OPTION
    ).run()

    assert app.session_state["pca_scenario_comparison_last_result"] == result
    assert any("Scenario pca_comparison is stale" in item.value for item in app.warning)


def test_new_run_clears_dashboard_reference_that_is_no_longer_in_sweep():
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_scenario_app.py")
    ).run()
    app.multiselect(key="pca_scenario_count_modes").set_value([2]).run()
    app.button(key=PCA_COMPARE_SCENARIOS_BUTTON_KEY).click().run()
    reference_options = app.selectbox(key="pca_scenario_dashboard_reference_id").options
    reference_label = next(
        value for value in reference_options if value.startswith("2 sessions")
    )
    app.selectbox(key="pca_scenario_dashboard_reference_id").set_value(reference_label).run()
    reference_id = app.session_state["pca_scenario_dashboard_reference_id"]
    assert app.selectbox(key="pca_scenario_dashboard_reference_id").value == reference_id

    app.multiselect(key="pca_scenario_count_modes").set_value([3]).run()
    assert app.session_state["scenario_test_comparison_calls"] == 1
    app.button(key=PCA_COMPARE_SCENARIOS_BUTTON_KEY).click().run()
    assert app.session_state["scenario_test_comparison_calls"] == 2
    assert app.selectbox(key="pca_scenario_dashboard_reference_id").value == ""

