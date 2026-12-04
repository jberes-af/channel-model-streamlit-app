# src/gui/streamlit/screens/pca/pca_model_page.py

import streamlit as st

from src.application.use_cases.pca.pca_analysis_use_case import validate_request
from src.application.use_cases.pca import PcaAnalysisRequest
from src.gui.streamlit.screens.pca.section_assumptions import (
    render_assumptions_section,
)
from src.gui.streamlit.screens.pca.pca_shared import PcaAssumptionsFormData
from src.gui.streamlit.screens.pca.section_results import render_results_section
from src.gui.streamlit.screens.pca.section_sources import render_sources_section
from src.gui.streamlit.screens.session_state_keys import PCA_ANALYSIS_LAST_REQUEST_KEY
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.interface_adapters.controllers.pca_analysis_controller import PcaAnalysisController
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel


class PcaAnalysisModelPage:
    def __init__(
            self,
            controller: PcaAnalysisController,
            view_model_holder: SessionViewModelHolder[PcaAnalysisViewModel]
    ) -> None:
        self.controller = controller
        self.view_model_holder = view_model_holder

    def render(self) -> None:
        st.title("PCA Analysis Model")
        st.caption("CCC economics for PCA services supporting RTM")

        form_data: PcaAssumptionsFormData = render_assumptions_section()
        request = form_data.request

        try:
            validate_request(request)
            errors = []
        except ValueError as exc:
            errors = [str(exc)]
        for error in errors:
            st.error(error)

        previous_request = st.session_state.get(PCA_ANALYSIS_LAST_REQUEST_KEY)
        stale = previous_request != request

        if st.button(
                "Run model",
                type="primary",
                disabled=bool(errors),
                key="pca_run_model"):
            if self._run_model(request, errors):
                stale = False

        view_model = self.view_model_holder.get()
        if view_model is not None and stale:
            st.warning(
                "Showing the last successful PCA result; draft assumptions have changed."
            )

        render_results_section(view_model)
        render_sources_section()

    def _run_model(
            self,
            request: PcaAnalysisRequest | None, errors: list[str]
    ) -> bool:
        if request is None or errors:
            return False

        try:
            self.controller.calculate(request)

        except (ValueError, ArithmeticError) as exc:
            st.error(str(exc))
            return False

        st.session_state[PCA_ANALYSIS_LAST_REQUEST_KEY] = request

        return True
