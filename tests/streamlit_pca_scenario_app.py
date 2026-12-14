# tests/streamlit_pca_scenario_app.py

from decimal import Decimal
import streamlit as st

from src.gui.streamlit.screens.pca_comparison.page_pca_comparison import (
    PcaScenarioComparisonPage,
)
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonSettings,
)
from src.infrastructure.config.app_config import CPT_CODE_PRICES
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel
from src.main.compose_pca_analysis import build_pca_analysis_dependencies
from src.main.compose_pca_scenario_comparison import (
    build_pca_scenario_comparison_dependencies,
)

holder = SessionViewModelHolder[PcaAnalysisViewModel]("scenario_test_primary_holder")
primary = build_pca_analysis_dependencies(
    holder,
    {code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")},
    {code: CPT_CODE_PRICES[code] for code in ("98985", "98977")},
)
settings = PcaScenarioComparisonSettings(
    session_count_modes=(2, 3),
    session_duration_modes=(Decimal("10"), Decimal("20")),
    device_mode_candidates=("off",),
    default_device_modes=("off",),
    management_allocations_pct=((50, 25),),
    device_allocations_pct=(),
    device_day_band_weights=(Decimal("0.07"), Decimal("0.43"), Decimal("0.50")),
    device_service_eligibility=Decimal(1),
    trials_per_scenario=2,
    maximum_scenarios=10,
    fixed_fee_candidates=(Decimal("20"), Decimal("25"), Decimal("30")),
    maximum_payment_arrangements=100,
    payment_benchmark_fee=Decimal("50"),
)
scenario = build_pca_scenario_comparison_dependencies(settings)
_comparison_use_case = scenario.controller._use_case


class _CountingUseCase:
    def count_scenarios(self, request):
        return _comparison_use_case.count_scenarios(request)

    def count_payment_arrangements(self, request):
        return _comparison_use_case.count_payment_arrangements(request)

    def execute(self, request):
        st.session_state["scenario_test_comparison_calls"] = (
            st.session_state.get("scenario_test_comparison_calls", 0) + 1
        )
        return _comparison_use_case.execute(request)


scenario.controller._use_case = _CountingUseCase()
PcaScenarioComparisonPage(primary.controller, scenario.controller, holder).render()
