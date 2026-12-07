# src/gui/streamlit/routing/router.py

import streamlit as st

from src.gui.streamlit.screens.ccc_model.ccc_business_model_page import (
    CCCBusinessModelPage
)
from src.gui.streamlit.screens.partnership.partnership_model_page import (
    PartnershipModelPage
)
from src.gui.streamlit.screens.pca.pca_model_page import PcaAnalysisModelPage


def _validate_pages(
        default_page_id: str,
):
    valid_page_ids = {"ccc", "partnership", "pca"}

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
):
    _validate_pages(default_page_id)

    selected_page = st.navigation(
        [
            st.Page(
                pca_analysis_page.render,
                title=":material/headset_mic: PCA Analysis Model",
                url_path="pca-analysis",
                default=default_page_id == "pca",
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
