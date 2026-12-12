# tests/streamlit_pca_wage_fee_app.py

import streamlit as st

from src.gui.streamlit.screens.pca.model.pca_model_page import PcaAnalysisModelPage
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.infrastructure.config.app_config import CPT_CODE_PRICES
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel
from src.main.compose_pca_analysis import build_pca_analysis_dependencies


holder = SessionViewModelHolder[PcaAnalysisViewModel]("test_pca_wage_fee_view_model")
dependencies = build_pca_analysis_dependencies(
    holder,
    {code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")},
    {code: CPT_CODE_PRICES[code] for code in ("98985", "98977")},
)
_simulation_use_case = dependencies.controller._use_case


class CountedSimulationUseCase:
    def execute(self, request):
        st.session_state["test_pca_simulation_use_case_calls"] = (
            int(st.session_state.get("test_pca_simulation_use_case_calls", 0)) + 1
        )
        return _simulation_use_case.execute(request)


dependencies.controller._use_case = CountedSimulationUseCase()


class CountedController:
    def prepare_request(self, inputs):
        request = dependencies.controller.prepare_request(inputs)
        st.session_state["test_pca_current_draft_request"] = request
        return request

    def calculate(self, request, source_simulation_id):
        st.session_state["test_pca_simulation_call_count"] = (
            int(st.session_state.get("test_pca_simulation_call_count", 0)) + 1
        )
        return dependencies.controller.calculate(request, source_simulation_id)


PcaAnalysisModelPage(CountedController(), holder).render()
