# src/gui/streamlit/screens/pca/section_pca_assumptions.py

from collections.abc import Mapping
from decimal import Decimal
from types import MappingProxyType

import streamlit as st

from src.application.use_cases.pca import (
    PcaAnalysisRequest
)
from src.gui.streamlit.screens.pca.pca_shared import (
    PcaAssumptionsFormData
)
from src.gui.streamlit.screens.pca.subsection_pca_availability import (
    render_pca_time_availability
)
from src.gui.streamlit.screens.pca.subsection_pca_time_distributions import (
    render_distributions
)
from src.gui.streamlit.screens.pca.subsection_simulation_inputs import (
    render_simulation_inputs
)
from src.gui.streamlit.screens.pca.subsection_revenue_shares import (
    render_rtm_revenue_percent_allocations
)
from src.gui.streamlit.screens.pca.subsection_rtm_reimbursement import (
    render_rtm_reimbursement_assumptions
)
from src.infrastructure.config.app_config import (
    CPT_CODE_PRICES
)

_PAGE_TEXT_INPUTS: Mapping[str, str] = MappingProxyType({
    "caption_1": "One PCA, one modeled month. Capacity and patient "
                 "count are calculated outputs.",
    "caption_2": "Management code reference prices use the app’s configured"
                 " CY 2026 values. Device-service and setup reimbursement"
                 " are excluded.",
})


def render_assumptions_section() -> PcaAssumptionsFormData:
    st.subheader(":material/arrow_circle_left: Assumptions")
    st.caption(_PAGE_TEXT_INPUTS["caption_1"])

    col1, col2 = st.columns(2, gap="medium")

    with col1:
        time_inputs = render_pca_time_availability()

    with col2:
        count_dist, duration_dist = render_distributions()

    col11, col12, col13 = st.columns(3, gap="medium")

    with col13:
        random_seed: int
        simulation_trials: int
        fee: Decimal
        random_seed, simulation_trials, fee = (
            render_simulation_inputs()
        )

    with col11:
        practitioner_share: Decimal
        ccc_share: Decimal
        alerta_share: Decimal
        practitioner_share, ccc_share, alerta_share = (
            render_rtm_revenue_percent_allocations()
        )

    with col12:
        management_eligibility: Decimal
        live_eligibility: Decimal
        collection: Decimal
        qualifying_share: Decimal
        qualifying_share, management_eligibility, live_eligibility, collection = (
            render_rtm_reimbursement_assumptions()
        )

    prices = {
        code: CPT_CODE_PRICES[code]
        for code in ("98979", "98980", "98981")
    }
    st.caption(_PAGE_TEXT_INPUTS["caption_2"])

    request = PcaAnalysisRequest(
        weekly_paid_hours=time_inputs.weekly_paid_hours,
        weeks_per_month=time_inputs.weeks_per_month,
        productive_time_fraction=time_inputs.productive_time_fraction,
        coordination_time_fraction=time_inputs.coordination_time_fraction,
        minimum_sessions_per_patient_month=int(count_dist.minimum),
        mode_sessions_per_patient_month=int(count_dist.mode),
        maximum_sessions_per_patient_month=int(count_dist.maximum),
        minimum_minutes_per_session=duration_dist.minimum,
        mode_minutes_per_session=duration_dist.mode,
        maximum_minutes_per_session=duration_dist.maximum,
        random_seed=random_seed,
        simulation_trials=simulation_trials,
        bundled_fee_per_patient_month=fee,
        practitioner_collection_share=practitioner_share,
        ccc_collection_share=ccc_share,
        qualifying_management_time_share=qualifying_share,
        management_service_eligibility=management_eligibility,
        qualifying_live_interaction_eligibility=live_eligibility,
        collection_realization=collection,
        management_code_prices=prices,
    )
    return PcaAssumptionsFormData(
        request=request,
        session_count_distribution=count_dist,
        session_duration_distribution=duration_dist,
    )
