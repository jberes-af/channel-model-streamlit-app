# tests/streamlit_pca_analysis_app.py

from src.gui.streamlit.screens.pca.pca_model_page import PcaAnalysisModelPage
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel
from src.infrastructure.config.app_config import CPT_CODE_PRICES
from src.main.compose_pca_analysis import build_pca_analysis_dependencies

holder = SessionViewModelHolder[PcaAnalysisViewModel]("test_pca_analysis_view_model")
dependencies = build_pca_analysis_dependencies(holder, CPT_CODE_PRICES)
PcaAnalysisModelPage(dependencies.controller, holder).render()
