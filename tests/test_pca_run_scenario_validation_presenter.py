# tests/test_pca_run_scenario_validation_presenter.py

from dataclasses import replace
from decimal import Decimal
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioAllocation,
    PcaScenarioComparisonRequest,
    PcaScenarioComparisonSettings,
)
from src.application.use_cases.pca.compare_pca_scenarios_use_case import (
    ComparePcaScenariosUseCase,
)
from src.infrastructure.config.app_config import CPT_CODE_PRICES
from src.interface_adapters.controllers.pca_analysis_controller import (
    PcaAnalysisController,
)
from src.interface_adapters.presenters.pca_run_scenario_validation_presenter import (
    PcaRunScenarioValidationPresenter,
)
from src.interface_adapters.view_models.pca_analysis_view_model import (
    PcaAnalysisViewModel,
)
from src.interface_adapters.view_models.pca_scenario_comparison_view_model import (
    PcaScenarioComparisonViewModel,
)
from src.main.compose_pca_analysis import build_pca_analysis_dependencies
from src.main.compose_pca_scenario_comparison import (
    build_pca_scenario_comparison_dependencies,
)


class _Sink:
    def __init__(self) -> None:
        self.value: PcaAnalysisViewModel | None = None

    def set(self, view_model: PcaAnalysisViewModel) -> None:
        self.value = view_model


def _paired_published_results():
    sink = _Sink()
    primary = build_pca_analysis_dependencies(
        sink,
        {code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")},
        {code: CPT_CODE_PRICES[code] for code in ("98985", "98977")},
    )
    request = replace(
        primary.controller.prepare_default_request(),
        simulation_trials=3,
        bundled_fee_per_patient_month=Decimal("35"),
    )
    primary.controller.calculate(request, source_simulation_id=7)
    assert sink.value is not None

    management = PcaScenarioAllocation(Decimal("0.50"), Decimal("0.25"))
    settings = PcaScenarioComparisonSettings(
        session_count_modes=(request.mode_sessions_per_patient_month,),
        session_duration_modes=(request.mode_minutes_per_session,),
        device_mode_candidates=("off",),
        default_device_modes=("off",),
        management_allocations_pct=((50, 25),),
        device_allocations_pct=(),
        device_day_band_weights=(Decimal("0.07"), Decimal("0.43"), Decimal("0.50")),
        device_service_eligibility=Decimal("1"),
        trials_per_scenario=3,
        maximum_scenarios=1,
        fixed_fee_candidates=(Decimal("20"), Decimal("25"), Decimal("30")),
        maximum_payment_arrangements=10,
        payment_benchmark_fee=Decimal("50"),
    )
    comparison = build_pca_scenario_comparison_dependencies(settings).controller
    comparison_request = PcaScenarioComparisonRequest(
        base_request=request,
        session_count_modes=(request.mode_sessions_per_patient_month,),
        session_duration_modes=(request.mode_minutes_per_session,),
        device_mode_candidates=("off",),
        management_allocations=(management,),
        device_allocations=(),
        device_day_band_weights=settings.device_day_band_weights,
        device_service_eligibility=settings.device_service_eligibility,
        trials_per_scenario=3,
        maximum_scenarios=1,
        fixed_fee_candidates=(Decimal("20"), Decimal("25"), Decimal("30")),
        maximum_payment_arrangements=10,
        payment_benchmark_fee=Decimal("50"),
    )
    comparison_view_model = comparison.compare(comparison_request)
    view_model = PcaRunScenarioValidationPresenter().present(
        pca_request=request,
        pca_view_model=sink.value,
        comparison_request=comparison_request,
        comparison_view_model=comparison_view_model,
    )
    return request, comparison_request, sink.value, comparison_view_model, view_model


def test_exact_device_off_run_reconciles_component_and_combined_means_and_saved_fee():
    request, _, _, _, view_model = _paired_published_results()

    assert request.bundled_fee_per_patient_month == Decimal("35")
    assert view_model.pca_fixed_fee == Decimal("35")
    assert view_model.sweep_fixed_fee == Decimal("35")
    assert view_model.assumptions_match is True
    assert view_model.trial_data_consistent is True
    assert view_model.receipt_status == "Reconciled"
    assert all(
        metric.pca_analysis == metric.matched_scenario
        for metric in view_model.receipt_metrics
    )
    assert view_model.receipt_metrics[1].pca_analysis == Decimal("0")
    assert view_model.receipt_metrics[1].matched_scenario == Decimal("0")


def test_seed_or_trial_count_mismatch_makes_receipts_not_comparable():
    request, comparison_request, pca_view_model, comparison_view_model, _ = (
        _paired_published_results()
    )
    mismatched_request = replace(
        comparison_request,
        base_request=replace(comparison_request.base_request, random_seed=99),
    )
    seed_result = PcaRunScenarioValidationPresenter().present(
        pca_request=request,
        pca_view_model=pca_view_model,
        comparison_request=mismatched_request,
        comparison_view_model=comparison_view_model,
    )
    assert seed_result.receipt_status == "Not comparable"
    assert any(item.field == "Random seed" for item in seed_result.assumption_differences)

    count_request = replace(comparison_request, trials_per_scenario=4)
    count_result = PcaRunScenarioValidationPresenter().present(
        pca_request=request,
        pca_view_model=pca_view_model,
        comparison_request=count_request,
        comparison_view_model=comparison_view_model,
    )
    assert count_result.receipt_status == "Not comparable"
    assert count_result.trial_data_consistent is False


def test_distinct_submitted_fees_do_not_break_percentage_receipt_parity():
    request, comparison_request, pca_view_model, _, _ = _paired_published_results()
    sweep_request = replace(
        comparison_request,
        base_request=replace(
            comparison_request.base_request,
            bundled_fee_per_patient_month=Decimal("50"),
        ),
    )
    sweep_view_model = PcaScenarioComparisonViewModel(
        ComparePcaScenariosUseCase().execute(sweep_request)
    )

    result = PcaRunScenarioValidationPresenter().present(
        pca_request=request,
        pca_view_model=pca_view_model,
        comparison_request=sweep_request,
        comparison_view_model=sweep_view_model,
    )

    assert result.receipt_status == "Reconciled"
    assert result.pca_fixed_fee == Decimal("35")
    assert result.sweep_fixed_fee == Decimal("50")

    app = AppTest.from_file(
        str(Path(__file__).resolve().parent / "streamlit_pca_validation_section_app.py")
    )
    app.session_state["test_validation_view_model"] = result
    app.run()
    assert not app.exception
    assert any(
        "PCA Analysis $35.00" in caption.value
        and "scenario sweep $50.00" in caption.value
        for caption in app.caption
    )


def test_missing_exact_row_is_reported_without_substituting_another_scenario():
    request, comparison_request, pca_view_model, comparison_view_model, _ = (
        _paired_published_results()
    )
    empty_result = replace(
        comparison_view_model,
        response=replace(comparison_view_model.response, scenarios=()),
    )

    result = PcaRunScenarioValidationPresenter().present(
        pca_request=request,
        pca_view_model=pca_view_model,
        comparison_request=comparison_request,
        comparison_view_model=empty_result,
    )

    assert result.match_status == "No matching row in the published sweep"
    assert result.receipt_status == "Not comparable"
    assert any("corresponding row is absent" in item
               for item in result.missing_match_settings)


def test_zero_evaluable_matched_row_keeps_receipts_unavailable():
    request, comparison_request, pca_view_model, comparison_view_model, _ = (
        _paired_published_results()
    )
    row = replace(
        comparison_view_model.response.scenarios[0],
        evaluable_trial_count=0,
        ccc_funding_per_patient_summary=None,
        ccc_management_receipts_per_patient_mean=None,
        ccc_device_receipts_per_patient_mean=None,
    )
    no_evaluable_result = replace(
        comparison_view_model,
        response=replace(
            comparison_view_model.response,
            scenarios=(row,),
        ),
    )
    result = PcaRunScenarioValidationPresenter().present(
        pca_request=request,
        pca_view_model=pca_view_model,
        comparison_request=comparison_request,
        comparison_view_model=no_evaluable_result,
    )

    assert result.receipt_status == "Not comparable"
    assert all(item.matched_scenario is None for item in result.receipt_metrics)


def test_unavailable_published_runs_are_explicit():
    result = PcaRunScenarioValidationPresenter().present(
        pca_request=None,
        pca_view_model=None,
        comparison_request=None,
        comparison_view_model=None,
    )
    assert result.match_status == "No saved PCA run"
    assert result.receipt_status == "Not comparable"
    assert all(item.pca_analysis is None for item in result.receipt_metrics)


def test_page_renders_collapsed_validation_without_starting_either_model():
    app = AppTest.from_file(
        str(Path(__file__).resolve().parent / "streamlit_pca_scenario_app.py")
    ).run()

    assert not app.exception
    section = next(
        item for item in app.get("expander")
        if item.key == "pca_run_vs_matching_scenario_validation_expander"
    )
    assert section.proto.expanded is False
    assert app.session_state.get("scenario_test_comparison_calls", 0) == 0
    assert app.session_state.get("scenario_test_primary_holder") is None
    assert any("No saved PCA run" in item.value for item in app.markdown)


def test_pca_fee_caption_uses_submitted_fee_for_management_only_run():
    app = AppTest.from_file(
        str(Path(__file__).resolve().parent / "streamlit_pca_analysis_app.py")
    ).run()
    app.number_input(key="pca_ccc_fee").set_value(35.0).run()
    app.button(key="pca_run_model").click().run()

    assert not app.exception
    assert any(
        "$35.00 fixed fee is compared" in caption.value
        for caption in app.caption
    )

    app.number_input(key="pca_ccc_fee").set_value(55.0).run()
    assert not app.exception
    assert any("model inputs have changed" in warning.value.lower()
               for warning in app.warning)
    assert any(
        "$35.00 fixed fee is compared" in caption.value
        for caption in app.caption
    )


def test_validation_renderer_formats_signed_fee_difference_and_unavailable_values():
    _, _, _, _, view_model = _paired_published_results()
    script = str(Path(__file__).resolve().parent / "streamlit_pca_validation_section_app.py")

    cases = (
        (Decimal("1.03"), "Shortfall: Fee v Receipts", "Shortfall $1.03"),
        (Decimal("0"), "Fee equals median receipts", "$0.00"),
        (Decimal("-2.50"), "Surplus: Receipts v Fee", "Surplus $2.50"),
        (None, "Fee pca_comparison unavailable", "Not available"),
    )
    for difference, expected_label, expected_value in cases:
        app = AppTest.from_file(script)
        app.session_state["test_validation_view_model"] = replace(
            view_model,
            sweep_fixed_fee=Decimal("25") if difference is not None else None,
            sweep_median_ccc_receipts=(
                Decimal("23.97") if difference == Decimal("1.03") else
                Decimal("25") if difference == Decimal("0") else
                Decimal("27.50") if difference == Decimal("-2.50") else None
            ),
            sweep_fee_shortfall_or_surplus=difference,
        )
        app.run()

        assert not app.exception
        card = next(metric for metric in app.metric if metric.label == expected_label)
        assert card.value == expected_value


def test_validation_rendering_does_not_run_models_for_missing_or_unmatched_results():
    (
        request,
        comparison_request,
        pca_view_model,
        comparison_view_model,
        matching_vm,
    ) = _paired_published_results()
    unavailable_vm = PcaRunScenarioValidationPresenter().present(
        pca_request=None,
        pca_view_model=None,
        comparison_request=None,
        comparison_view_model=None,
    )
    no_match_comparison = replace(
        comparison_view_model,
        response=replace(comparison_view_model.response, scenarios=()),
    )
    unmatched_vm = PcaRunScenarioValidationPresenter().present(
        pca_request=request,
        pca_view_model=pca_view_model,
        comparison_request=comparison_request,
        comparison_view_model=no_match_comparison,
    )
    script = str(Path(__file__).resolve().parent / "streamlit_pca_validation_section_app.py")

    for view_model in (unavailable_vm, unmatched_vm, matching_vm):
        app = AppTest.from_file(script)
        app.session_state["test_validation_view_model"] = view_model
        app.run()
        assert not app.exception
        assert len(app.button) == 0
        expander = next(
            item for item in app.get("expander")
            if item.key == "pca_run_vs_matching_scenario_validation_expander"
        )
        assert expander.proto.expanded is False
