# tests/test_pca_wage_fee_streamlit.py

from pathlib import Path
from dataclasses import replace

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def test_legacy_collection_split_result_is_marked_for_rerun():
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_wage_fee_app.py")
    ).run()
    app.button(key="pca_run_model").click().run()
    saved = app.session_state["test_pca_wage_fee_view_model"]
    legacy_response = saved.collection_splits.response

    class LegacyResponse:
        def __getattr__(self, name):
            if name == "fee_semantics":
                raise AttributeError(name)
            return getattr(legacy_response, name)

    legacy_splits = replace(saved.collection_splits, response=LegacyResponse())
    app.session_state["test_pca_wage_fee_view_model"] = replace(
        saved, collection_splits=legacy_splits
    )
    app.run()

    assert not app.exception
    assert any("predates the canonical fixed-fee calculation" in warning.value
               for warning in app.warning)
    assert app.session_state["test_pca_simulation_call_count"] == 1


def test_run_model_presents_comparison_once_and_draft_changes_keep_last_result():
    app = AppTest.from_file(
        str(ROOT / "tests" / "streamlit_pca_wage_fee_app.py")
    ).run()
    assert not app.exception
    assert app.session_state.get("test_pca_simulation_call_count", 0) == 0
    assert app.session_state.get("test_pca_simulation_use_case_calls", 0) == 0

    app.button(key="pca_run_model").click().run()
    assert not app.exception
    saved = app.session_state["test_pca_wage_fee_view_model"]
    comparison = saved.wage_fee_comparison.response
    assert comparison.source_simulation_id == 1
    assert comparison.valid_trial_count == saved.response.valid_trial_count
    assert app.session_state["test_pca_simulation_call_count"] == 1
    assert app.session_state["test_pca_simulation_use_case_calls"] == 1
    collection_splits = saved.collection_splits.response
    assert collection_splits.source_simulation_id == 1
    assert collection_splits.random_seed == saved.response.random_seed
    assert collection_splits.valid_trial_count == saved.response.valid_trial_count
    assert collection_splits.fixed_ccc_fee_per_patient_month == 50
    assert any(
        metric.label == "Post-practitioner collections"
        and metric.value
        == f"${collection_splits.per_patient_summaries['post_practitioner_pool'].mean:,.2f}"
        for metric in app.metric
    )
    expander_labels = [item.label for item in app.get("expander")]
    assert expander_labels.index("PCA Wages & Available Collections") < (
        expander_labels.index("Collection Splits per Patient")
    )
    assert sum(item.key == "pca_ccc_fee" for item in app.number_input) == 1
    assert all(button.label != "Assess Fee" for button in app.button)

    app.number_input(key="pca_hourly_wage").set_value(35.0).run()
    assert not app.exception
    assert app.session_state["test_pca_wage_fee_view_model"] == saved
    assert app.session_state["test_pca_simulation_call_count"] == 1
    assert app.session_state["test_pca_simulation_use_case_calls"] == 1

    app.number_input(key="pca_ccc_fee").set_value(60.0).run()
    assert not app.exception
    assert app.session_state["test_pca_wage_fee_view_model"] == saved
    assert app.session_state["test_pca_simulation_call_count"] == 1
    assert saved.collection_splits.response.fixed_ccc_fee_per_patient_month == 50
    assert any("model inputs have changed" in warning.value.lower()
               for warning in app.warning)

    app.button(key="pca_run_model").click().run()
    assert not app.exception
    revised = app.session_state["test_pca_wage_fee_view_model"]
    assert revised.wage_fee_comparison.response.source_simulation_id == 2
    assert revised.wage_fee_comparison.response.wage == 35
    assert revised.wage_fee_comparison.response.proposed_fee == 60
    assert revised.collection_splits.response.fixed_ccc_fee_per_patient_month == 60
    assert revised.collection_splits.response.fee_semantics == "bundled_fee_per_patient_month"
    old_trials = saved.collection_splits.response.trials
    new_trials = revised.collection_splits.response.trials
    assert len(old_trials) == len(new_trials)
    for old_trial, new_trial in zip(old_trials, new_trials, strict=True):
        assert old_trial.trial_id == new_trial.trial_id
        assert old_trial.per_patient is not None
        assert new_trial.per_patient is not None
        assert (
            new_trial.per_patient.ccc_total_payment
            - old_trial.per_patient.ccc_total_payment
            == 10
        )
        assert (
            new_trial.per_patient.alerta_available_collections
            - old_trial.per_patient.alerta_available_collections
            == -10
        )
    assert sum(item.key == "pca_ccc_fee" for item in app.number_input) == 1
    assert not any(
        "Additional fixed CCC fee" in item.label for item in app.number_input
    )
    assert app.session_state["test_pca_simulation_call_count"] == 2
    assert app.session_state["test_pca_simulation_use_case_calls"] == 2
