# tests/streamlit_pca_analysis_app.py

import streamlit as st

from src.gui.streamlit.screens.pca.model.pca_model_page import PcaAnalysisModelPage
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.gui.streamlit.screens.pca.model.service_fee.section_pca_service_fee_assessment import (
    render_pca_service_fee_assessment,
)
from src.gui.streamlit.screens.pca.shared.pca_state_keys import (
    PCA_ANALYSIS_RUN_ID_KEY,
)
from src.gui.streamlit.screens.session_state_keys import PCA_ANALYSIS_LAST_REQUEST_KEY
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel
from src.interface_adapters.view_models.pca_service_fee_view_model import PcaServiceFeeViewModel
from src.infrastructure.config.app_config import CPT_CODE_PRICES
from src.main.compose_pca_analysis import build_pca_analysis_dependencies
from src.main.compose_pca_service_fee_assessment import (
    build_pca_service_fee_assessment_controller,
)

holder = SessionViewModelHolder[PcaAnalysisViewModel]("test_pca_analysis_view_model")
dependencies = build_pca_analysis_dependencies(
    holder,
    {code: CPT_CODE_PRICES[code] for code in ("98979", "98980", "98981")},
    {code: CPT_CODE_PRICES[code] for code in ("98985", "98977")},
)


class DraftTrackingController:
    def prepare_request(self, inputs):
        request = dependencies.controller.prepare_request(inputs)
        st.session_state["test_pca_current_draft_request"] = request
        return request

    def calculate(self, request, source_simulation_id):
        return dependencies.controller.calculate(request, source_simulation_id)


service_fee_holder = SessionViewModelHolder[PcaServiceFeeViewModel](
    "test_pca_service_fee_assessment_view_model"
)
service_fee_controller = build_pca_service_fee_assessment_controller(service_fee_holder)
PcaAnalysisModelPage(
    DraftTrackingController(),
    holder,
).render()

# Retained detailed assessment harness: this component is intentionally no longer
# called by the production page, but remains directly exercised here.
request = st.session_state.get("test_pca_current_draft_request")
source_model = holder.get()
last_request = st.session_state.get(PCA_ANALYSIS_LAST_REQUEST_KEY)
render_pca_service_fee_assessment(
    controller=service_fee_controller,
    view_model_holder=service_fee_holder,
    source_response=source_model.response if source_model is not None else None,
    source_request=last_request,
    current_request=request,
    source_simulation_id=int(st.session_state.get(PCA_ANALYSIS_RUN_ID_KEY, 0)),
)
