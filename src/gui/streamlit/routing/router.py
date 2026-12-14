# src/gui/streamlit/routing/router.py

import streamlit as st

from src.gui.streamlit.screens.ccc_model.ccc_business_model_page import (
    CCCBusinessModelPage
)
from src.gui.streamlit.screens.partnership.partnership_model_page import (
    PartnershipModelPage
)
from src.gui.streamlit.screens.pca_model.pca_model_page import PcaAnalysisModelPage
from src.gui.streamlit.screens.pca_comparison.page_pca_comparison import (
    PcaScenarioComparisonPage,
)


def _validate_pages(
        default_page_id: str,
):
    valid_page_ids = {"ccc", "partnership", "pca_model", "pca_scenario_comparison"}

    if default_page_id not in valid_page_ids:
        raise ValueError(
            f"Unknown default_page_id: {default_page_id!r}. "
            f"Expected one of: {sorted(valid_page_ids)}"
        )


def _set_navigation_panel_formatting():
    return (
        st.markdown(
            """
            <style>
            [data-testid="stSidebarNav"] a p {
                font-size: 1.15rem;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )
    )


def run_router(
        default_page_id: str,
        ccc_page: CCCBusinessModelPage,
        partnership_page: PartnershipModelPage,
        pca_analysis_page: PcaAnalysisModelPage,
        pca_scenario_comparison_page: PcaScenarioComparisonPage,
):
    _validate_pages(default_page_id)

    selected_page = st.navigation(
        [
            st.Page(
                pca_analysis_page.render,
                title="PCA Analysis Model",
                url_path="pca_model-analysis",
                default=default_page_id == "pca_model",
            ),
            st.Page(
                pca_scenario_comparison_page.render,
                title="PCA Scenario Comparison",
                url_path="pca_model-scenario-pca_comparison",
                default=default_page_id == "pca_scenario_comparison",
            ),
            st.Page(
                partnership_page.render,
                title=":material/handshake: Partnership Model",
                url_path="partnership",
                default=default_page_id == "partnership",
                visibility="hidden",
            ),
            st.Page(
                ccc_page.render,
                title="CCC Business Model",
                url_path="ccc",
                default=default_page_id == "ccc",
                visibility="hidden",
            ),
        ],
        position="sidebar",
    )

    _set_navigation_panel_formatting()

    selected_page.run()
