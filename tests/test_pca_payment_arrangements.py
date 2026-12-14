# tests/test_pca_payment_arrangements.py

from dataclasses import replace
from decimal import Decimal as D
import csv
from io import StringIO
from types import SimpleNamespace

from src.application.use_cases.pca.pca_analysis_dtos import SimulationMetricSummary
from src.application.use_cases.pca.compare_pca_payment_arrangements_use_case import (
    ComparePcaPaymentArrangementsUseCase,
)
from src.application.use_cases.pca.pca_device_service_dtos import (
    PcaDeviceTrialResult,
    PcaManagementTrialSummary,
)
from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentComparisonRequest,
    PcaPaymentScenarioSource,
)
from src.gui.streamlit.screens.pca_comparison.arrangements.format_pca_payment_csv import (
    pca_payment_arrangements_csv,
)
from src.gui.streamlit.screens.pca_comparison.arrangements.utils_arrangements import _record
from src.interface_adapters.presenters.pca_payment_arrangement_scatter_presenter import (
    X_AXIS_CHOICES,
    X_PCA_MINUTES,
    X_PATIENT_MINUTES,
    X_PRODUCT_OF_MEANS,
    PcaPaymentArrangementScatterPresenter,
    payment_group_id,
    payment_group_label,
)
from src.infrastructure.visualization.plotly.pca_payment_arrangement_scatter_renderer import (
    ALERTA_COLOR,
    CCC_COLOR,
    PcaPaymentArrangementScatterRenderer,
)


def _source(
    *,
    benchmark: bool,
    patients: int = 100,
    delivered_sessions: int = 300,
    total_patient_session_minutes: D = D("6000"),
    available_patient_session_minutes: D = D("7680"),
) -> PcaPaymentScenarioSource:
    management_ccc = D(0) if benchmark else D("1000")
    management_alerta = D("10000") - D("5000") - management_ccc
    device_ccc = D(0) if benchmark else D("1000")
    device_alerta = D("5000") - device_ccc
    management = PcaManagementTrialSummary(
        trial_id=1,
        patients_admitted=patients,
        code_units={},
        code_reference_amounts={},
        reference_amount=D("10000"),
        expected_collections=D("10000"),
        delivered_sessions=delivered_sessions,
        total_patient_session_minutes=total_patient_session_minutes,
        available_patient_session_minutes=available_patient_session_minutes,
    )
    device = PcaDeviceTrialResult(
        trial_id=1,
        patients_admitted=patients,
        management_code_units={},
        management_code_reference_amounts={},
        management_code_collections={},
        management_reference_amount=D("10000"),
        management_expected_collections=D("10000"),
        management_practitioner_receipts=D("5000"),
        management_ccc_receipts=management_ccc,
        management_alerta_receipts=management_alerta,
        management_post_practitioner_pool=D("5000"),
        management_post_practitioner_pool_per_patient=D("50"),
        device_code_units={},
        device_code_reference_amounts={},
        device_code_collections={},
        device_reference_amount=D("5000"),
        device_eligible_reference_amount=D("5000"),
        device_expected_collections=D("5000"),
        device_practitioner_receipts=D(0),
        device_ccc_receipts=device_ccc,
        device_alerta_receipts=device_alerta,
        device_post_practitioner_pool=D("5000"),
        device_post_practitioner_pool_per_patient=D("50"),
        combined_reference_amount=D("15000"),
        combined_expected_collections=D("15000"),
        combined_practitioner_receipts=D("5000"),
        combined_ccc_receipts=management_ccc + device_ccc,
        combined_alerta_receipts=management_alerta + device_alerta,
        combined_post_practitioner_pool=D("10000"),
        combined_post_practitioner_pool_per_patient=D("100"),
    )
    benchmark_id = "benchmark|mode=3|device=on|p_m=.5|p_d=0"
    return PcaPaymentScenarioSource(
        scenario_id=benchmark_id if benchmark else "candidate|fee=20",
        benchmark_id=benchmark_id,
        session_count_mode=3,
        session_duration_mode=D("20"),
        device_monitoring="On",
        management_practitioner_share=D(".5"),
        management_ccc_share=D(0) if benchmark else D(".1"),
        device_practitioner_share=D(0),
        device_ccc_share=D(0) if benchmark else D(".2"),
        include_device=True,
        device_day_band_weights=(D(".07"), D(".43"), D(".50")),
        device_service_eligibility=D(1),
        source_simulation_id=1,
        random_seed=2026,
        requested_trial_count=1,
        incomplete_trial_count=0,
        paid_hours=D("160"),
        hourly_wage=D("30"),
        management_trials=(management,),
        device_trials=(device,),
    )


def test_arrangement_and_50_zero_share_benchmark_reconcile_expected_example():
    response = ComparePcaPaymentArrangementsUseCase().execute(
        PcaPaymentComparisonRequest(
            fixed_fee_candidates=(D("20"),),
            benchmark_fee=D("50"),
            candidate_sources=(_source(benchmark=False),),
            benchmark_sources=(_source(benchmark=True),),
        )
    )
    candidate = next(item for item in response.arrangements if not item.is_benchmark)
    benchmark = next(item for item in response.arrangements if item.is_benchmark)

    assert candidate.ccc_management_receipts_per_patient_mean == D("10")
    assert candidate.ccc_device_receipts_per_patient_mean == D("10")
    assert candidate.ccc_total_payment_per_patient_summary.mean == D("40")
    assert candidate.pca_wage_cost_per_patient_mean == D("48")
    assert candidate.ccc_after_wages_per_patient_summary.mean == D("-8")
    assert candidate.alerta_available_per_patient_summary.mean == D("60")
    assert candidate.mean_patient_session_minutes_per_patient_month == D("60")
    assert candidate.mean_total_patient_session_minutes_per_pca_month == D("6000")
    assert candidate.mean_ccc_payment_change_vs_benchmark == D("-10")
    assert candidate.mean_alerta_change_vs_benchmark == D("10")

    assert benchmark.fixed_fee == D("50")
    assert benchmark.management_ccc_share == D(0)
    assert benchmark.device_ccc_share == D(0)
    assert benchmark.ccc_total_payment_per_patient_summary.mean == D("50")
    assert benchmark.ccc_after_wages_per_patient_summary.mean == D("2")
    assert benchmark.alerta_available_per_patient_summary.mean == D("50")


def test_fixed_128_patient_capacity_reports_actual_simulated_minutes():
    candidate = _source(
        benchmark=False,
        patients=128,
        delivered_sessions=384,
        total_patient_session_minutes=D("7680"),
    )
    benchmark = _source(
        benchmark=True,
        patients=128,
        delivered_sessions=384,
        total_patient_session_minutes=D("7680"),
    )
    response = ComparePcaPaymentArrangementsUseCase().execute(
        PcaPaymentComparisonRequest(
            fixed_fee_candidates=(D("20"),),
            benchmark_fee=D("50"),
            candidate_sources=(candidate,),
            benchmark_sources=(benchmark,),
        )
    )
    arrangement = next(
        item for item in response.arrangements if not item.is_benchmark
    )
    assert arrangement.mean_patients_served == D("128")
    assert arrangement.mean_patient_session_minutes_per_patient_month == D("60")
    assert (
        arrangement.mean_total_patient_session_minutes_per_pca_month
        == D("7680")
    )
    assert arrangement.trial_measures[0].delivered_sessions == 384
    assert arrangement.trial_measures[0].available_patient_session_minutes == D("7680")


def test_workload_means_use_complete_valid_trials_and_mean_of_trial_ratios():
    candidate = _source(benchmark=False)
    benchmark = _source(benchmark=True)

    def add_other_trials(source):
        management_first = source.management_trials[0]
        device_first = source.device_trials[0]
        management_second = replace(
            management_first,
            trial_id=2,
            patients_admitted=50,
            delivered_sessions=150,
            total_patient_session_minutes=D("1500"),
        )
        device_second = replace(
            device_first, trial_id=2, patients_admitted=50
        )
        management_zero = replace(
            management_first,
            trial_id=3,
            patients_admitted=0,
            expected_collections=D(0),
            delivered_sessions=0,
            total_patient_session_minutes=D(0),
        )
        device_zero = replace(
            device_first,
            trial_id=3,
            patients_admitted=0,
            management_expected_collections=D(0),
            management_practitioner_receipts=D(0),
            management_ccc_receipts=D(0),
            management_alerta_receipts=D(0),
            management_post_practitioner_pool=D(0),
            management_post_practitioner_pool_per_patient=None,
            device_reference_amount=D(0),
            device_eligible_reference_amount=D(0),
            device_expected_collections=D(0),
            device_practitioner_receipts=D(0),
            device_ccc_receipts=D(0),
            device_alerta_receipts=D(0),
            device_post_practitioner_pool=D(0),
            device_post_practitioner_pool_per_patient=None,
            combined_reference_amount=D(0),
            combined_expected_collections=D(0),
            combined_practitioner_receipts=D(0),
            combined_ccc_receipts=D(0),
            combined_alerta_receipts=D(0),
            combined_post_practitioner_pool=D(0),
            combined_post_practitioner_pool_per_patient=None,
        )
        return replace(
            source,
            requested_trial_count=4,
            incomplete_trial_count=1,
            management_trials=(
                management_first, management_second, management_zero
            ),
            device_trials=(device_first, device_second, device_zero),
        )

    candidate = add_other_trials(candidate)
    benchmark = add_other_trials(benchmark)
    response = ComparePcaPaymentArrangementsUseCase().execute(
        PcaPaymentComparisonRequest(
            fixed_fee_candidates=(D("20"),),
            benchmark_fee=D("50"),
            candidate_sources=(candidate,),
            benchmark_sources=(benchmark,),
        )
    )
    arrangement = next(
        item for item in response.arrangements if not item.is_benchmark
    )
    assert arrangement.valid_trial_count == 3
    assert arrangement.incomplete_trial_count == 1
    assert arrangement.zero_patient_trial_count == 1
    assert arrangement.mean_patients_served == D("50")
    assert arrangement.mean_patient_session_minutes_per_patient_month == D("45")
    assert arrangement.mean_total_patient_session_minutes_per_pca_month == D("2500")
    assert tuple(
        trial.total_patient_session_minutes for trial in arrangement.trial_measures
    ) == (D("6000"), D("1500"), D(0))

    benchmark_result = next(
        item for item in response.arrangements if item.is_benchmark
    )
    assert (
        benchmark_result.mean_patient_session_minutes_per_patient_month
        == arrangement.mean_patient_session_minutes_per_patient_month
    )
    assert (
        benchmark_result.mean_total_patient_session_minutes_per_pca_month
        == arrangement.mean_total_patient_session_minutes_per_pca_month
    )


def test_workload_minutes_remain_numeric_in_table_and_precise_in_csv():
    candidate = _source(
        benchmark=False,
        patients=128,
        delivered_sessions=384,
        total_patient_session_minutes=D("7680.125"),
        available_patient_session_minutes=D("7680.125"),
    )
    benchmark = _source(
        benchmark=True,
        patients=128,
        delivered_sessions=384,
        total_patient_session_minutes=D("7680.125"),
        available_patient_session_minutes=D("7680.125"),
    )
    response = ComparePcaPaymentArrangementsUseCase().execute(
        PcaPaymentComparisonRequest(
            fixed_fee_candidates=(D("20"),),
            benchmark_fee=D("50"),
            candidate_sources=(candidate,),
            benchmark_sources=(benchmark,),
        )
    )
    arrangement = next(
        item for item in response.arrangements if not item.is_benchmark
    )
    row = _record(arrangement)
    assert row["Mean patient-session minutes / patient-month"] == 60.0009765625
    assert row["Mean total patient-session minutes / PCA-month"] == 7680.125

    exported = next(csv.DictReader(StringIO(
        pca_payment_arrangements_csv((arrangement,))
    )))
    assert exported["Mean patient-session minutes per patient month"] == (
        "60.0009765625"
    )
    assert exported["Mean total patient-session minutes per PCA month"] == (
        "7680.125"
    )


def test_payment_scatter_groups_workloads_and_keeps_each_point_and_axis_value():
    response = ComparePcaPaymentArrangementsUseCase().execute(
        PcaPaymentComparisonRequest(
            fixed_fee_candidates=(D("20"),),
            benchmark_fee=D("50"),
            candidate_sources=(_source(benchmark=False),),
            benchmark_sources=(_source(benchmark=True),),
        )
    )
    candidate = next(item for item in response.arrangements if not item.is_benchmark)
    benchmark = next(item for item in response.arrangements if item.is_benchmark)
    second_workload = replace(
        candidate,
        arrangement_id="candidate|second-workload",
        session_count_mode=4,
        session_duration_mode=D("15"),
        mean_patient_session_minutes_per_patient_month=D("75"),
        mean_total_patient_session_minutes_per_pca_month=D("7000"),
    )
    different_fee = replace(
        candidate,
        arrangement_id="candidate|different-fee",
        fixed_fee=D("25"),
    )
    different_allocation = replace(
        candidate,
        arrangement_id="candidate|different-allocation",
        management_ccc_share=D(".2"),
        management_alerta_share=D(".3"),
    )
    presenter = PcaPaymentArrangementScatterPresenter()
    groups = presenter.available_groups((
        candidate,
        second_workload,
        different_fee,
        different_allocation,
    ))
    assert len(groups) == 3
    assert payment_group_id(candidate) == payment_group_id(second_workload)
    assert payment_group_id(candidate) != payment_group_id(different_fee)
    assert payment_group_id(candidate) != payment_group_id(different_allocation)
    assert "Not applicable" not in payment_group_label(candidate)

    request = SimpleNamespace(
        base_request=SimpleNamespace(random_seed=2026),
        trials_per_scenario=500,
    )
    group_id = groups[0].group_id
    symbols = {group_id: "diamond"}
    patient_axis = presenter.present(
        candidate_arrangements=(candidate, second_workload),
        benchmark_arrangements=(),
        selected_group_ids=(group_id,),
        marker_symbols=symbols,
        x_axis_choice=X_PATIENT_MINUTES,
        include_benchmarks=False,
        submitted_request=request,
    )
    assert patient_axis.x_axis_label == X_PATIENT_MINUTES
    assert tuple(point.x_value for point in patient_axis.points) == (
        D("60"), D("60"), D("75"), D("75")
    )
    assert len({point.arrangement_id for point in patient_axis.points}) == 2

    pca_axis = presenter.present(
        candidate_arrangements=(candidate,),
        benchmark_arrangements=(),
        selected_group_ids=(group_id,),
        marker_symbols=symbols,
        x_axis_choice=X_PCA_MINUTES,
        include_benchmarks=False,
        submitted_request=request,
    )
    product_axis = presenter.present(
        candidate_arrangements=(candidate,),
        benchmark_arrangements=(),
        selected_group_ids=(group_id,),
        marker_symbols=symbols,
        x_axis_choice=X_PRODUCT_OF_MEANS,
        include_benchmarks=False,
        submitted_request=request,
    )
    assert pca_axis.points[0].x_value == D("6000")
    assert product_axis.points[0].x_value == D("360000")
    assert "minutes²" in product_axis.x_axis_label
    assert X_AXIS_CHOICES == (
        X_PATIENT_MINUTES, X_PCA_MINUTES, X_PRODUCT_OF_MEANS
    )

    with_benchmark = presenter.present(
        candidate_arrangements=(candidate,),
        benchmark_arrangements=(benchmark,),
        selected_group_ids=(group_id,),
        marker_symbols=symbols,
        x_axis_choice=X_PATIENT_MINUTES,
        include_benchmarks=True,
        submitted_request=request,
    )
    assert sum(point.is_benchmark for point in with_benchmark.points) == 2
    assert all(point.payment_group_id == group_id for point in with_benchmark.points)


def test_payment_scatter_renderer_uses_recipient_colors_and_shared_group_shapes():
    response = ComparePcaPaymentArrangementsUseCase().execute(
        PcaPaymentComparisonRequest(
            fixed_fee_candidates=(D("20"),),
            benchmark_fee=D("50"),
            candidate_sources=(_source(benchmark=False),),
            benchmark_sources=(_source(benchmark=True),),
        )
    )
    candidate = next(item for item in response.arrangements if not item.is_benchmark)
    presenter = PcaPaymentArrangementScatterPresenter()
    group = presenter.available_groups((candidate,))[0]
    request = SimpleNamespace(
        base_request=SimpleNamespace(random_seed=2026),
        trials_per_scenario=500,
    )
    view_model = presenter.present(
        candidate_arrangements=(candidate,),
        benchmark_arrangements=(),
        selected_group_ids=(group.group_id,),
        marker_symbols={group.group_id: "hexagon"},
        x_axis_choice=X_PATIENT_MINUTES,
        include_benchmarks=False,
        submitted_request=request,
    )
    figure = PcaPaymentArrangementScatterRenderer().render(view_model)
    data_traces = [trace for trace in figure.data if not trace.showlegend]
    ccc_trace = next(trace for trace in data_traces if trace.name == "CCC total receipts.")
    alerta_trace = next(
        trace for trace in data_traces
        if trace.name == "Alerta available before costs."
    )
    assert ccc_trace.marker.color == CCC_COLOR
    assert alerta_trace.marker.color == ALERTA_COLOR
    assert ccc_trace.marker.symbol == alerta_trace.marker.symbol == ("hexagon",)
    assert ccc_trace.mode == alerta_trace.mode == "markers"


def test_payment_scatter_device_off_labels_and_negative_or_missing_values():
    response = ComparePcaPaymentArrangementsUseCase().execute(
        PcaPaymentComparisonRequest(
            fixed_fee_candidates=(D("20"),),
            benchmark_fee=D("50"),
            candidate_sources=(_source(benchmark=False),),
            benchmark_sources=(_source(benchmark=True),),
        )
    )
    candidate = next(item for item in response.arrangements if not item.is_benchmark)
    device_off = replace(
        candidate,
        device_monitoring="Off",
        device_practitioner_share=D(0),
        device_ccc_share=D(0),
        device_alerta_share=D(0),
    )
    presenter = PcaPaymentArrangementScatterPresenter()
    groups = presenter.available_groups((device_off,))
    assert "Device Off: Not applicable" in groups[0].label
    empty = replace(
        device_off,
        ccc_total_payment_per_patient_summary=None,
    )
    request = SimpleNamespace(
        base_request=SimpleNamespace(random_seed=1), trials_per_scenario=1
    )
    unavailable = presenter.present(
        candidate_arrangements=(empty,),
        benchmark_arrangements=(),
        selected_group_ids=(groups[0].group_id,),
        marker_symbols={groups[0].group_id: "circle"},
        x_axis_choice=X_PATIENT_MINUTES,
        include_benchmarks=False,
        submitted_request=request,
    )
    assert unavailable.points == ()
    assert unavailable.omitted_point_count == 2

    negative_summary = SimulationMetricSummary(
        mean=D("-12.5"),
        median=D("-12.5"),
        p10=D("-12.5"),
        p90=D("-12.5"),
        minimum=D("-12.5"),
        maximum=D("-12.5"),
        sample_count=1,
    )
    negative = replace(
        device_off,
        alerta_available_per_patient_summary=negative_summary,
    )
    negative_vm = presenter.present(
        candidate_arrangements=(negative,),
        benchmark_arrangements=(),
        selected_group_ids=(groups[0].group_id,),
        marker_symbols={groups[0].group_id: "circle"},
        x_axis_choice=X_PATIENT_MINUTES,
        include_benchmarks=False,
        submitted_request=request,
    )
    alerta_point = next(
        item for item in negative_vm.points
        if item.recipient == "Alerta available before costs."
    )
    assert alerta_point.y_value == D("-12.5")


def test_device_practitioner_zero_and_fifty_percent_allocate_one_hundred_dollars():
    def with_device_split(*, practitioner: D, ccc_share: D, benchmark: bool):
        source = _source(benchmark=benchmark)
        prior = source.device_trials[0]
        # $100 device collections per patient-month across 100 patients.
        device_collections = D("10000")
        practitioner_amount = device_collections * practitioner
        ccc_amount = device_collections * ccc_share
        alerta = device_collections - practitioner_amount - ccc_amount
        device = replace(
            prior,
            device_reference_amount=device_collections,
            device_eligible_reference_amount=device_collections,
            device_expected_collections=device_collections,
            device_practitioner_receipts=practitioner_amount,
            device_ccc_receipts=ccc_amount,
            device_alerta_receipts=alerta,
            device_post_practitioner_pool=device_collections - practitioner_amount,
            device_post_practitioner_pool_per_patient=(
                (device_collections - practitioner_amount) / D("100")
            ),
            combined_reference_amount=(
                prior.management_reference_amount + device_collections
            ),
            combined_expected_collections=(
                prior.management_expected_collections + device_collections
            ),
            combined_practitioner_receipts=(
                prior.management_practitioner_receipts + practitioner_amount
            ),
            combined_ccc_receipts=prior.management_ccc_receipts + ccc_amount,
            combined_alerta_receipts=prior.management_alerta_receipts + alerta,
            combined_post_practitioner_pool=(
                prior.management_expected_collections + device_collections
                - prior.management_practitioner_receipts - practitioner_amount
            ),
            combined_post_practitioner_pool_per_patient=(
                prior.management_expected_collections + device_collections
                - prior.management_practitioner_receipts - practitioner_amount
            ) / D("100"),
        )
        return replace(
            source,
            benchmark_id=f"benchmark|device-p={practitioner}",
            scenario_id=(
                f"{'benchmark' if benchmark else 'candidate'}|device-p={practitioner}"
            ),
            device_practitioner_share=practitioner,
            device_ccc_share=(D(0) if benchmark else ccc_share),
            device_trials=(device,),
        )

    candidate_sources = tuple(
        with_device_split(practitioner=share, ccc_share=D(".1"), benchmark=False)
        for share in (D(0), D(".5"))
    )
    benchmark_sources = tuple(
        with_device_split(practitioner=share, ccc_share=D(0), benchmark=True)
        for share in (D(0), D(".5"))
    )
    response = ComparePcaPaymentArrangementsUseCase().execute(
        PcaPaymentComparisonRequest(
            fixed_fee_candidates=(D("20"),),
            benchmark_fee=D("50"),
            candidate_sources=candidate_sources,
            benchmark_sources=benchmark_sources,
        )
    )

    candidates = [item for item in response.arrangements if not item.is_benchmark]
    zero_share = next(item for item in candidates if item.device_practitioner_share == 0)
    half_share = next(item for item in candidates if item.device_practitioner_share == D(".5"))
    zero_trial = zero_share.trial_measures[0]
    half_trial = half_share.trial_measures[0]

    assert (candidate_sources[0].device_trials[0].device_practitioner_receipts,
            candidate_sources[0].device_trials[0].device_ccc_receipts,
            candidate_sources[0].device_trials[0].device_alerta_receipts) == (
        D("0"), D("1000"), D("9000")
    )
    assert (candidate_sources[1].device_trials[0].device_practitioner_receipts,
            candidate_sources[1].device_trials[0].device_ccc_receipts,
            candidate_sources[1].device_trials[0].device_alerta_receipts) == (
        D("5000"), D("1000"), D("4000")
    )
    assert zero_trial.ccc_total_payment_per_patient == D("40")
    assert half_trial.ccc_total_payment_per_patient == D("40")
    assert zero_trial.fixed_fee_payment == D("2000")
    assert half_trial.fixed_fee_payment == D("2000")
    assert zero_trial.alerta_available_per_patient == D("110")
    assert half_trial.alerta_available_per_patient == D("60")

