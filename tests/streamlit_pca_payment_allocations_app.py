# tests/streamlit_pca_payment_allocations_app.py

from decimal import Decimal

import streamlit as st

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonSettings,
)
from src.gui.streamlit.screens.pca_comparison.page_pca_comparison import (
    PcaScenarioComparisonPage,
)
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.infrastructure.config.app_config import CPT_CODE_PRICES
from src.interface_adapters.view_models.pca_analysis_view_model import (
    PcaAnalysisViewModel,
)
from src.main.compose_pca_analysis import build_pca_analysis_dependencies
from src.main.compose_pca_scenario_comparison import (
    build_pca_scenario_comparison_dependencies,
)

holder = SessionViewModelHolder[PcaAnalysisViewModel](
    "payment_allocation_test_primary_holder"
)
primary = build_pca_analysis_dependencies(
    holder,
    {code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")},
    {code: CPT_CODE_PRICES[code] for code in ("98985", "98977")},
)
settings = PcaScenarioComparisonSettings(
    session_count_modes=(3,),
    session_duration_modes=(Decimal("20"),),
    device_mode_candidates=("on",),
    default_device_modes=("on",),
    management_allocations_pct=((50, 10),),
    device_allocations_pct=(
        (0, 0), (0, 5), (0, 10), (0, 15), (0, 20),
        (50, 0), (50, 10), (50, 20),
    ),
    device_day_band_weights=(
        Decimal("0.07"), Decimal("0.43"), Decimal("0.50")
    ),
    device_service_eligibility=Decimal("1"),
    trials_per_scenario=2,
    maximum_scenarios=20,
    fixed_fee_candidates=(Decimal("20"),),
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
        st.session_state["payment_allocation_comparison_calls"] = (
            st.session_state.get("payment_allocation_comparison_calls", 0) + 1
        )
        return _comparison_use_case.execute(request)


scenario.controller._use_case = _CountingUseCase()
PcaScenarioComparisonPage(primary.controller, scenario.controller, holder).render()
