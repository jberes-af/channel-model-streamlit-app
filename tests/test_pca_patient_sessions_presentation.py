# tests/test_pca_patient_sessions_presentation.py

import csv
import json
from dataclasses import replace
from decimal import Decimal as D
import io

from src.application.use_cases.pca import RunPcaAnalysisUseCase
from src.application.use_cases.pca.pca_analysis_dtos import PatientMonthDetail
from src.gui.streamlit.screens.pca.model.results import subsection_results_patient_detail_table as table, \
    subsection_results_session_durations as durations_gui
from src.infrastructure.visualization.plotly.patient_sessions_scatter_renderer import (
    PlotlyPatientSessionsScatterRenderer,
)
from src.infrastructure.visualization.plotly.session_duration_stacked_bar_renderer import (
    MAX_SESSION_SEGMENTS,
    PlotlySessionDurationStackedBarRenderer,
)
from src.interface_adapters.presenters.pca_patient_sessions_presenter import (
    PcaPatientSessionsPresenter,
)
from src.interface_adapters.view_models.pca_patient_sessions_view_model import (
    PatientSessionDetailViewModel,
    PatientOverviewScatterChartViewModel,
    SessionDurationStackedBarChartViewModel,
)
from test_pca_analysis_model import request


def _example_response():
    return RunPcaAnalysisUseCase().execute(request(simulation_trials=1))


def _sample_patient_rows():
    return (
        PatientMonthDetail(
            patient_id=101,
            session_count=3,
            session_minutes=(D("1.125"), D("2.250"), D("0.000")),
            total_session_minutes=D("3.375"),
            qualifying_management_minutes=3,
            code_units={"98979": D(1), "98980": D(0), "98981": D(2)},
            reference_reimbursement=D("109.53"),
            expected_management_collections=D("93.1005"),
        ),
        PatientMonthDetail(
            patient_id=102,
            session_count=4,
            session_minutes=(D("4.250"), D("5.500")),
            total_session_minutes=D("30.500"),
            qualifying_management_minutes=20,
            code_units={"98979": D(0), "98980": D(1), "98981": D(0)},
            reference_reimbursement=D("54.11"),
            expected_management_collections=D("46.0"),
        ),
        PatientMonthDetail(
            patient_id=103,
            session_count=0,
            session_minutes=(),
            total_session_minutes=D(0),
            qualifying_management_minutes=0,
            code_units={"98979": D(0), "98980": D(0), "98981": D(0)},
            reference_reimbursement=D(0),
            expected_management_collections=D(0),
        ),
    )


def test_presenter_maps_typed_trial_detail_and_code_units_in_canonical_order():
    response = replace(
        _example_response(),
        selected_trial_number=7,
        selected_trial_patients=_sample_patient_rows(),
        selected_trial_detail_truncated=True,
    )
    presentation = PcaPatientSessionsPresenter().present(response)

    assert presentation.selected_trial_number == 7
    assert presentation.detail_truncated is True
    assert len(presentation.patients) == 3
    first, partial, no_code = presentation.patients
    assert first.patient.session_minutes == (D("1.125"), D("2.250"), D("0.000"))
    assert first.code_combination_label == "98979 + 98981"
    assert [(unit.code, unit.units) for unit in first.modeled_code_units] == [
        ("98979", D(1)), ("98981", D(2))
    ]
    assert partial.patient.total_session_minutes == D("30.500")
    assert not partial.session_duration_detail_complete
    assert no_code.code_combination_label == "No modeled code"
    assert no_code.session_duration_detail_complete


def test_scatter_and_stacked_bars_preserve_source_values_and_partial_duration_status():
    response = replace(
        _example_response(),
        selected_trial_number=7,
        selected_trial_patients=_sample_patient_rows(),
        selected_trial_detail_truncated=True,
    )
    presentation = PcaPatientSessionsPresenter().present(response)
    scatter = PlotlyPatientSessionsScatterRenderer().render(
        PatientOverviewScatterChartViewModel(7, presentation.patients)
    )
    all_scatter_points = [
        (x, y) for trace in scatter.data for x, y in zip(trace.x, trace.y)
    ]
    assert sorted(all_scatter_points) == [
        (0, 0.0), (3, 3.375), (4, 30.5)
    ]
    assert len(all_scatter_points) == len(presentation.patients)
    assert "Qualifying management minutes" in scatter.data[0].hovertemplate
    assert "Expected management collections" in scatter.data[0].hovertemplate

    stacked = PlotlySessionDurationStackedBarRenderer().render(
        SessionDurationStackedBarChartViewModel(7, presentation.patients)
    )
    segment_traces = stacked.data[1:]
    assert len(segment_traces) == 3
    assert [
        sum((trace.x[index] or 0) for trace in segment_traces)
        for index in range(3)
    ] == [3.375, 9.75, 0]
    assert "Session number" in segment_traces[0].hovertemplate
    assert "Duration detail" in segment_traces[0].hovertemplate


def test_stacked_bar_layout_uses_one_categorical_patient_axis_for_twenty_rows():
    patients = tuple(
        PatientSessionDetailViewModel(
            patient=PatientMonthDetail(
                patient_id=200 + index,
                session_count=index % 4,
                session_minutes=tuple(
                    D(f"{5 + session_index}.125")
                    for session_index in range(index % 4)
                ),
                total_session_minutes=sum(
                    (
                        D(f"{5 + session_index}.125")
                        for session_index in range(index % 4)
                    ),
                    D(0),
                ),
                qualifying_management_minutes=index,
                code_units={"98979": D(index % 2), "98980": D(0)},
                reference_reimbursement=D(index),
                expected_management_collections=D(index) / D(2),
            ),
            modeled_code_units=(),
            code_combination_label="No modeled code",
        )
        for index in range(20)
    )
    figure = PlotlySessionDurationStackedBarRenderer().render(
        SessionDurationStackedBarChartViewModel(11, patients)
    )
    labels = [f"Patient {row.patient.patient_id}" for row in patients]
    category_trace, *bar_traces = figure.data

    assert category_trace.type == "scatter"
    assert list(category_trace.x) == [None] * 20
    assert list(category_trace.y) == labels
    assert all(trace.type == "bar" for trace in bar_traces)
    assert all(trace.orientation == "h" for trace in bar_traces)
    assert all(list(trace.y) == labels for trace in bar_traces)
    assert figure.layout.yaxis.type == "category"
    assert list(figure.layout.yaxis.categoryarray) == labels
    assert figure.layout.yaxis.autorange == "reversed"
    assert figure.layout.height == 690
    assert patients[0].patient.session_count == 0


def test_table_csv_keeps_full_available_lists_and_numeric_values_unambiguously():
    response = replace(
        _example_response(),
        selected_trial_number=7,
        selected_trial_patients=_sample_patient_rows(),
        selected_trial_detail_truncated=True,
    )
    presentation = PcaPatientSessionsPresenter().present(response)
    csv_text = table._build_csv(presentation)
    rows = list(csv.reader(io.StringIO(csv_text)))

    assert rows[0][0] == "Selected trial number"
    assert rows[1][0:3] == ["7", "101", "3"]
    assert json.loads(rows[1][3]) == ["1.125", "2.250", "0.000"]
    assert rows[1][4] == "True"
    assert rows[1][5] == "3.375"
    assert json.loads(rows[1][7]) == {"98979": "1", "98981": "2"}
    assert rows[2][4] == "False"
    assert json.loads(rows[2][3]) == ["4.250", "5.500"]
    assert rows[3][2] == "0"
    assert json.loads(rows[3][3]) == []


def test_empty_and_high_session_detail_are_bounded_without_invented_segments():
    response = replace(
        _example_response(),
        selected_trial_number=9,
        selected_trial_patients=(),
        selected_trial_detail_truncated=False,
    )
    empty = PcaPatientSessionsPresenter().present(response)
    assert PlotlyPatientSessionsScatterRenderer().render(
        PatientOverviewScatterChartViewModel(9, empty.patients)
    ).data == ()
    assert PlotlySessionDurationStackedBarRenderer().render(
        SessionDurationStackedBarChartViewModel(9, empty.patients)
    ).data == ()

    long_patient = PatientMonthDetail(
        patient_id=104,
        session_count=MAX_SESSION_SEGMENTS + 5,
        session_minutes=tuple(D("1.000") for _ in range(MAX_SESSION_SEGMENTS + 5)),
        total_session_minutes=D(MAX_SESSION_SEGMENTS + 5),
        qualifying_management_minutes=0,
        code_units={},
        reference_reimbursement=D(0),
        expected_management_collections=D(0),
    )
    high_detail = PcaPatientSessionsPresenter().present(replace(
        response,
        selected_trial_patients=(long_patient,),
        selected_trial_detail_truncated=False,
    ))
    figure = PlotlySessionDurationStackedBarRenderer().render(
        SessionDurationStackedBarChartViewModel(9, high_detail.patients)
    )
    assert len(figure.data) == MAX_SESSION_SEGMENTS + 1
    assert sum(figure.data[1].x) == 1


def test_patient_page_selection_is_bounded_and_resets_when_new_result_shrinks(monkeypatch):
    state = {durations_gui.PATIENT_PAGE_KEY: 3}
    monkeypatch.setattr(durations_gui.st, "session_state", state)

    assert durations_gui._normalize_patient_page(41) == (3, 3)
    assert durations_gui._normalize_patient_page(40) == (1, 2)
    assert state[durations_gui.PATIENT_PAGE_KEY] == 1
    assert durations_gui._normalize_patient_page(0) is None
    assert durations_gui.PATIENT_PAGE_KEY not in state
