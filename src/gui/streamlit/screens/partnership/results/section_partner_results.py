# src/gui/streamlit/screens/partnership/results/section_partner_results.py

import streamlit as st

from src.gui.streamlit.screens.partnership.results.render_top_summary import (
    render_results_top_summary,
)
from src.gui.streamlit.screens.partnership.results.section_monthly import (
    render_monthly_allocation_section,
)

from src.gui.streamlit.screens.partnership.results.section_cpt_code_activity import (
    render_cpt_code_section,
)

from src.gui.streamlit.screens.partnership.results.section_practitioner_share_sensitivity import (
    render_practitioner_share_sensitivity_section,
)

from src.interface_adapters.view_models.partnership_model_view_models import (
    PartnershipModelViewModel
)


def render_results_section(
        view_model: PartnershipModelViewModel | None
) -> None:
    st.subheader(":material/arrow_circle_right: Model Results")  # = st.markdown("### Model Results")

    if view_model is None:
        st.info("Set assumptions and run the model.")
        return

    render_results_top_summary(
        r=view_model.response
    )

    render_cpt_code_section(
        r=view_model.response
    )

    render_monthly_allocation_section(
        r=view_model.response
    )

    render_practitioner_share_sensitivity_section(
        r=view_model.response
    )
