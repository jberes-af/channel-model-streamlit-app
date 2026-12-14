# tests/test_pca_payment_arrangement_filters.py

from decimal import Decimal as D
from dataclasses import replace
from types import SimpleNamespace

from streamlit.testing.v1 import AppTest

from src.gui.streamlit.screens.pca_comparison.arrangements.format_pca_payment_csv import (
    pca_payment_arrangements_csv,
)
from src.gui.streamlit.screens.pca_comparison.arrangements.section_pca_payment import (
    DEVICE_FILTER_KEY,
    DEVICE_NOT_APPLICABLE,
    DEVICE_PRACTITIONER_FILTER_KEY,
)
from src.gui.streamlit.screens.pca_comparison.arrangements.utils_arrangements import \
    _workload_minute_summaries_available, _normalize_selection, _compatible_device_practitioner_options
from src.gui.streamlit.screens.pca_comparison.arrangements.subsection_pca_payment_scatter import (
    BENCHMARKS_KEY,
    GROUP_SELECTION_KEY,
    X_AXIS_KEY,
)
from src.interface_adapters.presenters.pca_payment_arrangement_scatter_presenter import (
    X_PCA_MINUTES,
    payment_group_id,
)
from src.infrastructure.config.app_config import (
    PCA_SCENARIO_COMPARISON_SETTINGS,
)
from src.gui.streamlit.screens.pca_comparison.input_section_parameters_pca_comparison import (
    DEVICE_SPLIT_KEY,
)
from src.gui.streamlit.screens.pca_shared.pca_state_keys import (
    PCA_COMPARE_SCENARIOS_BUTTON_KEY,
)


def test_legacy_published_result_without_workload_fields_requires_new_run():
    legacy_without_response_flag = SimpleNamespace(arrangements=())
    legacy_without_arrangement_fields = SimpleNamespace(
        workload_minutes_available=True,
        arrangements=(SimpleNamespace(),),
    )
    assert not _workload_minute_summaries_available(
        legacy_without_response_flag
    )
    assert not _workload_minute_summaries_available(
        legacy_without_arrangement_fields
    )


def test_config_offers_zero_and_fifty_percent_device_practitioner_candidates():
    candidates = PCA_SCENARIO_COMPARISON_SETTINGS.device_allocations_pct
    assert tuple(value for value in candidates if value[0] == 0) == (
        (0, 0), (0, 5), (0, 10), (0, 15), (0, 20)
    )
    assert tuple(value for value in candidates if value[0] == 50) == (
        (50, 0), (50, 5), (50, 10), (50, 15), (50, 20)
    )
    assert PCA_SCENARIO_COMPARISON_SETTINGS.default_device_allocations_pct == (
        (0, 0), (0, 5), (0, 10), (0, 15), (0, 20)
    )


def test_compatible_options_do_not_invent_zero_for_device_on_rows():
    arrangements = (
        SimpleNamespace(
            device_monitoring="Off",
            device_practitioner_share=D(0),
            session_count_mode=3,
            session_duration_mode=D(20),
            management_practitioner_share=D(".5"),
        ),
        SimpleNamespace(
            device_monitoring="On",
            device_practitioner_share=D(".5"),
            session_count_mode=3,
            session_duration_mode=D(20),
            management_practitioner_share=D(".5"),
        ),
    )
    options = _compatible_device_practitioner_options(
        arrangements,
        workload_modes={(3, D(20))},
        device_modes={"On"},
        management_practitioner_shares={D(".5")},
    )
    assert options == (D(".5"),)
    assert _normalize_selection([D(0)], options) == ((), (D(0),))

    off_options = _compatible_device_practitioner_options(
        arrangements,
        workload_modes={(3, D(20))},
        device_modes={"Off"},
        management_practitioner_shares={D(".5")},
    )
    assert off_options == (DEVICE_NOT_APPLICABLE,)


def test_expanded_options_preserve_existing_candidate_selection():
    app = AppTest.from_file(
        "streamlit_pca_payment_allocations_app.py"
    )
    app.session_state[DEVICE_SPLIT_KEY] = [(50, 10)]
    app.session_state["pca_scenario_draft_device_splits"] = ((50, 10),)
    app.run()
    assert not app.exception
    assert app.multiselect(key=DEVICE_SPLIT_KEY).value == [(50, 10)]
    options = app.multiselect(key=DEVICE_SPLIT_KEY).options
    assert any("P 0%" in value and "CCC 10%" in value for value in options)


def test_zero_share_device_on_arrangement_and_paired_benchmark_publish_and_filter():
    app = AppTest.from_file(
        "streamlit_pca_payment_allocations_app.py"
    ).run()
    assert not app.exception
    options = app.multiselect(key=DEVICE_SPLIT_KEY).options
    assert any("P 0%" in value and "CCC 10%" in value for value in options)
    assert any("P 50%" in value and "CCC 10%" in value for value in options)

    app.multiselect(key=DEVICE_SPLIT_KEY).set_value(
        [(0, 10), (50, 10)]
    ).run()
    app.button(key=PCA_COMPARE_SCENARIOS_BUTTON_KEY).click().run()
    assert not app.exception
    published = app.session_state["pca_scenario_comparison_last_result"]
    payment = published.payment_comparison.response

    candidates = [item for item in payment.arrangements if not item.is_benchmark]
    p0 = next(
        item for item in candidates
        if item.device_monitoring == "On"
        and item.device_practitioner_share == D(0)
        and item.device_ccc_share == D(".1")
    )
    p50 = next(
        item for item in candidates
        if item.device_monitoring == "On"
        and item.device_practitioner_share == D(".5")
        and item.device_ccc_share == D(".1")
    )
    assert (p0.device_practitioner_share, p0.device_ccc_share,
            p0.device_alerta_share) == (D(0), D(".1"), D(".9"))
    device_scenario = next(
        item for item in published.response.scenarios
        if item.device_monitoring == "On"
        and item.device_allocation is not None
        and item.device_allocation.practitioner_share == D(0)
        and item.device_allocation.ccc_share == D(".1")
    )
    assert device_scenario.device_collections_per_patient_mean is not None
    assert device_scenario.device_collections_per_patient_mean > 0
    assert (p50.device_practitioner_share, p50.device_ccc_share,
            p50.device_alerta_share) == (D(".5"), D(".1"), D(".4"))

    benchmarks = [item for item in payment.arrangements if item.is_benchmark]
    assert {
        item.device_practitioner_share for item in benchmarks
    } == {D(0), D(".5")}
    p0_benchmark = next(
        item for item in benchmarks
        if item.device_practitioner_share == D(0)
    )
    assert p0_benchmark.device_ccc_share == 0
    assert p0_benchmark.device_alerta_share == 1

    comparison_calls = app.session_state["payment_allocation_comparison_calls"]
    app.multiselect(key=DEVICE_FILTER_KEY).set_value(["On"]).run()
    app.multiselect(key=DEVICE_PRACTITIONER_FILTER_KEY).set_value([D(0)]).run()
    assert not app.exception
    assert app.session_state["payment_allocation_comparison_calls"] == comparison_calls

    visible_labels = tuple(
        app.selectbox(key="pca_payment_selected_arrangement").options
    )
    assert any(
        "Device P/CCC 0%/10%" in label and "Fee $20.00" in label
        for label in visible_labels
    )
    assert any(
        "Device P/CCC 0%/0%" in label and "$50 zero-share benchmark" in label
        for label in visible_labels
    )
    csv_text = pca_payment_arrangements_csv((p0, p0_benchmark))
    assert "Device practitioner share total collections" in csv_text
    assert "0.0000%" in csv_text
    device_off_csv = pca_payment_arrangements_csv((
        replace(p0_benchmark, device_monitoring="Off"),
    ))
    assert "Device practitioner share total collections,Device CCC share" in device_off_csv
    assert "Not applicable,Not applicable,Not applicable" in device_off_csv


def test_scatter_controls_filter_published_rows_without_running_comparison_again():
    app = AppTest.from_file(
        "streamlit_pca_payment_allocations_app.py"
    ).run()
    app.button(key=PCA_COMPARE_SCENARIOS_BUTTON_KEY).click().run()
    assert not app.exception
    calls = app.session_state["payment_allocation_comparison_calls"]

    group_picker = app.multiselect(key=GROUP_SELECTION_KEY)
    assert group_picker.value
    assert len(group_picker.options) >= 1
    selected_groups = [group_picker.options[-1]]
    app.multiselect(key=GROUP_SELECTION_KEY).set_value(selected_groups)
    app.selectbox(key=X_AXIS_KEY).set_value(X_PCA_MINUTES)
    app.checkbox(key=BENCHMARKS_KEY).check()
    app.run()

    assert not app.exception
    assert app.session_state["payment_allocation_comparison_calls"] == calls
    published = app.session_state["pca_scenario_comparison_last_result"]
    payment = published.payment_comparison.response
    available_ids = {
        payment_group_id(item)
        for item in payment.arrangements
        if not item.is_benchmark or item.is_candidate_benchmark
    }
    assert len(app.session_state[GROUP_SELECTION_KEY]) == 1
    assert app.session_state[GROUP_SELECTION_KEY][0] in available_ids

    app.session_state[GROUP_SELECTION_KEY] = ["removed-by-new-sweep"]
    app.run()
    assert not app.exception
    assert len(app.session_state[GROUP_SELECTION_KEY]) == 1
    assert app.session_state[GROUP_SELECTION_KEY][0] in available_ids
    assert app.session_state["payment_allocation_comparison_calls"] == calls

