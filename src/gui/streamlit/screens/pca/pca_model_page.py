# src/gui/streamlit/screens/pca/pca_model_page.py

import streamlit as st

from src.application.use_cases.pca.pca_analysis_use_case import (
    validate_request,
)
from src.application.use_cases.pca import (
    PcaAnalysisRequest,
)
from src.gui.streamlit.screens.pca.section_pca_inputs import (
    render_inputs_section,
)
from src.gui.streamlit.screens.pca.pca_shared import (
    PCA_MODEL_PAGE_TEXT_NOTES_LOOKUP,
)
from src.gui.streamlit.screens.pca.section_pca_results import (
    render_results_section,
)
from src.gui.streamlit.screens.pca.section_pca_references import (
    render_sources_section,
)
from src.gui.streamlit.screens.pca.service_fee.section_pca_service_fee_assessment import (
    render_pca_service_fee_assessment,
)
from src.gui.streamlit.screens.pca.service_fee.pca_service_fee_state import (
    PCA_ANALYSIS_RUN_ID_KEY,
)
from src.gui.streamlit.screens.session_state_keys import (
    PCA_ANALYSIS_LAST_REQUEST_KEY,
)
from src.gui.streamlit.state.session_view_model_holder import (
    SessionViewModelHolder,
)
from src.interface_adapters.controllers.pca_analysis_controller import (
    PcaAnalysisController,
)
from src.interface_adapters.controllers.pca_analysis_inputs import (
    PcaAnalysisInputs,
)
from src.interface_adapters.view_models.pca_analysis_view_model import (
    PcaAnalysisViewModel,
)
from src.interface_adapters.controllers.pca_service_fee_controller import (
    PcaServiceFeeController,
)
from src.interface_adapters.view_models.pca_service_fee_view_model import (
    PcaServiceFeeViewModel,
)


class PcaAnalysisModelPage:
    def __init__(
            self,
            controller: PcaAnalysisController,
            view_model_holder: SessionViewModelHolder[PcaAnalysisViewModel],
            service_fee_controller: PcaServiceFeeController,
            service_fee_view_model_holder: SessionViewModelHolder[PcaServiceFeeViewModel],
    ) -> None:
        self.controller = controller
        self.view_model_holder = view_model_holder
        self.service_fee_controller = service_fee_controller
        self.service_fee_view_model_holder = service_fee_view_model_holder

    def render(self) -> None:
        st.title("PCA Analysis Model")
        st.caption(PCA_MODEL_PAGE_TEXT_NOTES_LOOKUP["pca_model_page_caption_1"])

        inputs: PcaAnalysisInputs = render_inputs_section()
        request: PcaAnalysisRequest | None = None
        try:
            request = self.controller.prepare_request(inputs)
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
        st.session_state.setdefault(PCA_ANALYSIS_RUN_ID_KEY, 0)
        if view_model is not None and st.session_state[PCA_ANALYSIS_RUN_ID_KEY] == 0:
            st.session_state[PCA_ANALYSIS_RUN_ID_KEY] = 1
        source_simulation_id = st.session_state[PCA_ANALYSIS_RUN_ID_KEY]
        if view_model is not None:
            if stale:
                st.warning(PCA_MODEL_PAGE_TEXT_NOTES_LOOKUP["pca_model_page_warning_1"])

            st.write("")

            render_results_section(view_model)

            st.write("")

        render_pca_service_fee_assessment(
            controller=self.service_fee_controller,
            view_model_holder=self.service_fee_view_model_holder,
            source_response=(view_model.response if view_model is not None else None),
            source_request=previous_request,
            current_request=request,
            source_simulation_id=source_simulation_id,
        )

        if view_model is not None:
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
        st.session_state[PCA_ANALYSIS_RUN_ID_KEY] = (
            int(st.session_state.get(PCA_ANALYSIS_RUN_ID_KEY, 0)) + 1
        )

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
