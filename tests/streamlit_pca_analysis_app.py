# tests/streamlit_pca_analysis_app.py

from src.gui.streamlit.screens.pca.pca_model_page import PcaAnalysisModelPage
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel
from src.interface_adapters.view_models.pca_service_fee_view_model import PcaServiceFeeViewModel
from src.infrastructure.config.app_config import CPT_CODE_PRICES
from src.main.compose_pca_analysis import build_pca_analysis_dependencies
from src.main.compose_pca_service_fee_assessment import (
    build_pca_service_fee_assessment_controller,
)

holder = SessionViewModelHolder[PcaAnalysisViewModel]("test_pca_analysis_view_model")
dependencies = build_pca_analysis_dependencies(holder, CPT_CODE_PRICES)
service_fee_holder = SessionViewModelHolder[PcaServiceFeeViewModel](
    "test_pca_service_fee_assessment_view_model"
)
service_fee_controller = build_pca_service_fee_assessment_controller(service_fee_holder)
PcaAnalysisModelPage(
    dependencies.controller,
    holder,
    service_fee_controller,
    service_fee_holder,
).render()
