# src/gui/streamlit/screens/pca/pca_model_page.py
from collections.abc import Mapping
from types import MappingProxyType

import streamlit as st

from src.application.use_cases.pca.pca_analysis_use_case import validate_request
from src.application.use_cases.pca import PcaAnalysisRequest
from src.gui.streamlit.screens.pca.section_pca_assumptions import (
    render_assumptions_section,
)
from src.gui.streamlit.screens.pca.pca_shared import PcaAssumptionsFormData
from src.gui.streamlit.screens.pca.section_pca_results import render_results_section
from src.gui.streamlit.screens.pca.section_pca_references import render_sources_section
from src.gui.streamlit.screens.session_state_keys import PCA_ANALYSIS_LAST_REQUEST_KEY
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.interface_adapters.controllers.pca_analysis_controller import PcaAnalysisController
from src.interface_adapters.view_models.pca_analysis_view_model import PcaAnalysisViewModel

_TEXT_NOTES_LOOKUP: Mapping[str, str] = MappingProxyType({
    "pca_model_page_caption_1": "CCC economics for PCA services supporting RTM",
    "pca_model_page_warning_1": "Showing the last successful PCA result; draft assumptions have changed.",
})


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
        st.caption(_TEXT_NOTES_LOOKUP["pca_model_page_caption_1"])

        form_data: PcaAssumptionsFormData = render_assumptions_section()
        request: PcaAnalysisRequest = form_data.request

        try:
            validate_request(request)
            errors = []
        except ValueError as exc:
            errors = [str(exc)]

        for error in errors:
            st.error(error)

        clicked: bool = self._render_button_run_model_pca(
            disabled=request is None or bool(errors),
        )

        if clicked:
            self._run_model(request, errors)

        previous_request = st.session_state.get(PCA_ANALYSIS_LAST_REQUEST_KEY)
        stale = previous_request != request

        view_model = self.view_model_holder.get()
        if view_model is not None:
            if stale:
                st.warning(_TEXT_NOTES_LOOKUP["pca_model_page_warning_1"])

            st.write("")

            render_results_section(view_model)

            st.write("")

            render_sources_section(
                view_model.response.coordination_minutes,
                view_model.response.random_seed,
            )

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

    @staticmethod
    def _render_button_run_model_pca(
            *,
            disabled: bool,
    ) -> bool:

        st.html(
            """
            <style>
            .st-key-pca_run_model button p {
                font-size: 1.25rem;
                font-weight: 600;
            }
            </style>
            """
        )

        st.write("")
        st.write("")

        clicked: bool = st.button(
            "Run Model",
            type="primary",
            disabled=disabled,
            key="pca_run_model",
        )

        st.write("")
        st.write("")

        return clicked
